"""
缠论技术分析工具
实现缠论108课核心理论：分型、笔、线段、中枢、买卖点、背驰识别
"""
import json
from typing import Dict, List, Tuple
from langchain.tools import tool
from langchain.tools import ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context


class ChanLunAnalyzer:
    """缠论分析器"""

    def __init__(self, k_data: List[Dict]):
        """
        初始化缠论分析器

        Args:
            k_data: K线数据列表，每个元素包含 date, open, high, low, close
        """
        self.k_data = k_data
        self.fenxings = []  # 分型列表
        self.bis = []  # 笔列表
        self.xianduans = []  # 线段列表
        self.zhongshus = []  # 中枢列表

    def identify_fenxing(self) -> List[Dict]:
        """
        识别顶分型和底分型

        顶分型：中间K线高点最高，低点最高
        底分型：中间K线低点最低，高点最低
        """
        if len(self.k_data) < 3:
            return []

        self.fenxings = []

        for i in range(1, len(self.k_data) - 1):
            prev_k = self.k_data[i - 1]
            curr_k = self.k_data[i]
            next_k = self.k_data[i + 1]

            # 顶分型
            is_ding = (curr_k['high'] >= prev_k['high'] and
                       curr_k['high'] >= next_k['high'] and
                       curr_k['low'] >= prev_k['low'] and
                       curr_k['low'] >= next_k['low'])

            # 底分型
            is_di = (curr_k['low'] <= prev_k['low'] and
                     curr_k['low'] <= next_k['low'] and
                     curr_k['high'] <= prev_k['high'] and
                     curr_k['high'] <= next_k['high'])

            if is_ding:
                self.fenxings.append({
                    'type': '顶分型',
                    'index': i,
                    'date': curr_k['date'],
                    'high': curr_k['high'],
                    'low': curr_k['low'],
                    'close': curr_k['close']
                })

            if is_di:
                self.fenxings.append({
                    'type': '底分型',
                    'index': i,
                    'date': curr_k['date'],
                    'high': curr_k['high'],
                    'low': curr_k['low'],
                    'close': curr_k['close']
                })

        return self.fenxings

    def identify_bi(self, min_k_count: int = 5) -> List[Dict]:
        """
        识别笔

        笔的定义：顶分型和底分型之间至少有5根K线
        """
        if not self.fenxings:
            self.identify_fenxing()

        self.bis = []

        # 筛选有效的分型对
        for i in range(len(self.fenxings) - 1):
            curr_fenxing = self.fenxings[i]
            next_fenxing = self.fenxings[i + 1]

            # 必须是不同类型的分型（顶底或底顶）
            if curr_fenxing['type'] == next_fenxing['type']:
                continue

            # 检查K线数量是否足够
            k_count = next_fenxing['index'] - curr_fenxing['index']
            if k_count < min_k_count:
                continue

            # 确定笔的方向
            if curr_fenxing['type'] == '顶分型' and next_fenxing['type'] == '底分型':
                direction = 'down'  # 下跌笔
            else:
                direction = 'up'  # 上涨笔

            self.bis.append({
                'type': '笔',
                'direction': direction,
                'start_index': curr_fenxing['index'],
                'end_index': next_fenxing['index'],
                'start_date': curr_fenxing['date'],
                'end_date': next_fenxing['date'],
                'start_price': curr_fenxing['high'] if direction == 'down' else curr_fenxing['low'],
                'end_price': next_fenxing['low'] if direction == 'down' else next_fenxing['high'],
                'k_count': k_count
            })

        return self.bis

    def identify_zhongshu(self, bi_overlap_count: int = 3) -> List[Dict]:
        """
        识别中枢

        中枢的定义：至少3笔有重叠区域
        """
        if not self.bis:
            self.identify_bi()

        self.zhongshus = []

        # 滑动窗口识别中枢
        for i in range(len(self.bis) - bi_overlap_count + 1):
            window_bis = self.bis[i:i + bi_overlap_count]

            # 提取所有笔的区间
            ranges = []
            for bi in window_bis:
                ranges.append((bi['end_price'], bi['start_price']))

            # 计算重叠区间
            upper_bound = min(max(r) for r in ranges)
            lower_bound = max(min(r) for r in ranges)

            # 判断是否形成中枢
            if upper_bound >= lower_bound:
                self.zhongshus.append({
                    'type': '中枢',
                    'start_index': window_bis[0]['start_index'],
                    'end_index': window_bis[-1]['end_index'],
                    'start_date': window_bis[0]['start_date'],
                    'end_date': window_bis[-1]['end_date'],
                    'high': upper_bound,
                    'low': lower_bound,
                    'bi_count': len(window_bis)
                })

        return self.zhongshus

    def detect_divergence(self, direction: str = 'up') -> List[Dict]:
        """
        检测背驰

        Args:
            direction: 'up' 检测上涨背驰，'down' 检测下跌背驰
        """
        if not self.bis:
            self.identify_bi()

        divergences = []

        # 简单背驰检测：价格创新高/低，但MACD或量能未创新高/低
        # 这里使用简化的判断：价格新高但笔的幅度减小

        if direction == 'up':
            up_bis = [bi for bi in self.bis if bi['direction'] == 'up']
            if len(up_bis) >= 2:
                for i in range(1, len(up_bis)):
                    prev_bi = up_bis[i - 1]
                    curr_bi = up_bis[i]

                    # 价格创新高
                    if curr_bi['end_price'] > prev_bi['end_price']:
                        # 计算笔的幅度
                        prev_range = abs(curr_bi['end_price'] - curr_bi['start_price'])
                        curr_range = abs(prev_bi['end_price'] - prev_bi['start_price'])

                        # 背驰：新高但幅度减小
                        if curr_range < prev_range:
                            divergences.append({
                                'type': '顶背驰',
                                'date': curr_bi['end_date'],
                                'price': curr_bi['end_price'],
                                'description': f"价格创新高({curr_bi['end_price']:.2f})但上涨幅度减小"
                            })

        else:  # down
            down_bis = [bi for bi in self.bis if bi['direction'] == 'down']
            if len(down_bis) >= 2:
                for i in range(1, len(down_bis)):
                    prev_bi = down_bis[i - 1]
                    curr_bi = down_bis[i]

                    # 价格创新低
                    if curr_bi['end_price'] < prev_bi['end_price']:
                        # 计算笔的幅度
                        prev_range = abs(curr_bi['end_price'] - curr_bi['start_price'])
                        curr_range = abs(prev_bi['end_price'] - prev_bi['start_price'])

                        # 背驰：新低但幅度减小
                        if curr_range < prev_range:
                            divergences.append({
                                'type': '底背驰',
                                'date': curr_bi['end_date'],
                                'price': curr_bi['end_price'],
                                'description': f"价格创新低({curr_bi['end_price']:.2f})但下跌幅度减小"
                            })

        return divergences

    def identify_buy_points(self) -> List[Dict]:
        """
        识别买卖点

        一类买点：下跌趋势的转折点（底背驰+分型确认）
        二类买点：回调不破前低（二买）
        三类买点：突破中枢上沿（三买）
        """
        if not self.zhongshus:
            self.identify_zhongshu()

        if not self.bis:
            self.identify_bi()

        buy_points = []
        divergences = self.detect_divergence('down')

        # 一类买点：底背驰 + 底分型
        for div in divergences:
            if div['type'] == '底背驰':
                # 寻找对应的底分型
                for fenxing in self.fenxings:
                    if fenxing['type'] == '底分型' and fenxing['date'] == div['date']:
                        buy_points.append({
                            'type': '一类买点',
                            'date': fenxing['date'],
                            'price': fenxing['low'],
                            'description': '底背驰确认的转折点'
                        })

        # 二类买点：回调不破前低
        for i in range(1, len(self.bis)):
            prev_bi = self.bis[i - 1]
            curr_bi = self.bis[i]

            if prev_bi['direction'] == 'up' and curr_bi['direction'] == 'down':
                # 下跌笔的终点不低于上一笔的起点
                if curr_bi['end_price'] > prev_bi['start_price'] * 0.98:  # 允许小幅跌破
                    buy_points.append({
                        'type': '二类买点',
                        'date': curr_bi['end_date'],
                        'price': curr_bi['end_price'],
                        'description': f"回调不破前低({prev_bi['start_price']:.2f})，形成二买"
                    })

        # 三类买点：突破中枢上沿
        for zhongshu in self.zhongshus:
            for bi in self.bis:
                if bi['direction'] == 'up' and bi['end_price'] > zhongshu['high']:
                    if bi['start_date'] > zhongshu['start_date']:
                        buy_points.append({
                            'type': '三类买点',
                            'date': bi['end_date'],
                            'price': bi['end_price'],
                            'description': f"突破中枢上沿({zhongshu['high']:.2f})"
                        })

        return buy_points


