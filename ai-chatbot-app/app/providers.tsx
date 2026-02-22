'use client'

import { ThemeProvider } from 'next-themes'
import { ChatHistoryProvider } from '@/contexts/ChatHistoryContext'

export function Providers({ children }: { children: React.ReactNode }) {
    return (
        <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
            <ChatHistoryProvider>
                {children}
            </ChatHistoryProvider>
        </ThemeProvider>
    )
}
