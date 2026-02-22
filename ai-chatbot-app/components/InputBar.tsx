'use client'

import React, { useState, useRef, useEffect } from 'react'
import { Plus, Send, Calendar, FileText, Image as ImageIcon } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'

interface InputBarProps {
  onSendMessage: (message: string) => void
}

const popoverTools = [
  { id: 1, icon: <Calendar size={18} />, label: 'Calendar & Planning', color: 'from-blue-400 to-blue-600' },
  { id: 2, icon: <FileText size={18} />, label: 'File Reader', color: 'from-green-400 to-green-600' },
  { id: 3, icon: <ImageIcon size={18} />, label: 'Media Files', color: 'from-purple-400 to-purple-600', badge: '31' },
]

export default function InputBar({ onSendMessage }: InputBarProps) {
  const [input, setInput] = useState('')
  const [isMenuOpen, setIsMenuOpen] = useState(false)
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

  // Close menu when clicking outside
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
    <div className="px-8 py-6 border-t border-white/10 dark:border-white/5 relative">

      {/* Popover Tools Menu */}
      <AnimatePresence>
        {isMenuOpen && (
          <motion.div
            ref={menuRef}
            initial={{ opacity: 0, y: 10, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.95 }}
            transition={{ duration: 0.15 }}
            className="absolute bottom-[calc(100%-1rem)] left-8 p-2 w-64 bg-white/90 dark:bg-slate-800/90 backdrop-blur-md rounded-xl shadow-glass border border-white/20 dark:border-white/10 flex flex-col gap-1 z-50"
          >
            {popoverTools.map((tool) => (
              <button
                key={tool.id}
                onClick={() => setIsMenuOpen(false)}
                className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-black/5 dark:hover:bg-white/10 transition-colors text-left"
              >
                <div className={`p-1.5 rounded-md bg-gradient-to-br ${tool.color} text-white`}>
                  {tool.icon}
                </div>
                <span className="flex-1 text-sm font-500 text-navy dark:text-white">
                  {tool.label}
                </span>
                {tool.badge && (
                  <span className="text-[10px] font-600 bg-black/10 dark:bg-white/20 text-navy dark:text-white px-1.5 py-0.5 rounded-full">
                    {tool.badge}
                  </span>
                )}
              </button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      <div className="flex items-center gap-3 bg-white/40 dark:bg-black/40 rounded-full pl-5 pr-2 py-3 shadow-card dark:shadow-none glass-effect transition-smooth hover:bg-white/50 focus-within:bg-white/60 dark:hover:bg-black/50 dark:focus-within:bg-black/60 relative">
        {/* Plus Icon mapped to open/close menu */}
        <motion.button
          onClick={() => setIsMenuOpen(!isMenuOpen)}
          animate={{ rotate: isMenuOpen ? 45 : 0 }}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          className={`transition-colors ${isMenuOpen ? 'text-blue-500' : 'text-navy/60 dark:text-white/60 hover:text-navy dark:hover:text-white'}`}
        >
          <Plus size={20} />
        </motion.button>

        {/* Input */}
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your message..."
          className="flex-1 bg-transparent outline-none text-navy dark:text-white placeholder-navy/40 dark:placeholder-white/40 font-400 text-sm"
        />

        {/* Send Button */}
        <motion.button
          onClick={handleSend}
          disabled={!input.trim()}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="flex items-center justify-center w-10 h-10 rounded-full bg-navy dark:bg-blue-600 text-white transition-all hover:bg-light-navy disabled:opacity-50 disabled:cursor-not-allowed shadow-md"
        >
          <Send size={18} />
        </motion.button>
      </div>
    </div>
  )
}
