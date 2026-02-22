'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useTheme } from 'next-themes'
import { Sun, Moon, Menu } from 'lucide-react'

interface ChatHeaderProps {
  onToggleSidebar?: () => void
}

export default function ChatHeader({ onToggleSidebar }: ChatHeaderProps) {
  const { theme, setTheme } = useTheme()
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  return (
    <div className="flex items-center justify-between px-4 py-3 border-b border-white/10 dark:border-white/5">
      {/* Left - Menu Toggle */}
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={onToggleSidebar}
        className="p-2 hover:bg-white/20 dark:hover:bg-black/20 rounded-lg transition-colors"
        title="Toggle Sidebar"
      >
        <Menu size={20} className="text-navy dark:text-white" />
      </motion.button>

      {/* Center - Title */}
      <h1 className="text-lg font-semibold text-navy dark:text-white">
        Ascend AI
      </h1>

      {/* Right - Theme Toggle */}
      <div className="flex items-center gap-2">
        {mounted && (
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="p-2 bg-white/40 dark:bg-black/40 hover:bg-white/60 dark:hover:bg-black/60 rounded-full transition-colors"
            title="Toggle Theme"
          >
            {theme === 'dark' ? (
              <Sun size={18} className="text-white/80" />
            ) : (
              <Moon size={18} className="text-navy/80" />
            )}
          </motion.button>
        )}
      </div>
    </div>
  )
}
