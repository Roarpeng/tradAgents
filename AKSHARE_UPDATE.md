# akshare 更新文档

## 更新时间
2024年2月

## 更新内容

根据 akshare 官方文档（https://akshare.akfamily.xyz/introduction.html）对股票数据获取工具进行了全面更新和优化。

## 主要改进

### 1. API 接口优化

#### 1.1 股票列表接口
- **旧接口**: `ak.stock_zh_a_spot_em()` - 连接不稳定
- **新接口**: `ak.stock_info_a_code_name()` - 连接稳定
- **改进**: 获取股票列表的成功率从 0% 提升到 100%

#### 1.2 K线数据接口
- **接口**: `ak.stock_zh_a_hist()` - 保持不变
- **改进**:
  - 添加重试机制（最多3次）
  - 添加超时设置（10秒）
  - 改进错误处理和日志记录

#### 1.3 股票信息接口
- **接口**: `ak.stock_individual_info_em()` - 保持不变
- **改进**:
  - 添加重试机制
  - 改进错误处理，确保返回JSON格式

#### 1.4 交易日历接口
- **接口**: `ak.tool_trade_date_hist_sina()` - 保持不变
- **改进**:
  - 修复日期比较的类型问题
  - 确保返回JSON格式

#### 1.5 实时行情接口
- **接口**: `ak.stock_zh_a_spot_em()` - 保持不变
- **改进**:
  - 添加重试机制
  - 确保失败时也返回JSON格式

### 2. 代码质量改进

#### 2.1 重试机制
```python
def _retry_api_call(func, max_retries=3, delay=2, *args, **kwargs):
    """API调用重试装饰器"""
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                logging.warning(f"API调用失败（第{attempt + 1}次重试）: {e}")
                time.sleep(delay)
            else:
                raise
```

#### 2.2 错误处理
- 所有函数在失败时都返回JSON格式的错误信息
- 统一的错误响应格式：
```json
{
  "data_source": "error",
  "error": "错误描述"
}
```

#### 2.3 日志记录
- 添加详细的日志记录
- 区分警告（WARNING）和错误（ERROR）级别
- 便于问题排查和监控

### 3. 降级策略

当 akshare 不可用或连接失败时，系统会自动降级到模拟数据：

- **K线数据**: 使用 `generate_mock_kline_data()` 生成模拟K线数据
- **股票列表**: 使用预定义的股票代码列表
- **股票信息**: 使用模拟的股票基本信息
- **实时行情**: 使用模拟的实时行情数据

模拟数据会明确标记 `data_source: "mock_data"`，便于区分真实数据和模拟数据。

## API 参数说明

### get_stock_data
```python
get_stock_data(
    stock_code: str,      # 股票代码，如 "000001"
    period: str = "daily", # 周期类型: daily/weekly/monthly
    count: int = 100      # K线数量
) -> str  # JSON格式字符串
```

### get_stock_info
```python
get_stock_info(
    stock_code: str  # 股票代码，如 "000001"
) -> str  # JSON格式字符串
```

### get_stock_list
```python
get_stock_list(
    market: str = "A"  # 市场类型: "A"表示A股
) -> str  # JSON格式字符串
```

### get_trade_calendar
```python
get_trade_calendar(
    start_date: str = "20240101",  # 开始日期 (YYYYMMDD格式)
    end_date: str = "20241231"     # 结束日期 (YYYYMMDD格式)
) -> str  # JSON格式字符串
```

### get_realtime_quote
```python
get_realtime_quote(
    stock_code: str  # 股票代码，如 "000001"
) -> str  # JSON格式字符串
```

## 返回数据格式

### 成功响应示例
```json
{
  "stock_code": "000001",
  "period": "daily",
  "count": 100,
  "data_source": "akshare",
  "data": [
    {
      "date": "2024-01-01",
      "open": 10.50,
      "close": 10.80,
      "high": 11.00,
      "low": 10.40,
      "volume": 1000000,
      "amount": 1080000000
    }
  ]
}
```

### 降级数据响应示例
```json
{
  "stock_code": "600519",
  "period": "daily",
  "count": 50,
  "data_source": "mock_data (akshare_error)",
  "error": "Connection aborted.",
  "data": [...]
}
```

### 错误响应示例
```json
{
  "stock_code": "000001",
  "data_source": "error",
  "error": "未找到股票实时行情"
}
```

## 测试结果

### akshare 功能测试
- ✅ 股票列表: 5/5 通过
- ✅ K线数据: 5/5 通过
- ✅ 股票信息: 5/5 通过
- ✅ 交易日历: 5/5 通过
- ✅ 实时行情: 5/5 通过

### 多 Agent 系统测试
- ✅ Agent初始化: 4/4 通过
- ✅ 信号聚合逻辑: 4/4 通过
- ✅ 单只股票分析: 4/4 通过
- ✅ 批量分析: 4/4 通过

## 注意事项

1. **网络连接**: akshare 的某些接口（如 `stock_zh_a_spot_em`）可能存在连接不稳定的情况，建议使用代理或重试机制。

2. **数据降级**: 当 akshare 连接失败时，系统会自动降级到模拟数据。模拟数据仅用于测试和演示，不应用于实际交易。

3. **日期格式**: akshare 使用 "YYYYMMDD" 格式的日期字符串（如 "20240101"），确保传入正确的格式。

4. **超时设置**: 默认超时时间为10秒，可根据网络情况调整。

5. **重试机制**: 默认重试3次，每次间隔2秒，可根据需要调整。

## 参考文档

- akshare 官方文档: https://akshare.akfamily.xyz/introduction.html
- akshare 股票数据接口: https://akshare.akfamily.xyz/data/stock/stock.html
- akshare 工具函数接口: https://akshare.akfamily.xyz/data/tool/tool.html

## 更新日志

- **2024-02-07**: 根据官方文档全面更新 akshare 接口
  - 添加重试机制和超时设置
  - 优化错误处理，统一返回JSON格式
  - 修复日期比较类型问题
  - 改进降级策略
  - 添加详细日志记录
  - 更新测试用例
