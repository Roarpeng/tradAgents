"""
股票数据获取工具
使用 akshare 获取股票历史数据、实时行情等
支持多种周期：日线、周线、月线
支持 akshare 不可用时降级到模拟数据

官方文档: https://akshare.akfamily.xyz/introduction.html
"""

import os
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Optional

from langchain.tools import tool, ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context

# 尝试导入 akshare
try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
    logging.info("akshare 已加载")
except ImportError:
    AKSHARE_AVAILABLE = False
    logging.warning("akshare 未安装，将使用模拟数据")

# 尝试导入模拟数据生成工具
try:
    from src.tools.mock_data import generate_mock_kline_data
    HAS_MOCK_DATA = True
except ImportError:
    HAS_MOCK_DATA = False
    logging.warning("模拟数据工具不可用")


def _retry_api_call(func, max_retries=3, delay=2, *args, **kwargs):
    """
    API调用重试装饰器

    Args:
        func: 要调用的函数
        max_retries: 最大重试次数
        delay: 重试延迟（秒）
        *args, **kwargs: 函数参数

    Returns:
        函数返回值
    """
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                logging.warning(f"API调用失败（第{attempt + 1}次重试）: {e}")
                time.sleep(delay)
            else:
                raise


@tool
def get_stock_data(
    stock_code: str,
    period: str = "daily",
    count: int = 100,
    runtime: ToolRuntime = None
) -> str:
    """
    获取股票K线数据

    官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id13

    Args:
        stock_code: 股票代码（如 "000001", "600000"）
        period: 周期类型，可选 "daily"（日线）、"weekly"（周线）、"monthly"（月线）
        count: 获取的K线数量，默认100根

    Returns:
        JSON格式的K线数据，包含：日期、开盘价、收盘价、最高价、最低价、成交量等
        如果 akshare 不可用，会返回模拟数据（标记 data_source: "mock_data"）
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_stock_data")

        # 如果 akshare 不可用，使用模拟数据
        if not AKSHARE_AVAILABLE:
            if not HAS_MOCK_DATA:
                return f"错误：akshare 不可用且模拟数据工具也未安装，请安装 akshare 或提供模拟数据工具"

            mock_data = generate_mock_kline_data(stock_code, count)
            if mock_data:
                result = {
                    "stock_code": stock_code,
                    "period": period,
                    "count": len(mock_data),
                    "data_source": "mock_data",
                    "data": mock_data
                }
                return json.dumps(result, ensure_ascii=False, indent=2)
            else:
                return f"错误：股票 {stock_code} 不在模拟数据列表中"

        # akshare 可用，使用真实数据
        # 计算起始日期
        end_date = datetime.now()
        if period == "daily":
            start_date = end_date - timedelta(days=count * 2)
        elif period == "weekly":
            start_date = end_date - timedelta(weeks=count * 2)
        elif period == "monthly":
            start_date = end_date - timedelta(days=count * 60)
        else:
            return f"错误：不支持的周期类型 '{period}'，请使用 daily/weekly/monthly"

        # 转换为akshare需要的日期格式 (YYYYMMDD)
        start_date_str = start_date.strftime("%Y%m%d")
        end_date_str = end_date.strftime("%Y%m%d")

        # 使用 akshare.stock_zh_a_hist 获取历史数据
        # 官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id13
        try:
            df = _retry_api_call(
                ak.stock_zh_a_hist,
                max_retries=3,
                symbol=stock_code,
                period=period,
                start_date=start_date_str,
                end_date=end_date_str,
                adjust="qfq",  # 前复权
                timeout=10  # 超时设置
            )
        except Exception as e:
            logging.error(f"akshare.stock_zh_a_hist 调用失败: {e}")
            raise

        if df.empty:
            return f"错误：未获取到股票 {stock_code} 的数据，请检查股票代码是否正确"

        # 限制返回的条数
        df = df.tail(count)

        # 重命名列名为英文（akshare 返回的列名是中文）
        # 官方文档显示的列名: 日期, 开盘, 收盘, 最高, 最低, 成交量, 成交额, 振幅, 涨跌幅, 涨跌额, 换手率
        column_mapping = {
            '日期': 'date',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'amount',
            '振幅': 'amplitude',
            '涨跌幅': 'change_pct',
            '涨跌额': 'change_amount',
            '换手率': 'turnover'
        }

        # 只重命名存在的列
        existing_columns = {k: v for k, v in column_mapping.items() if k in df.columns}
        if existing_columns:
            df = df.rename(columns=existing_columns)

        # 转换为字典格式
        result = {
            "stock_code": stock_code,
            "period": period,
            "count": len(df),
            "data_source": "akshare",
            "data": df.to_dict('records')
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        # 如果 akshare 调用失败，降级到模拟数据
        if HAS_MOCK_DATA:
            logging.warning(f"akshare 调用失败: {e}，降级使用模拟数据")
            mock_data = generate_mock_kline_data(stock_code, count)
            if mock_data:
                result = {
                    "stock_code": stock_code,
                    "period": period,
                    "count": len(mock_data),
                    "data_source": "mock_data (akshare_error)",
                    "error": str(e),
                    "data": mock_data
                }
                return json.dumps(result, ensure_ascii=False, indent=2)

        return f"错误：获取股票数据失败 - {str(e)}"


@tool
def get_stock_info(stock_code: str, runtime: ToolRuntime = None) -> str:
    """
    获取股票基本信息

    官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id2

    Args:
        stock_code: 股票代码（如 "000001", "600000"）

    Returns:
        股票基本信息，包括股票名称、行业、板块等
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_stock_info")

        if not AKSHARE_AVAILABLE:
            # 返回模拟的股票基本信息
            mock_info = {
                "stock_code": stock_code,
                "stock_name": f"股票{stock_code}",
                "industry": "综合",
                "market": "主板",
                "list_date": "2010-01-01",
                "data_source": "mock_data"
            }
            return json.dumps(mock_info, ensure_ascii=False, indent=2)

        # 使用 akshare.stock_individual_info_em 获取股票基本信息
        try:
            df = _retry_api_call(
                ak.stock_individual_info_em,
                max_retries=3,
                symbol=stock_code,
                timeout=10
            )
        except Exception as e:
            logging.error(f"akshare.stock_individual_info_em 调用失败: {e}")
            raise

        if df.empty:
            # 返回 JSON 格式的错误信息
            error_result = {
                "stock_code": stock_code,
                "data_source": "error",
                "error": "未获取到股票基本信息"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        # 转换为字典
        info = {}
        for _, row in df.iterrows():
            info[row['item']] = row['value']

        result = {
            "stock_code": stock_code,
            "info": info,
            "data_source": "akshare"
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        # 返回 JSON 格式的错误信息
        error_result = {
            "stock_code": stock_code,
            "data_source": "error",
            "error": str(e)
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_stock_list(market: str = "A", runtime: ToolRuntime = None) -> str:
    """
    获取股票列表

    官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id1

    Args:
        market: 市场类型，"A" 表示A股

    Returns:
        股票代码列表，包含股票代码和名称
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_stock_list")

        if not AKSHARE_AVAILABLE:
            # 返回模拟的股票列表
            mock_list = [
                {"stock_code": "000001", "stock_name": "平安银行"},
                {"stock_code": "000002", "stock_name": "万科A"},
                {"stock_code": "600000", "stock_name": "浦发银行"},
                {"stock_code": "600036", "stock_name": "招商银行"},
                {"stock_code": "601318", "stock_name": "中国平安"},
            ]
            result = {
                "market": market,
                "count": len(mock_list),
                "data_source": "mock_data",
                "stocks": mock_list
            }
            return json.dumps(result, ensure_ascii=False, indent=2)

        # 获取A股代码列表
        # 使用 akshare.stock_info_a_code_name（比 stock_zh_a_spot_em 更稳定）
        if market == "A":
            try:
                df = _retry_api_call(
                    ak.stock_info_a_code_name,
                    max_retries=3
                )
            except Exception as e:
                logging.error(f"akshare.stock_info_a_code_name 调用失败: {e}")
                raise
        else:
            return f"错误：不支持的市场类型 '{market}'"

        if df.empty:
            return "错误：未获取到股票列表"

        # 提取股票代码和名称
        # 官方文档显示列名为: code, name
        stocks = []
        for _, row in df.iterrows():
            stocks.append({
                "stock_code": row.get('code', ''),
                "stock_name": row.get('name', '')
            })

        result = {
            "market": market,
            "count": len(stocks),
            "data_source": "akshare",
            "stocks": stocks
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"错误：获取股票列表失败 - {str(e)}"


@tool
def get_realtime_quote(stock_code: str, runtime: ToolRuntime = None) -> str:
    """
    获取股票实时行情

    官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id14

    Args:
        stock_code: 股票代码（如 "000001", "600000"）

    Returns:
        实时行情数据，包括当前价格、涨跌幅、成交量等
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_realtime_quote")

        if not AKSHARE_AVAILABLE:
            # 返回模拟的实时行情
            mock_quote = {
                "stock_code": stock_code,
                "stock_name": f"股票{stock_code}",
                "price": 10.50,
                "change_pct": 0.05,
                "volume": 1000000,
                "data_source": "mock_data"
            }
            return json.dumps(mock_quote, ensure_ascii=False, indent=2)

        # 使用 akshare.stock_zh_a_spot_em 获取实时行情
        # 注意: 此接口可能连接不稳定，已添加重试机制
        try:
            df = _retry_api_call(
                ak.stock_zh_a_spot_em,
                max_retries=3
            )
        except Exception as e:
            logging.error(f"akshare.stock_zh_a_spot_em 调用失败: {e}")
            raise

        if df.empty:
            # 返回 JSON 格式的错误信息
            error_result = {
                "stock_code": stock_code,
                "data_source": "error",
                "error": "未获取到股票实时行情"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        # 筛选指定股票
        df = df[df['代码'] == stock_code]

        if df.empty:
            # 返回 JSON 格式的错误信息
            error_result = {
                "stock_code": stock_code,
                "data_source": "error",
                "error": "未找到股票实时行情"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        quote = df.iloc[0].to_dict()

        result = {
            "stock_code": stock_code,
            "quote": quote,
            "data_source": "akshare"
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        # 返回 JSON 格式的错误信息
        error_result = {
            "stock_code": stock_code,
            "data_source": "error",
            "error": f"获取实时行情失败: {str(e)}"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


@tool
def get_trade_calendar(start_date: str = "20240101", end_date: str = "20241231", runtime: ToolRuntime = None) -> str:
    """
    获取交易日历

    官方文档: https://akshare.akfamily.xyz/data/stock/stock.html#id20

    Args:
        start_date: 开始日期 (YYYYMMDD格式)
        end_date: 结束日期 (YYYYMMDD格式)

    Returns:
        交易日历列表
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_trade_calendar")

        if not AKSHARE_AVAILABLE:
            # 返回 JSON 格式的错误信息
            error_result = {
                "data_source": "error",
                "error": "akshare 不可用"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        # 使用 akshare.tool_trade_date_hist_sina 获取交易日历
        try:
            df = _retry_api_call(
                ak.tool_trade_date_hist_sina,
                max_retries=3
            )
        except Exception as e:
            logging.error(f"akshare.tool_trade_date_hist_sina 调用失败: {e}")
            # 返回 JSON 格式的错误信息
            error_result = {
                "data_source": "error",
                "error": f"akshare.tool_trade_date_hist_sina 调用失败: {str(e)}"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        if df.empty:
            # 返回 JSON 格式的错误信息
            error_result = {
                "data_source": "error",
                "error": "未获取到交易日历"
            }
            return json.dumps(error_result, ensure_ascii=False, indent=2)

        # 筛选日期范围
        # 确保 trade_date 列是字符串格式进行比较
        df['trade_date'] = df['trade_date'].astype(str)
        df = df[(df['trade_date'] >= start_date) & (df['trade_date'] <= end_date)]

        result = {
            "start_date": start_date,
            "end_date": end_date,
            "count": len(df),
            "data_source": "akshare",
            "trade_dates": df['trade_date'].tolist()
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        # 返回 JSON 格式的错误信息
        error_result = {
            "data_source": "error",
            "error": f"获取交易日历失败: {str(e)}"
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)
