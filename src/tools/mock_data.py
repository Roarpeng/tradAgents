"""
数据获取降级方案
当 akshare 连接失败时，使用模拟数据作为降级方案
"""
import json
import random
from datetime import datetime, timedelta
import pandas as pd


# 模拟股票数据
MOCK_STOCK_DATA = {
    "600519": {
        "name": "贵州茅台",
        "industry": "白酒",
        "sector": "可选消费",
        "base_price": 1650.00,
        "trend": "up"
    },
    "000001": {
        "name": "平安银行",
        "industry": "银行",
        "sector": "金融",
        "base_price": 12.50,
        "trend": "stable"
    },
    "600036": {
        "name": "招商银行",
        "industry": "银行",
        "sector": "金融",
        "base_price": 32.00,
        "trend": "up"
    },
    "000858": {
        "name": "五粮液",
        "industry": "白酒",
        "sector": "可选消费",
        "base_price": 155.00,
        "trend": "up"
    },
    "300750": {
        "name": "宁德时代",
        "industry": "新能源",
        "sector": "新能源汽车",
        "base_price": 180.00,
        "trend": "up"
    },
    "688981": {
        "name": "中芯国际",
        "industry": "半导体",
        "sector": "科技",
        "base_price": 45.00,
        "trend": "stable"
    }
}


def generate_mock_kline_data(stock_code: str, count: int = 250) -> list:
    """
    生成模拟K线数据

    Args:
        stock_code: 股票代码
        count: 数据条数

    Returns:
        模拟的K线数据列表
    """
    if stock_code not in MOCK_STOCK_DATA:
        return []

    stock_info = MOCK_STOCK_DATA[stock_code]
    base_price = stock_info["base_price"]
    trend = stock_info["trend"]

    data = []
    current_date = datetime.now() - timedelta(days=count)

    # 初始价格
    current_price = base_price * (0.9 + random.random() * 0.2)  # 基础价格上下浮动10%

    for i in range(count):
        # 模拟价格波动
        volatility = 0.02  # 日波动率2%

        if trend == "up":
            drift = 0.001  # 上涨趋势
        elif trend == "down":
            drift = -0.001  # 下跌趋势
        else:
            drift = 0  # 震荡

        change = (random.random() - 0.5) * 2 * volatility + drift
        open_price = current_price * (1 + change * 0.5)
        close_price = current_price * (1 + change)
        high_price = max(open_price, close_price) * (1 + abs(random.random()) * 0.01)
        low_price = min(open_price, close_price) * (1 - abs(random.random()) * 0.01)

        # 成交量
        volume = random.randint(1000000, 10000000) * (1 + (close_price / base_price))

        data.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "open": round(open_price, 2),
            "close": round(close_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "volume": volume,
            "amount": round(volume * close_price, 2)
        })

        current_price = close_price
        current_date += timedelta(days=1)

        # 跳过周末
        if current_date.weekday() >= 5:
            i -= 1

    return data


def get_mock_stock_info(stock_code: str) -> dict:
    """
    获取模拟股票信息

    Args:
        stock_code: 股票代码

    Returns:
        模拟的股票信息
    """
    if stock_code not in MOCK_STOCK_DATA:
        return {
            "stock_code": stock_code,
            "name": "未知股票",
            "industry": "未知",
            "sector": "未知"
        }

    stock_info = MOCK_STOCK_DATA[stock_code]
    base_price = stock_info["base_price"]

    return {
        "股票代码": stock_code,
        "股票名称": stock_info["name"],
        "行业": stock_info["industry"],
        "所属板块": stock_info["sector"],
        "最新价": round(base_price * (0.95 + random.random() * 0.1), 2),
        "市盈率-动态": round(random.uniform(10, 50), 2),
        "市净率": round(random.uniform(1, 10), 2),
        "总市值": f"{random.randint(100, 5000)}亿",
        "流通市值": f"{random.randint(80, 4000)}亿"
    }


def get_mock_stock_list(industry: str = None) -> list:
    """
    获取模拟股票列表

    Args:
        industry: 行业过滤（可选）

    Returns:
        模拟的股票列表
    """
    result = []

    for code, info in MOCK_STOCK_DATA.items():
        if industry:
            if industry in info["industry"] or industry in info["sector"]:
                result.append({
                    "code": code,
                    "name": info["name"],
                    "industry": info["industry"],
                    "sector": info["sector"],
                    "price": round(info["base_price"] * (0.95 + random.random() * 0.1), 2),
                    "change_pct": round((random.random() - 0.5) * 10, 2)
                })
        else:
            result.append({
                "code": code,
                "name": info["name"],
                "industry": info["industry"],
                "sector": info["sector"],
                "price": round(info["base_price"] * (0.95 + random.random() * 0.1), 2),
                "change_pct": round((random.random() - 0.5) * 10, 2)
            })

    return result


def check_akshare_available() -> bool:
    """
    检查 akshare 是否可用

    Returns:
        True 表示可用，False 表示不可用
    """
    try:
        import akshare as ak
        # 尝试获取一个简单的数据来测试连接
        df = ak.tool_trade_date_hist_sina()
        return not df.empty
    except Exception as e:
        return False


