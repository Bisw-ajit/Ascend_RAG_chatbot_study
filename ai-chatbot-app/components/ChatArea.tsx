'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import ChatHeader from './ChatHeader'
import MessageBubble from './MessageBubble'
import InputBar from './InputBar'
import Sidebar from './Sidebar'
import ChartModal from './ChartModal'
import { sendQuery, type QueryResponse } from '@/lib/api'
import { useChatHistory } from '@/contexts/ChatHistoryContext'

interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: string
  hasAudio?: boolean
  hasImage?: boolean
  citations?: { chapter: string; page: number }[]
  confidence?: number
}

export default function ChatArea() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [chartModalOpen, setChartModalOpen] = useState(false)
  const [lastQuestion, setLastQuestion] = useState<string>('')
  const [lastAnswer, setLastAnswer] = useState<string>('')
  const [uploadedPdf, setUploadedPdf] = useState<{ url: string; name: string } | null>(null)

  const {
    currentSessionId,
    currentMessages,
    createNewSession,
    addMessage,
    loadSession
  } = useChatHistory()

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await fetch('http://localhost:8000/health')
        if (response.ok) {
          console.log('Backend is ready')
        }
      } catch (error) {
        console.log('Backend not available')
      }
    }
    checkBackend()
  }, [])

  const handleSendMessage = async (text: string) => {
    if (!text.trim()) return

    // Create a new session if none exists
    let sessionId = currentSessionId
    if (!sessionId) {
      sessionId = createNewSession()
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: text,
      timestamp: new Date().toLocaleTimeString('en-US', {
        hour: 'numeric',
        minute: '2-digit',
        hour12: true,
      }),
    }

    addMessage(sessionId, userMessage)
    setLastQuestion(text)

    try {
      const response: QueryResponse = await sendQuery({
        query: text,
        grade: 6,
        subject: 'science',
        language: 'english',
        session_id: sessionId,
        explanation_mode: 'quick',
        difficulty_level: 'intermediate',
      })

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: response.answer,
        timestamp: new Date().toLocaleTimeString('en-US', {
          hour: 'numeric',
          minute: '2-digit',
          hour12: true,
        }),
        citations: response.citations,
        confidence: response.confidence,
      }
      setLastAnswer(response.answer)
      addMessage(sessionId, assistantMessage)
    } catch (error) {
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: `Sorry, I couldn't process your request. ${error instanceof Error ? error.message : 'Please try again.'}`,
        timestamp: new Date().toLocaleTimeString('en-US', {
          hour: 'numeric',
          minute: '2-digit',
          hour12: true,
        }),
      }
      addMessage(sessionId, errorMessage)
    }
  }

  const handleFileUploaded = (fileInfo: { url: string; name: string }) => {
    setUploadedPdf(fileInfo)
  }

  const handleNewChat = () => {
    createNewSession()
    setLastQuestion('')
    setLastAnswer('')
    setSidebarOpen(false)
  }

  return (
    <div className="relative flex h-full w-full">
      {/* Sidebar */}
      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        sessionId={currentSessionId || ''}
        lastQuestion={lastQuestion}
        lastAnswer={lastAnswer}
        onNewChat={handleNewChat}
        onSelectChat={loadSession}
        onOpenChart={() => setChartModalOpen(true)}
        onFileUploaded={handleFileUploaded}
      />

      {/* Main Chat Area */}
      <div className={`flex-1 flex flex-col h-screen overflow-hidden bg-gradient-to-br from-white/40 to-white/20 transition-all duration-300 ${sidebarOpen ? 'md:pl-72' : 'pl-0'}`}>
        {/* Header */}
        <ChatHeader onToggleSidebar={() => setSidebarOpen(!sidebarOpen)} />

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
          {currentMessages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <h2 className="text-3xl font-semibold text-navy dark:text-white mb-4">
                How can I help you today?
              </h2>
              <p className="text-lg text-gray-500 dark:text-white/60">
                Ask me anything
              </p>
            </div>
          )}
          <AnimatePresence mode="wait">
            {currentMessages.map((message: Message, index: number) => (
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
        <InputBar
          onSendMessage={handleSendMessage}
          sessionId={currentSessionId || ''}
          lastQuestion={lastQuestion}
          lastAnswer={lastAnswer}
          onOpenChart={() => setChartModalOpen(true)}
          onFileUploaded={handleFileUploaded}
        />
      </div>

      {/* Chart Modal */}
      {chartModalOpen && (
        <ChartModal
          onClose={() => setChartModalOpen(false)}
          sessionId={currentSessionId || ''}
          pdfFile={uploadedPdf || undefined}
        />
      )}
    </div>
  )
}
