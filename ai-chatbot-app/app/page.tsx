'use client'

import ChatContainer from '@/components/ChatContainer'
import LiquidBackground from '@/components/LiquidBackground'

export default function Home() {
  return (
    <main className="flex items-center justify-center h-screen w-screen overflow-hidden">
      <LiquidBackground />
      <div className="w-full h-full">
        <ChatContainer />
      </div>
    </main>
  )
}
