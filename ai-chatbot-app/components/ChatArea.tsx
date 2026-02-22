'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import ChatHeader from './ChatHeader'
import MessageBubble from './MessageBubble'

import InputBar from './InputBar'

interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: string
  hasAudio?: boolean
  hasImage?: boolean
}

export default function ChatArea() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'user',
      content: 'Can you help me visualize a 3D scene?',
      timestamp: '7:54 PM',
    },
    {
      id: '2',
      type: 'assistant',
      content: 'Sure! 😊 Please provide more details about your request, and I\'d be happy to assist!',
      timestamp: '7:55 PM',
    },
    {
      id: '3',
      type: 'assistant',
      content: 'Here\'s what I created:',
      timestamp: '7:59 PM',
      hasImage: true,
    },
  ])

  const handleSendMessage = (text: string) => {
    if (!text.trim()) return

    const newMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: text,
      timestamp: new Date().toLocaleTimeString('en-US', {
        hour: 'numeric',
        minute: '2-digit',
        hour12: true,
      }),
    }

    setMessages([...messages, newMessage])

    // Simulate assistant response
    setTimeout(() => {
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: 'That\'s a great request! I\'ve processed your input.',
        timestamp: new Date().toLocaleTimeString('en-US', {
          hour: 'numeric',
          minute: '2-digit',
          hour12: true,
        }),
      }
      setMessages((prev) => [...prev, assistantMessage])
    }, 500)
  }

  return (
    <div className="flex flex-col h-full w-full bg-gradient-to-br from-white/40 to-white/20">
      {/* Header */}
      <ChatHeader />

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-8 py-6 space-y-6">
        <AnimatePresence mode="wait">
          {messages.map((message, index) => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.3, delay: index * 0.05 }}
            >
              <MessageBubble message={message} />

            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Input Area */}
      <InputBar onSendMessage={handleSendMessage} />
    </div>
  )
}
