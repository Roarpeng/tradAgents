import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, TrendingUp, Shield, Globe, Target, Clock, AlertTriangle } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer } from 'recharts'

const StockDetail = ({ stock, onClose }) => {
  const mockChartData = [
    { date: '01-01', price: 1600 },
    { date: '01-08', price: 1620 },
    { date: '01-15', price: 1610 },
    { date: '01-22', price: 1640 },
    { date: '01-29', price: 1650 },
    { date: '02-05', price: 1660 },
  ]

  const analysisItems = [
    { icon: TrendingUp, label: '技术形态', value: stock.pattern, color: 'text-green-400' },
    { icon: Shield, label: '政策匹配', value: stock.direction, color: stock.direction === '支持' ? 'text-green-400' : 'text-yellow-400' },
    { icon: Globe, label: '行业板块', value: '白酒行业', color: 'text-blue-400' },
    { icon: Target, label: '综合评分', value: stock.score.toFixed(1), color: 'text-purple-400' },
  ]

  const riskItems = [
    { level: '高', desc: '股价处于相对高位', color: 'bg-red-500' },
    { level: '中', desc: '市场情绪波动影响', color: 'bg-yellow-500' },
    { level: '低', desc: '成交量略有萎缩', color: 'bg-blue-500' },
  ]

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4"
        onClick={onClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.9, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.9, y: 20 }}
          className="glass rounded-2xl w-full max-w-4xl max-h-[90vh] overflow-y-auto"
          onClick={e => e.stopPropagation()}
        >
          <div className="p-6">
            <div className="flex items-start justify-between mb-6">
              <div>
                <div className="flex items-center gap-3 mb-2">
                  <h2 className="text-2xl font-bold text-white">{stock.code}</h2>
                  <span className="px-3 py-1 rounded-full bg-primary-500/20 text-primary-400 text-sm">
                    {stock.name}
                  </span>
                </div>
                <p className="text-gray-400">缠论量化分析报告</p>
              </div>
              <button 
                onClick={onClose}
                className="p-2 rounded-lg bg-white/5 hover:bg-white/10 transition-colors"
              >
                <X size={20} className="text-gray-400" />
              </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
              <div className="lg:col-span-2">
                <div className="glass-dark rounded-xl p-4 mb-4">
                  <h3 className="text-sm font-medium text-gray-400 mb-4">价格走势图</h3>
                  <div className="h-48">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={mockChartData}>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                        <XAxis dataKey="date" stroke="#6b7280" fontSize={12} />
                        <YAxis stroke="#6b7280" fontSize={12} domain={['dataMin - 20', 'dataMax + 20']} />
                        <Line 
                          type="monotone" 
                          dataKey="price" 
                          stroke="#0ea5e9" 
                          strokeWidth={2}
                          dot={{ fill: '#0ea5e9', strokeWidth: 0, r: 4 }}
                          activeDot={{ r: 6, fill: '#0ea5e9' }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {analysisItems.map((item, idx) => (
                    <div key={idx} className="glass-dark rounded-xl p-4 text-center">
                      <item.icon size={20} className={item.color} />
                      <p className="text-xs text-gray-500 mt-2">{item.label}</p>
                      <p className={`text-lg font-bold ${item.color}`}>{item.value}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-4">
                <div className="glass-dark rounded-xl p-5">
                  <h3 className="text-sm font-medium text-gray-400 mb-4 flex items-center gap-2">
                    <Target size={16} />
                    交易建议
                  </h3>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center p-3 rounded-lg bg-green-500/10">
                      <span className="text-gray-400">入场价位</span>
                      <span className="text-green-400 font-mono font-bold">¥{stock.entry}</span>
                    </div>
                    <div className="flex justify-between items-center p-3 rounded-lg bg-red-500/10">
                      <span className="text-gray-400">止损价位</span>
                      <span className="text-red-400 font-mono font-bold">¥{stock.stop}</span>
                    </div>
                    <div className="flex justify-between items-center p-3 rounded-lg bg-primary-500/10">
                      <span className="text-gray-400">推荐仓位</span>
                      <span className="text-primary-400 font-mono font-bold">{stock.position}</span>
                    </div>
                  </div>
                </div>

                <div className="glass-dark rounded-xl p-5">
                  <h3 className="text-sm font-medium text-gray-400 mb-4 flex items-center gap-2">
                    <AlertTriangle size={16} />
                    风险提示
                  </h3>
                  <div className="space-y-2">
                    {riskItems.map((risk, idx) => (
                      <div key={idx} className="flex items-center gap-3 p-2 rounded-lg bg-white/5">
                        <div className={`w-2 h-2 rounded-full ${risk.color}`} />
                        <span className="text-gray-300 text-sm">{risk.desc}</span>
                        <span className={`text-xs px-2 py-0.5 rounded ${
                          risk.level === '高' ? 'bg-red-500/20 text-red-400' :
                          risk.level === '中' ? 'bg-yellow-500/20 text-yellow-400' :
                          'bg-blue-500/20 text-blue-400'
                        }`}>
                          {risk.level}风险
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            <div className="glass-dark rounded-xl p-5">
              <h3 className="text-sm font-medium text-gray-400 mb-4">缠论结构分析</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="p-4 rounded-lg bg-white/5">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-3 h-3 rounded-full bg-green-500" />
                    <span className="text-green-400 font-medium">中枢结构</span>
                  </div>
                  <p className="text-sm text-gray-400">构建30分钟级别中枢，当前处于中枢上沿附近</p>
                </div>
                <div className="p-4 rounded-lg bg-white/5">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-3 h-3 rounded-full bg-blue-500" />
                    <span className="text-blue-400 font-medium">买卖点识别</span>
                  </div>
                  <p className="text-sm text-gray-400">出现30分钟二类买点确认信号，可适量建仓</p>
                </div>
                <div className="p-4 rounded-lg bg-white/5">
                  <div className="flex items-center gap-2 mb-2">
                    <div className="w-3 h-3 rounded-full bg-purple-500" />
                    <span className="text-purple-400 font-medium">背驰判断</span>
                  </div>
                  <p className="text-sm text-gray-400">MACD黄白线回抽零轴，价格未创新低</p>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  )
}

export default StockDetail
