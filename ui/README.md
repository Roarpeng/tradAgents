# 缠论量化交易分析平台 - 前端UI

## 技术栈

- **React 18** - UI框架
- **Tailwind CSS** - 样式框架
- **Framer Motion** - 动画库
- **Recharts** - 图表库
- **Lucide React** - 图标库
- **Vite** - 构建工具

## 功能特性

### 1. 智能对话系统
- 自然语言输入股票代码、行业或问题
- 多Agent协同分析
- 实时分析状态展示

### 2. LLM服务配置
- 支持多种Provider：Coze、OpenAI、Anthropic、自定义API
- API密钥管理
- 模型选择
- Temperature参数调节
- 连接测试

### 3. 邮箱配置
- SMTP服务器配置
- 邮件提醒功能开关
- 买点信号推送

### 4. 分析结果展示
- 标的卡片展示
- 综合评分
- 缠论形态识别
- 政策匹配度
- 交易建议（入场价、止损价、仓位）

### 5. 标的详情
- 价格走势图
- 缠论结构分析
- 中枢结构
- 买卖点识别
- 背驰判断
- 风险提示

## 项目结构

```
ui/
├── src/
│   ├── components/
│   │   ├── ChatArea.jsx      # 聊天区域
│   │   ├── InputArea.jsx     # 输入区域
│   │   ├── StockCard.jsx     # 标的卡片
│   │   ├── StockDetail.jsx   # 标的详情弹窗
│   │   ├── Sidebar.jsx       # 侧边栏
│   │   └── ConfigPanel.jsx   # 配置面板
│   ├── context/
│   │   └── AppContext.jsx    # 应用状态管理
│   ├── App.jsx               # 主应用组件
│   ├── main.jsx              # 入口文件
│   └── index.css             # 全局样式
├── public/
│   └── vite.svg
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## 安装与运行

```bash
# 安装依赖
cd ui
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build

# 预览构建结果
npm run preview
```

## 设计亮点

1. **现代化深色主题**
   - 深蓝渐变背景
   - 毛玻璃效果(Glassmorphism)
   - 渐变边框

2. **流畅动画**
   - 消息气泡入场动画
   - 卡片悬停效果
   - 弹窗过渡动画
   - 加载状态动画

3. **交互优化**
   - 示例问题快速填充
   - 配置面板侧边栏
   - 实时连接测试
   - 状态反馈提示

4. **专业数据展示**
   - 综合评分可视化
   - 价格趋势图
   - 多维度分析卡片
   - 风险等级标识
