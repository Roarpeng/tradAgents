import React from 'react'
import { motion } from 'framer-motion'
import { useApp } from '../context/AppContext'
import StockCard from './StockCard'
import StockDetail from './StockDetail'

const MessageBubble = ({ message }) => {
  const isUser = message.role === 'user'
  
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div className={`max-w-[80%] ${isUser ? 'order-2' : 'order-1'}`}>
        {!isUser && (
          <div className="flex items-center gap-2 mb-2">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary-500 to-purple-500 flex items-center justify-center">
              <Cpu size={16} className="text-white" />
            </div>
            <span className="text-sm text-gray-400">缠论分析助手</span>
          </div>
        )}
        <div className={`rounded-2xl px-5 py-3 ${
          isUser 
            ? 'bg-gradient-to-r from-primary-600 to-purple-600 text-white rounded-br-sm' 
            : 'glass text-gray-100 rounded-bl-sm'
        }`}>
          <p className="whitespace-pre-wrap text-sm leading-relaxed">{message.content}</p>
        </div>
        <div className={`text-xs text-gray-500 mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
          {message.timestamp.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </motion.div>
  )
}

const LoadingIndicator = () => (
  <div className="flex items-center gap-2 p-4">
    <div className="flex gap-1">
      {[0, 1, 2].map((i) => (
        <motion.div
          key={i}
          className="w-2 h-2 rounded-full bg-primary-500"
          animate={{ scale: [1, 1.5, 1], opacity: [0.5, 1, 0.5] }}
          transition={{ duration: 1, repeat: Infinity, delay: i * 0.2 }}
        />
      ))}
    </div>
    <span className="text-gray-400 text-sm">正在分析中...</span>
  </div>
)

const ChatArea = () => {
  const { messages, isLoading, results, selectedStock, setSelectedStock } = useApp()
  const messagesEndRef = React.useRef(null)

  React.useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        
        {isLoading && <LoadingIndicator />}
        
        {results.length > 0 && !selectedStock && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-4"
          >
            <h3 className="text-sm font-medium text-gray-400 mb-3 flex items-center gap-2">
              <TrendingUp size={16} />
              分析结果 - 共 {results.length} 个标的
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 gap-3">
              {results.map((stock, idx) => (
                <motion.div
                  key={stock.code}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.1 }}
                >
                  <StockCard stock={stock} />
                </motion.div>
              ))}
            </div>
          </motion.div>
        )}
        
        {selectedStock && (
          <StockDetail stock={selectedStock} onClose={() => setSelectedStock(null)} />
        )}
        
        <div ref={messagesEndRef} />
      </div>
    </div>
  )
}

export default ChatArea
