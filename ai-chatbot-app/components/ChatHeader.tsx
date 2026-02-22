'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useTheme } from 'next-themes'
import { Share2, Sun, Moon } from 'lucide-react'

export default function ChatHeader() {
  const { theme, setTheme } = useTheme()
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  return (
    <div className="flex items-center justify-end px-8 py-5 border-b border-white/10 dark:border-white/5">
      <div className="flex items-center gap-3 w-auto justify-end">
        {/* Share Button */}
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          className="flex items-center justify-center gap-2 px-4 py-2 rounded-full bg-navy dark:bg-blue-600 text-white font-500 shadow-md hover:bg-light-navy dark:hover:bg-blue-700 transition-colors text-sm"
        >
          <Share2 size={16} />
          <span className="hidden sm:inline">Share</span>
        </motion.button>

        {/* Theme Toggle */}
        {mounted && (
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="p-2 bg-white/40 dark:bg-black/40 hover:bg-white/60 dark:hover:bg-black/60 rounded-full transition-colors shadow-sm"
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
