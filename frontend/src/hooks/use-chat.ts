/**
 * React hook for managing chat state and interactions.
 */
import { useState, useCallback } from 'react'
import { chatAPI, ChatMessage, ChatResponse, ToolCall } from '@/lib/chat-api'

interface UseChatOptions {
  userId: string
}

interface UseChatReturn {
  messages: ChatMessage[]
  conversationId: string | null
  loading: boolean
  error: string | null
  sendMessage: (content: string) => Promise<void>
  clearChat: () => void
}

export function useChat({ userId }: UseChatOptions): UseChatReturn {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const sendMessage = useCallback(async (content: string) => {
    if (!content.trim() || loading) return

    setError(null)

    // Add user message immediately for optimistic UI
    const userMessage: ChatMessage = {
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    }
    setMessages(prev => [...prev, userMessage])
    setLoading(true)

    try {
      const response: ChatResponse = await chatAPI.sendMessage(userId, {
        message: content,
        conversation_id: conversationId,
      })

      // Update conversation ID (important for first message)
      setConversationId(response.conversation_id)

      // Add assistant message
      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: response.message,
        tool_calls: response.tool_calls,
        timestamp: response.timestamp,
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Failed to send message. Please try again.'
      setError(errorMsg)
      // Remove the optimistic user message on failure
      setMessages(prev => prev.slice(0, -1))
    } finally {
      setLoading(false)
    }
  }, [userId, conversationId, loading])

  const clearChat = useCallback(() => {
    setMessages([])
    setConversationId(null)
    setError(null)
  }, [])

  return {
    messages,
    conversationId,
    loading,
    error,
    sendMessage,
    clearChat,
  }
}
