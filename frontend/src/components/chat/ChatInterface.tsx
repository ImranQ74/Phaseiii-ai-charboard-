"use client"

import { useChat } from '@/hooks/use-chat'
import { MessageList } from './MessageList'
import { MessageInput } from './MessageInput'
import { AlertCircle } from 'lucide-react'

interface ChatInterfaceProps {
  userId: string
}

export function ChatInterface({ userId }: ChatInterfaceProps) {
  const { messages, loading, error, sendMessage, clearChat } = useChat({ userId })

  return (
    <div className="flex flex-col h-full bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
      {/* Chat header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200 bg-gray-50">
        <div>
          <h2 className="text-sm font-semibold text-gray-800">AI Task Assistant</h2>
          <p className="text-xs text-gray-500">Manage tasks with natural language</p>
        </div>
        {messages.length > 0 && (
          <button
            onClick={clearChat}
            className="text-xs text-gray-500 hover:text-red-500 px-2 py-1 rounded hover:bg-gray-100 transition-colors"
          >
            New Chat
          </button>
        )}
      </div>

      {/* Messages area */}
      <MessageList messages={messages} loading={loading} />

      {/* Error display */}
      {error && (
        <div className="px-4 py-2 bg-red-50 border-t border-red-200">
          <div className="flex items-center gap-2 text-sm text-red-600">
            <AlertCircle className="h-4 w-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        </div>
      )}

      {/* Input area */}
      <div className="border-t border-gray-200 p-3 bg-gray-50">
        <MessageInput onSend={sendMessage} loading={loading} />
      </div>
    </div>
  )
}
