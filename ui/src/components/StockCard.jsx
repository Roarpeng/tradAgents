import React from 'react'
import { motion } from 'framer-motion'
import { useApp } from '../context/AppContext'
import { TrendingUp, TrendingDown, Target, Shield, ArrowUpRight } from 'lucide-react'

const StockCard = ({ stock }) => {
  const { setSelectedStock } = useApp()
  
  const getScoreColor = (score) => {
    if (score >= 8) return 'text-green-400'
    if (score >= 6) return 'text-yellow-400'
    return 'text-red-400'
  }
  
  const getDirectionColor = (direction) => {
    if (direction === '支持') return 'bg-green-500/20 text-green-400'
    if (direction === '中性') return 'bg-yellow-500/20 text-yellow-400'
    return 'bg-red-500/20 text-red-400'
  }
  
  const getPatternColor = (pattern) => {
    if (pattern && pattern.includes('买点')) return 'from-green-500/20 to-green-500/5'
    if (pattern && pattern.includes('中枢')) return 'from-yellow-500/20 to-yellow-500/5'
    return 'from-red-500/20 to-red-500/5'
  }

  return (
    <motion.div
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      onClick={() => setSelectedStock(stock)}
      className="glass rounded-xl p-4 cursor-pointer stock-card gradient-border"
    >
      <div className="flex items-start justify-between mb-3">
        <div>
          <h4 className="text-lg font-bold text-white">{stock.code}</h4>
          <p className="text-sm text-gray-400">{stock.name}</p>
        </div>
        <div className={`text-2xl font-bold ${getScoreColor(stock.score)}`}>
          {stock.score.toFixed(1)}
        </div>
      </div>
      
      <div className="flex items-center gap-2 mb-3">
        <span className={`px-2 py-1 rounded-full text-xs ${getDirectionColor(stock.direction)}`}>
          {stock.direction}
        </span>
        <span className={`px-2 py-1 rounded-full text-xs bg-gradient-to-r ${getPatternColor(stock.pattern)} text-gray-300`}>
          {stock.pattern}
        </span>
      </div>
      
      <div className="grid grid-cols-3 gap-2 text-xs">
        <div className="text-center p-2 rounded-lg bg-white/5">
          <p className="text-gray-500 mb-1">入场价</p>
          <p className="text-green-400 font-mono">¥{stock.entry}</p>
        </div>
        <div className="text-center p-2 rounded-lg bg-white/5">
          <p className="text-gray-500 mb-1">止损价</p>
          <p className="text-red-400 font-mono">¥{stock.stop}</p>
        </div>
        <div className="text-center p-2 rounded-lg bg-white/5">
          <p className="text-gray-500 mb-1">仓位</p>
          <p className="text-primary-400 font-mono">{stock.position}</p>
        </div>
      </div>
      
      <div className="mt-3 flex items-center justify-between">
        <span className="text-xs text-gray-500 flex items-center gap-1">
          <ArrowUpRight size={12} />
          查看详情
        </span>
        <TrendingUp size={16} className="text-primary-500" />
      </div>
    </motion.div>
  )
}

export default StockCard
