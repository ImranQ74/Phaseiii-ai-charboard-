"use client"

import { useRef, useEffect } from 'react'
import { ChatMessage } from '@/lib/chat-api'
import { ToolCallDisplay } from './ToolCallDisplay'
import { Bot, User } from 'lucide-react'

interface MessageListProps {
  messages: ChatMessage[]
  loading: boolean
}

export function MessageList({ messages, loading }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  if (messages.length === 0 && !loading) {
    return (
      <div className="flex-1 flex items-center justify-center text-center px-4">
        <div>
          <Bot className="h-16 w-16 mx-auto text-blue-300 mb-4" />
          <h3 className="text-lg font-medium text-gray-700 mb-2">
            AI Task Assistant
          </h3>
          <p className="text-sm text-gray-500 max-w-sm">
            I can help you manage your tasks. Try saying:
          </p>
          <div className="mt-3 space-y-1.5">
            {[
              '"Add buy groceries to my tasks"',
              '"Show me my incomplete tasks"',
              '"Mark the groceries task as done"',
              '"What tasks do I have?"',
            ].map((example, i) => (
              <p key={i} className="text-xs text-blue-500 bg-blue-50 rounded-full px-3 py-1 inline-block mx-1">
                {example}
              </p>
            ))}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
      {messages.map((msg, index) => (
        <div
          key={index}
          className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
        >
          {msg.role === 'assistant' && (
            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center">
              <Bot className="h-4 w-4 text-blue-600" />
            </div>
          )}
          <div
            className={`max-w-[80%] rounded-2xl px-4 py-2.5 ${
              msg.role === 'user'
                ? 'bg-blue-600 text-white rounded-br-md'
                : 'bg-gray-100 text-gray-800 rounded-bl-md'
            }`}
          >
            <p className="text-sm whitespace-pre-wrap break-words">{msg.content}</p>
            {msg.role === 'assistant' && msg.tool_calls && (
              <ToolCallDisplay toolCalls={msg.tool_calls} />
            )}
          </div>
          {msg.role === 'user' && (
            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center">
              <User className="h-4 w-4 text-white" />
            </div>
          )}
        </div>
      ))}

      {loading && (
        <div className="flex gap-3 justify-start">
          <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center">
            <Bot className="h-4 w-4 text-blue-600" />
          </div>
          <div className="bg-gray-100 rounded-2xl rounded-bl-md px-4 py-3">
            <div className="flex space-x-1.5">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
