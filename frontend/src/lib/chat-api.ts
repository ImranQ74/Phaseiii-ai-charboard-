/**
 * Chat API client for communicating with the backend chat endpoint.
 */
import api from './api'

export interface ToolCall {
  tool: string
  parameters: Record<string, unknown>
  result?: Record<string, unknown> | null
  error?: string | null
}

export interface ChatMessage {
  id?: string
  role: 'user' | 'assistant'
  content: string
  tool_calls?: ToolCall[]
  timestamp?: string
}

export interface ChatRequest {
  message: string
  conversation_id?: string | null
}

export interface ChatResponse {
  conversation_id: string
  message: string
  tool_calls: ToolCall[]
  request_id: string
  timestamp: string
}

export const chatAPI = {
  /**
   * Send a message to the AI chat assistant.
   */
  async sendMessage(userId: string, data: ChatRequest): Promise<ChatResponse> {
    const response = await api.post(`/api/${userId}/chat`, data)
    return response.data
  },
}
