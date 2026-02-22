'use client'

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'

interface ChatMessage {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: string
  hasAudio?: boolean
  hasImage?: boolean
  citations?: { chapter: string; page: number }[]
  confidence?: number
}

interface ChatSession {
  id: string
  title: string
  messages: ChatMessage[]
  timestamp: string
  createdAt: string
}

interface ChatHistoryContextType {
  sessions: ChatSession[]
  currentSessionId: string | null
  currentMessages: ChatMessage[]
  createNewSession: () => string
  addMessage: (sessionId: string, message: ChatMessage) => void
  loadSession: (sessionId: string) => void
  deleteSession: (sessionId: string) => void
  updateSessionTitle: (sessionId: string, title: string) => void
}

const ChatHistoryContext = createContext<ChatHistoryContextType | undefined>(undefined)

export function ChatHistoryProvider({ children }: { children: ReactNode }) {
  const [sessions, setSessions] = useState<ChatSession[]>([])
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(null)

  // Load sessions from localStorage on mount
  useEffect(() => {
    const savedSessions = localStorage.getItem('chat-sessions')
    if (savedSessions) {
      try {
        const parsedSessions = JSON.parse(savedSessions)
        setSessions(parsedSessions)
      } catch (error) {
        console.error('Error loading sessions:', error)
      }
    }
  }, [])

  // Save sessions to localStorage whenever they change
  useEffect(() => {
    if (sessions.length > 0) {
      localStorage.setItem('chat-sessions', JSON.stringify(sessions))
    }
  }, [sessions])

  const createNewSession = (): string => {
    const newSessionId = `session-${Date.now()}`
    const newSession: ChatSession = {
      id: newSessionId,
      title: 'New Chat',
      messages: [],
      timestamp: 'Today',
      createdAt: new Date().toISOString(),
    }
    setSessions(prev => [newSession, ...prev])
    setCurrentSessionId(newSessionId)
    return newSessionId
  }

  const addMessage = (sessionId: string, message: ChatMessage) => {
    setSessions(prev => prev.map(session => {
      if (session.id === sessionId) {
        const updatedMessages = [...session.messages, message]
        // Update title based on first user message if title is still "New Chat"
        let updatedTitle = session.title
        if (session.title === 'New Chat' && message.type === 'user') {
          updatedTitle = message.content.length > 50 
            ? message.content.substring(0, 50) + '...' 
            : message.content
        }
        return {
          ...session,
          messages: updatedMessages,
          title: updatedTitle,
          timestamp: 'Today'
        }
      }
      return session
    }))
  }

  const loadSession = (sessionId: string) => {
    setCurrentSessionId(sessionId)
  }

  const deleteSession = (sessionId: string) => {
    setSessions(prev => prev.filter(session => session.id !== sessionId))
    if (currentSessionId === sessionId) {
      setCurrentSessionId(null)
    }
  }

  const updateSessionTitle = (sessionId: string, title: string) => {
    setSessions(prev => prev.map(session => 
      session.id === sessionId ? { ...session, title } : session
    ))
  }

  const currentMessages = sessions.find(s => s.id === currentSessionId)?.messages || []

  return (
    <ChatHistoryContext.Provider value={{
      sessions,
      currentSessionId,
      currentMessages,
      createNewSession,
      addMessage,
      loadSession,
      deleteSession,
      updateSessionTitle
    }}>
      {children}
    </ChatHistoryContext.Provider>
  )
}

export function useChatHistory() {
  const context = useContext(ChatHistoryContext)
  if (context === undefined) {
    throw new Error('useChatHistory must be used within a ChatHistoryProvider')
  }
  return context
}