def generate_chunlun_trend_data(trend_type: str = "up", count: int = 100) -> list:
    """
    生成符合缠论趋势特征的模拟数据
    用于测试缠论分析工具

    Args:
        trend_type: 趋势类型，"up"（上涨）、"down"（下跌）、"consolidation"（盘整）
        count: K线数量

    Returns:
        符合缠论特征的K线数据
    """
    data = []
    current_date = datetime.now() - timedelta(days=count)

    if trend_type == "up":
        # 上涨趋势：高点和低点都逐步抬高
        base_price = 10.00
        current_price = base_price
        trend_step = 0.02  # 每次上涨2%

        for i in range(count):
            # 构造三段式上涨结构
            stage = i % 30
            if stage < 10:
                # 第一笔上涨
                drift = trend_step
            elif stage < 20:
                # 第二笔回调
                drift = -trend_step * 0.618
            else:
                # 第三笔突破
                drift = trend_step * 1.2

            volatility = 0.015
            change = drift + (random.random() - 0.5) * 2 * volatility

            open_price = current_price
            close_price = current_price * (1 + change)
            high_price = max(open_price, close_price) * (1 + abs(random.random()) * 0.008)
            low_price = min(open_price, close_price) * (1 - abs(random.random()) * 0.008)

            volume = random.randint(500000, 2000000)
            if change > 0:
                volume *= 1.2  # 上涨放量

            data.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "open": round(open_price, 2),
                "close": round(close_price, 2),
                "high": round(high_price, 2),
                "low": round(low_price, 2),
                "volume": volume,
                "amount": round(volume * close_price, 2)
            })

            current_price = close_price
            current_date += timedelta(days=1)

            if current_date.weekday() >= 5:
                i -= 1

    elif trend_type == "down":
        # 下跌趋势：高点和低点都逐步降低
        base_price = 20.00
        current_price = base_price
        trend_step = -0.02  # 每次下跌2%

        for i in range(count):
            stage = i % 30
            if stage < 10:
                drift = trend_step
            elif stage < 20:
                drift = -trend_step * 0.618
            else:
                drift = trend_step * 1.2

            volatility = 0.015
            change = drift + (random.random() - 0.5) * 2 * volatility

            open_price = current_price
            close_price = current_price * (1 + change)
            high_price = max(open_price, close_price) * (1 + abs(random.random()) * 0.008)
            low_price = min(open_price, close_price) * (1 - abs(random.random()) * 0.008)

            volume = random.randint(500000, 2000000)
            if change < 0:
                volume *= 1.2  # 下跌放量

            data.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "open": round(open_price, 2),
                "close": round(close_price, 2),
                "high": round(high_price, 2),
                "low": round(low_price, 2),
                "volume": volume,
                "amount": round(volume * close_price, 2)
            })

            current_price = close_price
            current_date += timedelta(days=1)

            if current_date.weekday() >= 5:
                i -= 1

    else:
        # 盘整：价格在一个区间内波动
        base_price = 15.00
        lower_bound = base_price * 0.95
        upper_bound = base_price * 1.05

        current_price = base_price

        for i in range(count):
            # 在区间内波动
            change = (random.random() - 0.5) * 0.04

            # 防止突破边界
            if current_price + change > upper_bound:
                change = -abs(change)
            elif current_price + change < lower_bound:
                change = abs(change)

            open_price = current_price
            close_price = current_price * (1 + change)
            high_price = max(open_price, close_price) * (1 + abs(random.random()) * 0.005)
            low_price = min(open_price, close_price) * (1 - abs(random.random()) * 0.005)

            volume = random.randint(300000, 1500000)

            data.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "open": round(open_price, 2),
                "close": round(close_price, 2),
                "high": round(high_price, 2),
                "low": round(low_price, 2),
                "volume": volume,
                "amount": round(volume * close_price, 2)
            })

            current_price = close_price
            current_date += timedelta(days=1)

            if current_date.weekday() >= 5:
                i -= 1

    return data


def generate_chunlun_bi_data(stock_code: str, count: int = 100) -> list:
    """
    生成有明显分型和笔特征的模拟数据
    用于测试缠论笔分析

    Args:
        stock_code: 股票代码
        count: K线数量

    Returns:
        有明显分型特征的K线数据
    """
    if stock_code not in MOCK_STOCK_DATA:
        stock_info = {
            "name": "测试股票",
            "base_price": 10.00,
            "trend": "up"
        }
    else:
        stock_info = MOCK_STOCK_DATA[stock_code]

    base_price = stock_info.get("base_price", 10.00)
    current_price = base_price

    data = []
    current_date = datetime.now() - timedelta(days=count)

    # 每隔5-10根K线构造一个明显的分型
    bi_length = random.randint(5, 10)

    for i in range(count):
        if i % bi_length == 0:
            bi_length = random.randint(5, 10)
            # 构造顶分型
            if random.random() > 0.5:
                # 顶分型：中间K线高点最高
                open_price = current_price
                high_price = current_price * 1.02
                close_price = current_price * 0.99
                low_price = current_price * 0.98
            else:
                # 底分型：中间K线低点最低
                open_price = current_price
                high_price = current_price * 1.01
                close_price = current_price * 1.02
                low_price = current_price * 0.98
        else:
            # 普通K线
            change = (random.random() - 0.5) * 0.02
            open_price = current_price
            close_price = current_price * (1 + change)
            high_price = max(open_price, close_price) * (1 + abs(random.random()) * 0.005)
            low_price = min(open_price, close_price) * (1 - abs(random.random()) * 0.005)

        volume = random.randint(500000, 2000000)

        data.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "open": round(open_price, 2),
            "close": round(close_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "volume": volume,
            "amount": round(volume * close_price, 2)
        })

        current_price = close_price
        current_date += timedelta(days=1)

        if current_date.weekday() >= 5:
            i -= 1

    return data


def check_akshare_available() -> bool:
    """
    检查 akshare 是否可用

    Returns:
        True 表示可用，False 表示不可用
    """
    try:
        import akshare as ak
        # 简单的连接测试
        df = ak.stock_zh_a_spot_em()
        return True
    except:
        return False
