'use client'

import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'

interface HistoryItem {
  id: string
  label: string
  active?: boolean
}

interface HistoryGroup {
  title: string
  items: HistoryItem[]
}

const historyGroups: HistoryGroup[] = [
  {
    title: 'Today',
    items: [
      {
        id: '1',
        label: "What's the best way to creat...",
        active: true,
      },
      {
        id: '2',
        label: 'What if we discovered that t...',
      },
    ],
  },
  {
    title: 'Yesterday',
    items: [
      {
        id: '3',
        label: 'Generate a 3D scene of r...',
      },
      {
        id: '4',
        label: 'Help me write a professional...',
      },
    ],
  },
  {
    title: 'Previous 7 Days',
    items: [
      {
        id: '5',
        label: 'What would a job interview...',
      },
    ],
  },
]

export default function ChatHistory() {
  return (
    <div className="flex-1 overflow-y-auto px-4 py-4 space-y-6">
      <AnimatePresence>
        {historyGroups.map((group, groupIndex) => (
          <motion.div
            key={group.title}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: groupIndex * 0.1 }}
          >
            <h3 className="text-xs font-600 text-navy/60 dark:text-white/60 uppercase tracking-wider mb-3 px-2">
              {group.title}
            </h3>
            <div className="space-y-2">
              {group.items.map((item, itemIndex) => (
                <motion.button
                  key={item.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: (groupIndex * 0.1) + (itemIndex * 0.05) }}
                  whileHover={{ x: 4 }}
                  className={`w-full text-left px-4 py-2 rounded-lg transition-all ${item.active
                    ? 'bg-white/40 dark:bg-black/40 text-navy dark:text-white font-500'
                    : 'text-navy dark:text-white/70 hover:bg-white/40 dark:hover:bg-black/20'
                    }`}
                >
                  <p className="text-sm truncate">{item.label}</p>
                </motion.button>
              ))}
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}
