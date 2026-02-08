# 政策搜索工具修复文档

## 问题描述

在调用 `search_policy_news` 工具时，出现以下错误：

```
搜索政策新闻失败: SearchClient.web_search() got an unexpected keyword argument 'time_range'
```

## 问题原因

在 `src/tools/policy_analysis_tool.py` 文件中，两个函数使用了错误的 API 方法：

1. `_analyze_policy_impact_internal()` 函数（第 27-33 行）
2. `search_policy_news()` 函数（第 117-127 行）

这两个函数都调用了 `SearchClient.web_search()` 方法，并传递了 `time_range` 参数。

根据 **coze-coding-dev-sdk** 的 API 文档：
- `web_search()` 方法**不支持** `time_range` 参数
- `search()` 方法**支持** `time_range` 参数

### 错误代码示例

```python
# 错误：web_search() 不支持 time_range 参数
response = client.web_search(
    query=query,
    count=5,
    time_range=time_range,  # ❌ 不支持的参数
    need_summary=True
)
```

## 修复方案

将 `client.web_search()` 改为 `client.search()`，并指定 `search_type="web"` 参数。

### 修复后的代码

```python
# 正确：search() 方法支持 time_range 参数
response = client.search(
    query=query,
    search_type="web",  # 明确指定搜索类型为 web
    count=5,
    time_range=time_range,  # ✓ 支持的参数
    need_summary=True
)
```

## 修复内容

### 1. 修复 `_analyze_policy_impact_internal()` 函数

**位置**: `src/tools/policy_analysis_tool.py` 第 27-33 行

**修改前**:
```python
response = search_client.web_search(
    query=f"{industry}行业 政策 支持导向 发展前景",
    count=10,
    time_range="1m",
    need_summary=True
)
```

**修改后**:
```python
response = search_client.search(
    query=f"{industry}行业 政策 支持导向 发展前景",
    search_type="web",
    count=10,
    time_range="1m",
    need_summary=True
)
```

### 2. 修复 `search_policy_news()` 函数

**位置**: `src/tools/policy_analysis_tool.py` 第 117-127 行

**修改前**:
```python
response = client.web_search(
    query=query,
    count=5,
    time_range=time_range,
    need_summary=True
)
```

**修改后**:
```python
response = client.search(
    query=query,
    search_type="web",
    count=5,
    time_range=time_range,
    need_summary=True
)
```

## API 对比

### `web_search()` 方法

```python
client.web_search(
    query: str,
    count: Optional[int] = 10,
    need_summary: Optional[bool] = True
) -> SearchResponse
```

**特点**:
- 简化的 web 搜索接口
- **不支持** `time_range` 参数
- 适合快速搜索

### `search()` 方法

```python
client.search(
    query: str,
    search_type: str = "web",        # 可选: web, web_summary, image
    count: Optional[int] = 10,
    need_content: Optional[bool] = False,
    need_url: Optional[bool] = False,
    sites: Optional[str] = None,
    block_hosts: Optional[str] = None,
    need_summary: Optional[bool] = True,
    time_range: Optional[str] = None  # ✓ 支持
) -> SearchResponse
```

**特点**:
- 完整的搜索接口
- **支持** `time_range` 参数
- 支持更多高级过滤选项

## 测试结果

### 政策搜索测试

```
======================================================================
测试搜索政策新闻
======================================================================

测试1: 搜索近期政策热点（7天内）
✓ 成功搜索到 5 条新闻
  关键词: 近期政策热点
  时间范围: 7d

测试2: 搜索新能源政策（不指定时间范围）
✓ 成功搜索到 5 条新闻
  关键词: 新能源政策

✅ 所有测试通过！
```

### 多 Agent 系统测试

```
✅ Agent初始化测试: 通过
✅ 信号聚合逻辑测试: 通过
✅ 单只股票分析测试: 通过
✅ 批量分析测试: 通过

总计：4/4 个测试用例通过
🎉 所有测试用例通过！
```

## 使用示例

### 基本用法

```python
from tools.policy_analysis_tool import search_policy_news

# 搜索7天内的政策新闻
result = search_policy_news.invoke({
    "keyword": "半导体政策",
    "time_range": "7d"
})
```

### 不指定时间范围

```python
# 搜索所有时间范围的政策新闻
result = search_policy_news.invoke({
    "keyword": "新能源政策"
})
```

### 时间范围参数说明

| 参数值 | 说明 |
|-------|------|
| "1d"   | 最近1天 |
| "7d"   | 最近7天 |
| "1m"   | 最近1个月 |
| "1y"   | 最近1年 |

## 注意事项

1. **API 方法选择**:
   - 如果需要使用 `time_range` 参数，必须使用 `search()` 方法
   - 如果只需要简单搜索，可以使用 `web_search()` 方法

2. **search_type 参数**:
   - 当使用 `search()` 方法时，建议明确指定 `search_type="web"`
   - 其他可选值: `web_summary`, `image`

3. **向后兼容**:
   - 本次修复不会影响现有功能
   - 所有测试用例均已通过

## 相关文件

- `src/tools/policy_analysis_tool.py` - 政策分析工具（已修复）
- `tests/test_policy_search.py` - 政策搜索测试（新建）
- POLICY_SEARCH_FIX.md - 本文档

## 更新日志

- **2024-02-08**: 修复 `search_policy_news` 和 `_analyze_policy_impact_internal` 中的 API 调用错误
