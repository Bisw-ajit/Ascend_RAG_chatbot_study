'use client'

import React from 'react'
import { Share2 } from 'lucide-react'
import { motion } from 'framer-motion'

export default function ShareButton() {
  return (
    <div className="px-6 py-4">
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        className="w-full flex items-center justify-center gap-2 px-6 py-3 rounded-full bg-navy dark:bg-blue-600 text-white font-500 shadow-md hover:bg-light-navy dark:hover:bg-blue-700 transition-colors"
      >
        <Share2 size={18} />
        <span>Share</span>
      </motion.button>
    </div>
  )
}
