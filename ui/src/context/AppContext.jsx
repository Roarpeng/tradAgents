import React, { useState, useEffect, createContext, useContext } from 'react'
import { 
  MessageSquare, Settings, Mail, BarChart3, TrendingUp, 
  Bell, Search, Send, X, ChevronRight, Cpu, 
  Sparkles, Globe, Shield, Zap, ArrowRight,
  CheckCircle, AlertCircle, Clock, Target
} from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

const AppContext = createContext()

export const useApp = () => useContext(AppContext)

export const AppProvider = ({ children }) => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      content: '您好！我是缠论量化交易分析助手。请输入您想分析的股票代码、行业或问题，我将为您提供专业的缠论技术分析、政策匹配分析和交易建议。',
      timestamp: new Date()
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [results, setResults] = useState([])
  const [selectedStock, setSelectedStock] = useState(null)
  const [activeTab, setActiveTab] = useState('chat')
  const [showConfig, setShowConfig] = useState(false)
  const [llmConfig, setLlmConfig] = useState({
    provider: 'coze',
    model: 'doubao-seed-1-8-251228',
    temperature: 0.7
  })
  const [emailConfig, setEmailConfig] = useState({
    smtpServer: '',
    port: 465,
    email: '',
    password: '',
    enabled: false
  })

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return
    
    const userMsg = {
      id: Date.now(),
      role: 'user',
      content: input,
      timestamp: new Date()
    }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setIsLoading(true)

    try {
      await new Promise(resolve => setTimeout(resolve, 1500))
      
      const mockResults = [
        { code: '600519', name: '贵州茅台', score: 8.5, pattern: '二类买点', direction: '支持', entry: 1650, stop: 1600, position: '30%' },
        { code: '000001', name: '平安银行', score: 7.2, pattern: '中枢突破', direction: '中性', entry: 12.5, stop: 11.8, position: '20%' },
        { code: '600036', name: '招商银行', score: 7.8, pattern: '三买确认', direction: '支持', entry: 35.2, stop: 33.5, position: '25%' },
        { code: '300750', name: '宁德时代', score: 6.9, pattern: '类二买', direction: '支持', entry: 245, stop: 230, position: '20%' },
      ]
      setResults(mockResults)

      const assistantMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: `已为您分析完成！发现 ${mockResults.length} 个符合条件的标的。\n\n重点关注：贵州茅台（600519）- 二类买点信号，符合政策导向，建议仓位30%。\n\n点击下方标的卡片查看详细缠论分析报告。`,
        timestamp: new Date(),
        results: mockResults
      }
      setMessages(prev => [...prev, assistantMsg])
    } catch (error) {
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: '分析过程中出现错误，请稍后重试。',
        timestamp: new Date()
      }])
    }
    setIsLoading(false)
  }

  return (
    <AppContext.Provider value={{
      messages, setMessages,
      input, setInput,
      isLoading,
      sendMessage,
      results, setResults,
      selectedStock, setSelectedStock,
      activeTab, setActiveTab,
      showConfig, setShowConfig,
      llmConfig, setLlmConfig,
      emailConfig, setEmailConfig
    }}>
      {children}
    </AppContext.Provider>
  )
}
