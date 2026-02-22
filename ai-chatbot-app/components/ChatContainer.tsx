'use client'

import React, { useState, useEffect, useCallback, useRef } from 'react'
import ChatArea from './ChatArea'
import Sidebar from './Sidebar'

export default function ChatContainer() {
  const [sidebarWidth, setSidebarWidth] = useState(320)
  const [isDragging, setIsDragging] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleMouseUp = useCallback(() => {
    setIsDragging(false)
  }, [])

  const handleMouseMove = useCallback(
    (e: MouseEvent) => {
      if (!isDragging || !containerRef.current) return

      const containerRect = containerRef.current.getBoundingClientRect()
      // Calculate left sidebar width by tracking cursor distance from left edge
      const newWidth = e.clientX - containerRect.left

      // Prevent sidebar from being too small or too large
      if (newWidth > 200 && newWidth < 600) {
        setSidebarWidth(newWidth)
      }
    },
    [isDragging]
  )

  useEffect(() => {
    if (isDragging) {
      window.addEventListener('mousemove', handleMouseMove)
      window.addEventListener('mouseup', handleMouseUp)
    } else {
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('mouseup', handleMouseUp)
    }

    return () => {
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('mouseup', handleMouseUp)
    }
  }, [isDragging, handleMouseMove, handleMouseUp])

  return (
    <div ref={containerRef} className="relative w-full h-full">
      {/* Main glass container */}
      <div className="absolute inset-0 glass-effect glass-shadow overflow-hidden flex">

        {/* Left Sidebar (fixed width state) */}
        <div
          className="border-r border-white/20 dark:border-white/10 flex-shrink-0 bg-gradient-to-br from-white/20 to-white/10 dark:from-black/20 dark:to-black/10 transition-colors"
          style={{ width: `${sidebarWidth}px` }}
        >
          <div className="h-full w-full overflow-hidden">
            <Sidebar />
          </div>
        </div>

        {/* Drag Handle */}
        <div
          onMouseDown={handleMouseDown}
          className="w-1 cursor-col-resize hover:bg-blue-400 dark:hover:bg-blue-500/50 active:bg-blue-500 z-10 transition-colors flex-shrink-0"
        />

        {/* Right Chat Area (flex-grow) */}
        <div className="flex-1 flex flex-col min-w-[300px]">
          <ChatArea />
        </div>

      </div>
    </div>
  )
}
