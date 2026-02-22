'use client'

import React, { useState, useRef, useEffect } from 'react'
import { Plus, Send } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import MediaUploadModal from './MediaUploadModal'
import MindmapModal from './MindmapModal'
import QuizModal from './QuizModal'

interface InputBarProps {
  onSendMessage: (message: string) => void
  sessionId?: string
  lastQuestion?: string
  lastAnswer?: string
  onOpenChart?: () => void
  onFileUploaded?: (fileInfo: { url: string; name: string }) => void
}

type ModalType = 'mindmap' | 'quiz' | 'media' | null

const tools = [
  { id: 'mindmap', icon: '🗺️', label: 'Mind Map' },
  { id: 'quiz', icon: '🧠', label: 'Take Test' },
  { id: 'chart', icon: '📊', label: 'Charts' },
  { id: 'media', icon: '📄', label: 'Upload' },
]

export default function InputBar({ onSendMessage, sessionId, lastQuestion, lastAnswer, onOpenChart, onFileUploaded }: InputBarProps) {
  const [input, setInput] = useState('')
  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const [activeModal, setActiveModal] = useState<ModalType>(null)
  const menuRef = useRef<HTMLDivElement>(null)

  const handleSend = () => {
    if (input.trim()) {
      onSendMessage(input)
      setInput('')
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleToolClick = (toolId: string) => {
    setIsMenuOpen(false)
    if (toolId === 'chart' && onOpenChart) {
      onOpenChart()
    } else {
      setActiveModal(toolId as ModalType)
    }
  }

  const closeModal = () => setActiveModal(null)

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsMenuOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <div className="px-4 py-4 border-t border-white/10 dark:border-white/5 relative">
      {/* Modals */}
      {activeModal === 'media' && <MediaUploadModal onClose={closeModal} sessionId={sessionId} onFileUploaded={onFileUploaded} />}
      {activeModal === 'mindmap' && <MindmapModal onClose={closeModal} sessionId={sessionId} question={lastQuestion} answer={lastAnswer} />}
      {activeModal === 'quiz' && <QuizModal onClose={closeModal} sessionId={sessionId} question={lastQuestion} answer={lastAnswer} />}

      {/* Tools Menu */}
      <AnimatePresence>
        {isMenuOpen && (
          <motion.div
            ref={menuRef}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 10 }}
            className="absolute bottom-full left-4 mb-2 p-2 bg-white dark:bg-slate-800 rounded-xl shadow-lg border border-gray-200 dark:border-gray-700 flex gap-1 z-50"
          >
            {tools.map((tool) => (
              <button
                key={tool.id}
                onClick={() => handleToolClick(tool.id)}
                className="flex flex-col items-center gap-1 px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-slate-700 transition-colors"
              >
                <span className="text-lg">{tool.icon}</span>
                <span className="text-xs text-gray-600 dark:text-gray-300">{tool.label}</span>
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Input Bar */}
      <div className="flex items-center gap-2 bg-white/50 dark:bg-black/30 rounded-full pl-3 pr-2 py-2">
        {/* Plus Button */}
        <motion.button
          onClick={() => setIsMenuOpen(!isMenuOpen)}
          animate={{ rotate: isMenuOpen ? 45 : 0 }}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          className={`p-2 rounded-full transition-colors ${isMenuOpen
            ? 'bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-white'
            : 'hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-500 dark:text-gray-400'
            }`}
        >
          <Plus size={18} />
        </motion.button>

        {/* Input */}
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Message..."
          className="flex-1 bg-transparent outline-none text-navy dark:text-white placeholder-gray-400 text-sm"
        />

        {/* Send Button */}
        <motion.button
          onClick={handleSend}
          disabled={!input.trim()}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="p-2 rounded-full bg-navy dark:bg-blue-600 text-white disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <Send size={18} />
        </motion.button>
      </div>
    </div>
  )
}