@tool
def analyze_chan_lun(stock_data: str, min_k_count: int = 5, runtime: ToolRuntime = None) -> str:
    """
    缠论技术分析 - 识别分型、笔、线段、中枢、买卖点、背驰

    Args:
        stock_data: K线数据的JSON字符串（由get_stock_data返回）
        min_k_count: 笔的最小K线数，默认5根

    Returns:
        返回缠论分析结果，包括：
        - 分型列表
        - 笔列表
        - 中枢列表
        - 买卖点列表
        - 背驰信号
    """
    try:
        ctx = runtime.context if runtime else new_context(method="analyze_chan_lun")

        # 解析K线数据
        data_dict = json.loads(stock_data)
        k_data = data_dict.get('data', [])

        if not k_data:
            return "错误：K线数据为空"

        # 创建缠论分析器
        analyzer = ChanLunAnalyzer(k_data)

        # 执行分析
        fenxings = analyzer.identify_fenxing()
        bis = analyzer.identify_bi(min_k_count=min_k_count)
        zhongshus = analyzer.identify_zhongshu()
        buy_points = analyzer.identify_buy_points()
        divergences_up = analyzer.detect_divergence('up')
        divergences_down = analyzer.detect_divergence('down')

        # 组装结果
        result = {
            "stock_code": data_dict.get('stock_code'),
            "period": data_dict.get('period'),
            "analysis": {
                "fenxings": fenxings[-10:],  # 只返回最近10个分型
                "bis": bis[-10:],  # 只返回最近10笔
                "zhongshus": zhongshus[-5:],  # 只返回最近5个中枢
                "buy_points": buy_points[-10:],  # 只返回最近10个买点
                "divergences": {
                    "up": divergences_up[-5:],  # 顶背驰
                    "down": divergences_down[-5:]  # 底背驰
                },
                "summary": {
                    "fenxing_count": len(fenxings),
                    "bi_count": len(bis),
                    "zhongshu_count": len(zhongshus),
                    "buy_point_count": len(buy_points),
                    "divergence_up_count": len(divergences_up),
                    "divergence_down_count": len(divergences_down)
                }
            }
        }

        # 生成简要分析报告
        report_lines = []
        report_lines.append(f"【缠论分析报告 - {data_dict.get('stock_code')}】")
        report_lines.append("=" * 50)

        # 最新买卖点
        if buy_points:
            latest_buy = buy_points[-1]
            report_lines.append(f"\n最新买点信号：{latest_buy['type']}")
            report_lines.append(f"  日期: {latest_buy['date']}")
            report_lines.append(f"  价格: {latest_buy['price']:.2f}")
            report_lines.append(f"  说明: {latest_buy['description']}")

        # 最新背驰
        if divergences_down:
            latest_div = divergences_down[-1]
            report_lines.append(f"\n最新背驰信号：{latest_div['type']}")
            report_lines.append(f"  日期: {latest_div['date']}")
            report_lines.append(f"  价格: {latest_div['price']:.2f}")
            report_lines.append(f"  说明: {latest_div['description']}")

        # 统计信息
        report_lines.append(f"\n统计信息：")
        report_lines.append(f"  分型数量: {len(fenxings)}")
        report_lines.append(f"  笔数量: {len(bis)}")
        report_lines.append(f"  中枢数量: {len(zhongshus)}")
        report_lines.append(f"  买点数量: {len(buy_points)}")
        report_lines.append(f"  顶背驰: {len(divergences_up)}")
        report_lines.append(f"  底背驰: {len(divergences_down)}")

        result["report"] = "\n".join(report_lines)

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"缠论分析失败: {str(e)}"


