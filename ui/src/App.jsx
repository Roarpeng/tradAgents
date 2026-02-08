import React from 'react'
import { AppProvider } from './context/AppContext'
import Sidebar from './components/Sidebar'
import ChatArea from './components/ChatArea'
import InputArea from './components/InputArea'
import ConfigPanel from './components/ConfigPanel'

function App() {
  return (
    <AppProvider>
      <div className="h-screen flex overflow-hidden">
        <Sidebar />
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 flex flex-col overflow-hidden">
            <ChatArea />
            <InputArea />
          </div>
        </div>
        <ConfigPanel />
      </div>
    </AppProvider>
  )
}

export default App
