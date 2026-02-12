"use client"

import { ToolCall } from '@/lib/chat-api'
import { Wrench, CheckCircle, XCircle } from 'lucide-react'

interface ToolCallDisplayProps {
  toolCalls: ToolCall[]
}

export function ToolCallDisplay({ toolCalls }: ToolCallDisplayProps) {
  if (!toolCalls || toolCalls.length === 0) return null

  return (
    <div className="mt-2 space-y-1">
      {toolCalls.map((tc, index) => (
        <div
          key={index}
          className="flex items-start gap-2 text-xs bg-gray-50 rounded px-2 py-1.5 border border-gray-200"
        >
          <Wrench className="h-3 w-3 mt-0.5 text-gray-500 flex-shrink-0" />
          <div className="flex-1 min-w-0">
            <span className="font-medium text-gray-700">{tc.tool}</span>
            {tc.result && !tc.error && (
              <CheckCircle className="inline h-3 w-3 ml-1 text-green-500" />
            )}
            {tc.error && (
              <XCircle className="inline h-3 w-3 ml-1 text-red-500" />
            )}
            {tc.parameters && Object.keys(tc.parameters).length > 0 && (
              <span className="text-gray-500 ml-1">
                ({Object.entries(tc.parameters)
                  .filter(([key]) => key !== 'user_id')
                  .map(([key, val]) => `${key}: ${String(val)}`)
                  .join(', ')})
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
