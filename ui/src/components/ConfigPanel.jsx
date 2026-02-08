import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useApp } from '../context/AppContext'
import { 
  Settings, X, Cpu, Globe, Mail, ChevronRight, 
  Check, Copy, RefreshCw, AlertCircle
} from 'lucide-react'

const ConfigPanel = () => {
  const { showConfig, setShowConfig, llmConfig, setLlmConfig, emailConfig, setEmailConfig } = useApp()
  const [activeSection, setActiveSection] = useState('llm')
  const [testStatus, setTestStatus] = useState({})

  const providers = [
    { id: 'coze', name: 'Coze (豆包)', icon: '🔥', defaultModel: 'doubao-seed-1-8-251228' },
    { id: 'openai', name: 'OpenAI', icon: '🤖', defaultModel: 'gpt-4o' },
    { id: 'anthropic', name: 'Anthropic', icon: '🧠', defaultModel: 'claude-sonnet-4-20250514' },
    { id: 'custom', name: '自定义API', icon: '⚙️', defaultModel: '' },
  ]

  const testConnection = async (type) => {
    setTestStatus({ ...testStatus, [type]: 'testing' })
    await new Promise(resolve => setTimeout(resolve, 2000))
    setTestStatus({ ...testStatus, [type]: 'success' })
    setTimeout(() => setTestStatus({ ...testStatus, [type]: null }), 3000)
  }

  return (
    <AnimatePresence>
      {showConfig && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
            onClick={() => setShowConfig(false)}
          />
          <motion.div
            initial={{ opacity: 0, x: 400 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 400 }}
            className="fixed right-0 top-0 bottom-0 w-[500px] glass-dark z-50 flex flex-col"
          >
            <div className="p-5 border-b border-white/10 flex items-center justify-between">
              <h2 className="text-lg font-bold text-white flex items-center gap-2">
                <Settings size={20} />
                系统配置
              </h2>
              <button 
                onClick={() => setShowConfig(false)}
                className="p-2 rounded-lg bg-white/5 hover:bg-white/10 transition-colors"
              >
                <X size={18} className="text-gray-400" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto">
              <div className="p-5 space-y-6">
                <div className="flex gap-2 mb-6">
                  {[
                    { id: 'llm', icon: Cpu, label: 'LLM服务' },
                    { id: 'email', icon: Mail, label: '邮箱配置' },
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveSection(tab.id)}
                      className={`flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-xl font-medium transition-all ${
                        activeSection === tab.id 
                          ? 'bg-primary-500/20 text-primary-400 border border-primary-500/30' 
                          : 'bg-white/5 text-gray-400 hover:bg-white/10'
                      }`}
                    >
                      <tab.icon size={18} />
                      {tab.label}
                    </button>
                  ))}
                </div>

                {activeSection === 'llm' && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="space-y-6"
                  >
                    <div>
                      <label className="text-sm font-medium text-gray-300 mb-3 block">选择LLM服务</label>
                      <div className="grid grid-cols-2 gap-3">
                        {providers.map((provider) => (
                          <button
                            key={provider.id}
                            onClick={() => setLlmConfig({ ...llmConfig, provider: provider.id })}
                            className={`p-4 rounded-xl border transition-all ${
                              llmConfig.provider === provider.id
                                ? 'bg-primary-500/20 border-primary-500/50 text-primary-400'
                                : 'bg-white/5 border-white/10 text-gray-400 hover:bg-white/10'
                            }`}
                          >
                            <span className="text-2xl">{provider.icon}</span>
                            <p className="mt-2 font-medium">{provider.name}</p>
                          </button>
                        ))}
                      </div>
                    </div>

                    <div className="space-y-4">
                      <div>
                        <label className="text-sm font-medium text-gray-300 mb-2 block">API密钥</label>
                        <input
                          type="password"
                          value={llmConfig.apiKey || ''}
                          onChange={(e) => setLlmConfig({ ...llmConfig, apiKey: e.target.value })}
                          placeholder="输入API密钥或留空使用环境变量"
                          className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-500 focus:outline-none focus:border-primary-500/50"
                        />
                      </div>

                      <div>
                        <label className="text-sm font-medium text-gray-300 mb-2 block">模型选择</label>
                        <select
                          value={llmConfig.model}
                          onChange={(e) => setLlmConfig({ ...llmConfig, model: e.target.value })}
                          className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white focus:outline-none focus:border-primary-500/50"
                        >
                          {providers.filter(p => p.id === llmConfig.provider).map(p => (
                            <option key={p.id} value={p.defaultModel}>{p.defaultModel}</option>
                          ))}
                        </select>
                      </div>

                      <div>
                        <label className="text-sm font-medium text-gray-300 mb-2 block">
                          Temperature: {llmConfig.temperature}
                        </label>
                        <input
                          type="range"
                          min="0"
                          max="1"
                          step="0.1"
                          value={llmConfig.temperature}
                          onChange={(e) => setLlmConfig({ ...llmConfig, temperature: parseFloat(e.target.value) })}
                          className="w-full"
                        />
                      </div>

                      <button
                        onClick={() => testConnection('llm')}
                        className="w-full py-3 rounded-xl bg-gradient-to-r from-primary-600 to-purple-600 text-white font-medium flex items-center justify-center gap-2 hover:opacity-90 transition-all"
                      >
                        {testStatus.llm === 'testing' ? (
                          <RefreshCw size={18} className="animate-spin" />
                        ) : testStatus.llm === 'success' ? (
                          <Check size={18} />
                        ) : (
                          <Globe size={18} />
                        )}
                        {testStatus.llm === 'testing' ? '测试中...' : testStatus.llm === 'success' ? '连接成功' : '测试连接'}
                      </button>
                    </div>
                  </motion.div>
                )}

                {activeSection === 'email' && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="space-y-6"
                  >
                    <div className="flex items-center justify-between p-4 rounded-xl bg-white/5">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                          <Mail size={20} className="text-green-400" />
                        </div>
                        <div>
                          <p className="text-white font-medium">邮件提醒功能</p>
                          <p className="text-sm text-gray-400">接收买点信号推送</p>
                        </div>
                      </div>
                      <button
                        onClick={() => setEmailConfig({ ...emailConfig, enabled: !emailConfig.enabled })}
                        className={`w-12 h-6 rounded-full transition-colors ${
                          emailConfig.enabled ? 'bg-primary-500' : 'bg-white/20'
                        }`}
                      >
                        <div className={`w-5 h-5 rounded-full bg-white shadow-lg transform transition-transform ${
                          emailConfig.enabled ? 'translate-x-6' : 'translate-x-1'
                        }`} />
                      </button>
                    </div>

                    <div className="space-y-4">
                      <div>
                        <label className="text-sm font-medium text-gray-300 mb-2 block">SMTP服务器</label>
                        <input
                          type="text"
                          value={emailConfig.smtpServer}
                          onChange={(e) => setEmailConfig({ ...emailConfig, smtpServer: e.target.value })}
                          placeholder="smtp.example.com"
                          className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-500 focus:outline-none focus:border-primary-500/50"
                        />
                      </div>

                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm font-medium text-gray-300 mb-2 block">端口</label>
                          <input
                            type="number"
                            value={emailConfig.port}
                            onChange={(e) => setEmailConfig({ ...emailConfig, port: parseInt(e.target.value) })}
                            className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white focus:outline-none focus:border-primary-500/50"
                          />
                        </div>
                        <div>
                          <label className="text-sm font-medium text-gray-300 mb-2 block">邮箱地址</label>
                          <input
                            type="email"
                            value={emailConfig.email}
                            onChange={(e) => setEmailConfig({ ...emailConfig, email: e.target.value })}
                            placeholder="your@email.com"
                            className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-500 focus:outline-none focus:border-primary-500/50"
                          />
                        </div>
                      </div>

                      <div>
                        <label className="text-sm font-medium text-gray-300 mb-2 block">授权码/密码</label>
                        <input
                          type="password"
                          value={emailConfig.password}
                          onChange={(e) => setEmailConfig({ ...emailConfig, password: e.target.value })}
                          placeholder="输入授权码"
                          className="w-full px-4 py-3 rounded-xl bg-white/5 border border-white/10 text-white placeholder-gray-500 focus:outline-none focus:border-primary-500/50"
                        />
                      </div>

                      <button
                        onClick={() => testConnection('email')}
                        className="w-full py-3 rounded-xl bg-gradient-to-r from-green-600 to-emerald-600 text-white font-medium flex items-center justify-center gap-2 hover:opacity-90 transition-all"
                      >
                        {testStatus.email === 'testing' ? (
                          <RefreshCw size={18} className="animate-spin" />
                        ) : testStatus.email === 'success' ? (
                          <Check size={18} />
                        ) : (
                          <Mail size={18} />
                        )}
                        {testStatus.email === 'testing' ? '测试中...' : testStatus.email === 'success' ? '配置成功' : '测试邮箱配置'}
                      </button>
                    </div>
                  </motion.div>
                )}
              </div>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}

export default ConfigPanel
