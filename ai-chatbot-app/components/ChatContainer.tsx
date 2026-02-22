'use client'

import ChatArea from './ChatArea'

export default function ChatContainer() {
  return (
    <div className="relative w-full h-full">
      <div className="absolute inset-0 glass-effect glass-shadow overflow-hidden flex">
        <div className="flex-1 flex flex-col min-w-[300px]">
          <ChatArea />
        </div>
      </div>
    </div>
  )
}