@tool
def scan_buy_points(stock_list: str, runtime: ToolRuntime = None) -> str:
    """
    批量扫描股票，查找缠论买点信号

    Args:
        stock_list: 股票代码列表的JSON字符串，如 ["600519", "000001", "600036"]

    Returns:
        返回包含买点信号的股票列表
    """
    try:
        ctx = runtime.context if runtime else new_context(method="scan_buy_points")

        codes = json.loads(stock_list)
        if not isinstance(codes, list):
            codes = [codes]

        results = []

        for code in codes:
            # 获取股票数据
            import akshare as ak
            from datetime import datetime, timedelta

            end_date = datetime.now()
            start_date = end_date - timedelta(days=250)
            start_date_str = start_date.strftime("%Y%m%d")
            end_date_str = end_date.strftime("%Y%m%d")

            try:
                df = ak.stock_zh_a_hist(
                    symbol=code,
                    period="daily",
                    start_date=start_date_str,
                    end_date=end_date_str,
                    adjust="qfq"
                )

                if df.empty:
                    continue

                df = df.tail(200)
                df = df.rename(columns={
                    '日期': 'date',
                    '开盘': 'open',
                    '收盘': 'close',
                    '最高': 'high',
                    '最低': 'low'
                })

                k_data = df.to_dict('records')

                # 缠论分析
                analyzer = ChanLunAnalyzer(k_data)
                buy_points = analyzer.identify_buy_points()

                if buy_points:
                    latest_buy = buy_points[-1]
                    results.append({
                        "stock_code": code,
                        "buy_point_type": latest_buy['type'],
                        "buy_point_date": latest_buy['date'],
                        "buy_point_price": latest_buy['price'],
                        "description": latest_buy['description']
                    })

            except Exception as e:
                continue

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"批量扫描失败: {str(e)}"
