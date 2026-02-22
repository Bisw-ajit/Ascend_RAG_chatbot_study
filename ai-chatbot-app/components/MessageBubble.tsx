'use client'

import React from 'react'
import { Play } from 'lucide-react'

interface MessageBubbleProps {
  message: {
    type: 'user' | 'assistant'
    content: string
    timestamp: string
    hasAudio?: boolean
  }
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.type === 'user'

  if (message.hasAudio) {
    return (
      <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
        <div className="flex flex-col">
          {/* Audio Bubble */}
          <div
            className={`flex items-center gap-3 px-5 py-3 rounded-full transition-smooth ${isUser
                ? 'bg-navy dark:bg-blue-600'
                : 'bg-white dark:bg-slate-800 shadow-card dark:shadow-none'
              }`}
          >
            <Play
              size={16}
              className={`${isUser ? 'text-white' : 'text-navy dark:text-white'} fill-current`}
            />
            <div className="flex items-center gap-1">
              {[...Array(12)].map((_, i) => (
                <div
                  key={i}
                  className={`w-1 rounded-full transition-all ${isUser ? 'bg-white/60' : 'bg-navy/60 dark:bg-white/60'
                    }`}
                  style={{
                    height: `${4 + Math.random() * 8}px`,
                    animation: `waveform 0.6s ease-in-out infinite`,
                    animationDelay: `${i * 0.05}s`,
                  }}
                />
              ))}
            </div>
            <span
              className={`text-sm font-500 ml-2 ${isUser ? 'text-white' : 'text-navy dark:text-white'
                }`}
            >
              2:19
            </span>
          </div>
          {/* Timestamp */}
          <span className="text-xs text-gray-400 dark:text-gray-500 mt-2 px-2">
            {message.timestamp}
          </span>
        </div>
      </div>
    )
  }

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className="flex flex-col max-w-xs">
        {/* Message Bubble */}
        <div
          className={`px-5 py-3 rounded-[20px] transition-smooth ${isUser
              ? 'bg-navy dark:bg-blue-600 text-white rounded-br-md'
              : 'bg-white dark:bg-slate-800 text-navy dark:text-white shadow-card dark:shadow-none rounded-bl-md'
            }`}
        >
          <p className="text-sm leading-relaxed font-400">
            {message.content}
          </p>
        </div>
        {/* Timestamp */}
        <span className="text-xs text-gray-400 dark:text-gray-500 mt-2 px-2">
          {message.timestamp}
        </span>
      </div>
    </div>
  )
}
