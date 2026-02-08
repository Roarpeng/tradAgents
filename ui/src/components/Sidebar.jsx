import React from 'react'
import { motion } from 'framer-motion'
import { useApp } from '../context/AppContext'
import { 
  MessageSquare, Settings, Mail, BarChart3, Bell, 
  Sparkles, ChevronRight, TrendingUp
} from 'lucide-react'

const Sidebar = () => {
  const { activeTab, setActiveTab, setShowConfig, results } = useApp()

  const menuItems = [
    { id: 'chat', icon: MessageSquare, label: '智能对话', badge: null },
    { id: 'analysis', icon: BarChart3, label: '分析报告', badge: results.length || null },
    { id: 'alerts', icon: Bell, label: '信号提醒', badge: 3 },
  ]

  return (
    <div className="w-64 glass-dark border-r border-white/5 flex flex-col">
      <div className="p-5 border-b border-white/5">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-purple-500 flex items-center justify-center">
            <TrendingUp size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-white font-bold">缠论量化</h1>
            <p className="text-xs text-gray-500">AI交易分析平台</p>
          </div>
        </div>
      </div>

      <div className="p-3">
        <div className="glass rounded-xl p-3 mb-3">
          <div className="flex items-center gap-2 text-xs text-gray-400 mb-2">
            <Sparkles size={12} />
            <span>今日统计</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div className="text-center p-2 rounded-lg bg-white/5">
              <p className="text-lg font-bold text-primary-400">12</p>
              <p className="text-xs text-gray-500">分析次数</p>
            </div>
            <div className="text-center p-2 rounded-lg bg-white/5">
              <p className="text-lg font-bold text-green-400">5</p>
              <p className="text-xs text-gray-500">信号数</p>
            </div>
          </div>
        </div>
      </div>

      <div className="flex-1 p-3">
        <div className="space-y-1">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center justify-between px-4 py-3 rounded-xl transition-all ${
                activeTab === item.id 
                  ? 'bg-primary-500/20 text-primary-400' 
                  : 'text-gray-400 hover:bg-white/5 hover:text-white'
              }`}
            >
              <div className="flex items-center gap-3">
                <item.icon size={18} />
                <span className="text-sm font-medium">{item.label}</span>
              </div>
              {item.badge && (
                <span className="px-2 py-0.5 rounded-full bg-primary-500/20 text-primary-400 text-xs">
                  {item.badge}
                </span>
              )}
            </button>
          ))}
        </div>
      </div>

      <div className="p-3 border-t border-white/5">
        <button
          onClick={() => setShowConfig(true)}
          className="w-full flex items-center justify-between px-4 py-3 rounded-xl text-gray-400 hover:bg-white/5 hover:text-white transition-all"
        >
          <div className="flex items-center gap-3">
            <Settings size={18} />
            <span className="text-sm font-medium">系统设置</span>
          </div>
          <ChevronRight size={16} />
        </button>
      </div>
    </div>
  )
}

export default Sidebar
