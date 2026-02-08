import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { useApp } from '../context/AppContext'
import { 
  Send, Sparkles, Settings, Cpu, ChevronDown, ChevronUp,
  Globe, Zap, Shield, BarChart3
} from 'lucide-react'

const InputArea = () => {
  const { input, setInput, sendMessage, isLoading } = useApp()
  const [showExamples, setShowExamples] = useState(false)

  const examples = [
    "分析半导体行业的投资机会",
    "600519贵州茅台的缠论技术形态",
    "新能源板块当前是否值得买入",
    "扫描当前符合二买信号的股票",
    "宏观经济对白酒行业的影响"
  ]

  return (
    <div className="p-4">
      <div className="glass rounded-2xl p-4">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              sendMessage()
            }
          }}
          placeholder="输入您想分析的股票代码、行业或问题..."
          className="w-full bg-transparent text-white placeholder-gray-500 resize-none focus:outline-none min-h-[60px]"
          rows={2}
        />
        
        <div className="flex items-center justify-between mt-3">
          <div className="flex items-center gap-2">
            <button 
              onClick={() => setShowExamples(!showExamples)}
              className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-gray-400 text-sm transition-colors"
            >
              <Sparkles size={14} />
              示例问题
              {showExamples ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            </button>
          </div>
          
          <div className="flex items-center gap-2">
            <button className="p-2 rounded-lg bg-white/5 hover:bg-white/10 text-gray-400 transition-colors">
              <Settings size={18} />
            </button>
            <button
              onClick={sendMessage}
              disabled={!input.trim() || isLoading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-primary-600 to-purple-600 text-white font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:opacity-90 transition-all"
            >
              <span>{isLoading ? '分析中...' : '发送分析'}</span>
              {!isLoading && <Send size={16} />}
            </button>
          </div>
        </div>

        <AnimatePresence>
          {showExamples && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-3 pt-3 border-t border-white/10"
            >
              <p className="text-xs text-gray-500 mb-2">试试这样问：</p>
              <div className="flex flex-wrap gap-2">
                {examples.map((ex, idx) => (
                  <button
                    key={idx}
                    onClick={() => setInput(ex)}
                    className="px-3 py-1.5 rounded-full bg-white/5 hover:bg-white/10 text-gray-400 text-sm transition-colors"
                  >
                    {ex}
                  </button>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="flex items-center justify-center gap-6 mt-4 text-xs text-gray-500">
        <span className="flex items-center gap-1">
          <Cpu size={12} />
          多Agent协同分析
        </span>
        <span className="flex items-center gap-1">
          <BarChart3 size={12} />
          缠论技术分析
        </span>
        <span className="flex items-center gap-1">
          <Globe size={12} />
          政策匹配
        </span>
        <span className="flex items-center gap-1">
          <Zap size={12} />
          实时信号
        </span>
      </div>
    </div>
  )
}

import { AnimatePresence } from 'framer-motion'

export default InputArea
