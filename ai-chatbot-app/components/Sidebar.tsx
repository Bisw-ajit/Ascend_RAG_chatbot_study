'use client'

import React from 'react'
import SidebarHeader from './SidebarHeader'
import ChatHistory from './ChatHistory'

export default function Sidebar() {
  return (
    <div className="flex flex-col h-full bg-gradient-to-br from-white/20 to-white/10 dark:from-black/20 dark:to-black/10 transition-colors">
      {/* Header with Version Selector */}
      <SidebarHeader />

      {/* Chat History takes full remaining space */}
      <ChatHistory />
    </div>
  )
}
