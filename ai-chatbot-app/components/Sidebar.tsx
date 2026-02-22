'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, X, MessageSquare, BarChart3 } from 'lucide-react'
import MediaUploadModal from './MediaUploadModal'
import MindmapModal from './MindmapModal'
import QuizModal from './QuizModal'
import { useChatHistory } from '@/contexts/ChatHistoryContext'

interface HistoryItem {
  id: string
  title: string
  timestamp: string
}

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
  sessionId?: string
  lastQuestion?: string
  lastAnswer?: string
  onNewChat?: () => void
  onSelectChat?: (chatId: string) => void
  onOpenChart?: () => void
  onFileUploaded?: (fileInfo: { url: string; name: string }) => void
}

type ModalType = 'mindmap' | 'quiz' | 'media' | null

export default function Sidebar({ 
  isOpen, 
  onClose, 
  sessionId, 
  lastQuestion, 
  lastAnswer, 
  onNewChat,
  onSelectChat,
  onOpenChart,
  onFileUploaded
}: SidebarProps) {
  const [activeModal, setActiveModal] = useState<ModalType>(null)
  const { sessions, currentSessionId } = useChatHistory()

  const closeModal = () => setActiveModal(null)

  const handleChatClick = (chatId: string) => {
    if (onSelectChat) {
      onSelectChat(chatId)
    }
    onClose()
  }

  const groupedHistory = sessions.reduce((acc: Record<string, HistoryItem[]>, item) => {
    if (!acc[item.timestamp]) {
      acc[item.timestamp] = []
    }
    acc[item.timestamp].push({
      id: item.id,
      title: item.title,
      timestamp: item.timestamp
    })
    return acc
  }, {} as Record<string, HistoryItem[]>)

  return (
    <>
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/30 z-40 md:hidden"
              onClick={onClose}
            />

            {/* Sidebar */}
            <motion.div
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="fixed left-0 top-0 h-full w-72 bg-white dark:bg-slate-900 z-50 flex flex-col shadow-xl"
            >
              {/* Header */}
              <div className="flex items-center justify-between p-3 border-b border-gray-200 dark:border-white/10">
                <h2 className="font-semibold text-gray-800 dark:text-white text-sm">Ascend AI</h2>
                <button
                  onClick={onClose}
                  className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg"
                >
                  <X size={16} className="text-gray-500 dark:text-white/60" />
                </button>
              </div>

              {/* New Chat Button */}
              <div className="p-3">
                <button
                  onClick={onNewChat}
                  className="w-full flex items-center gap-2 px-3 py-2.5 bg-blue-500 hover:bg-blue-600 text-white rounded-lg font-medium text-sm transition-colors"
                >
                  <Plus size={16} />
                  New Chat
                </button>
              </div>

              {/* History */}
              <div className="flex-1 overflow-y-auto px-3">
                {Object.entries(groupedHistory).map(([timestamp, items]) => (
                  <div key={timestamp} className="mb-4">
                    <p className="text-xs font-medium text-gray-400 dark:text-white/40 uppercase px-2 mb-2">
                      {timestamp}
                    </p>
                    <div className="space-y-1">
                      {items.map((item: HistoryItem) => (
                        <button
                          key={item.id}
                          onClick={() => handleChatClick(item.id)}
                          className={`w-full flex items-center gap-2 px-3 py-2.5 rounded-lg text-left transition-colors ${
                            currentSessionId === item.id
                              ? 'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'
                              : 'hover:bg-gray-100 dark:hover:bg-white/5 text-gray-700 dark:text-white/70'
                          }`}
                        >
                          <MessageSquare size={14} className="flex-shrink-0" />
                          <span className="text-sm truncate">{item.title}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Footer */}
              <div className="p-3 border-t border-gray-200 dark:border-white/10">
                <p className="text-xs text-gray-400 dark:text-white/40 text-center">Grade 6-10 • NCERT</p>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* Modals */}
      {activeModal === 'media' && (
        <MediaUploadModal 
          onClose={closeModal} 
          sessionId={sessionId} 
          onFileUploaded={onFileUploaded}
        />
      )}
      {activeModal === 'mindmap' && (
        <MindmapModal onClose={closeModal} sessionId={sessionId} question={lastQuestion} answer={lastAnswer} />
      )}
      {activeModal === 'quiz' && (
        <QuizModal onClose={closeModal} sessionId={sessionId} question={lastQuestion} answer={lastAnswer} />
      )}
    </>
  )
}
