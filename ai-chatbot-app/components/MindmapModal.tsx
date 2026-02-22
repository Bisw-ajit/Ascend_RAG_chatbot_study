'use client'

import React, { useState, useMemo } from 'react'
import { motion } from 'framer-motion'
import { X, Map, Loader2 } from 'lucide-react'
import { generateMindmap, MindmapResponse, MindmapBranch } from '@/lib/api'

interface MindmapModalProps {
  onClose: () => void
  sessionId?: string
  question?: string
  answer?: string
}

const BRANCH_COLORS = [
  '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', 
  '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F'
]

export default function MindmapModal({ onClose, sessionId, question, answer }: MindmapModalProps) {
  const [topic, setTopic] = useState(question || '')
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [mindmap, setMindmap] = useState<MindmapResponse | null>(null)

  const handleGenerate = async () => {
    if (!topic.trim()) return
    setGenerating(true)
    setError(null)
    try {
      const result = await generateMindmap({
        topic,
        session_id: sessionId,
        question,
        answer,
        grade: 6,
        language: 'english',
        max_branches: 6,
        max_subbranches: 4
      })
      setMindmap(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate mindmap')
    } finally {
      setGenerating(false)
    }
  }

  const centerX = 300
  const centerY = 220
  const radius = 140

  const branchPositions = useMemo(() => {
    if (!mindmap?.mindmap.branches) return []
    const branches = mindmap.mindmap.branches
    return branches.map((branch, index) => {
      const angle = (index / branches.length) * 2 * Math.PI - Math.PI / 2
      return {
        ...branch,
        x: centerX + radius * Math.cos(angle),
        y: centerY + radius * Math.sin(angle),
        color: branch.color || BRANCH_COLORS[index % BRANCH_COLORS.length]
      } as typeof branch & { x: number; y: number }
    })
  }, [mindmap])

  return (
    <div 
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        className="bg-white rounded-2xl shadow-2xl w-full max-w-lg overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200 bg-gradient-to-r from-orange-500 to-red-500">
          <div className="flex items-center gap-2">
            <Map size={18} className="text-white" />
            <h3 className="font-semibold text-white text-sm">Mind Map</h3>
          </div>
          <button onClick={onClose} className="p-1 hover:bg-white/20 rounded">
            <X size={16} className="text-white" />
          </button>
        </div>

        {/* Input */}
        <div className="p-4 border-b border-gray-100 flex gap-2">
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Enter topic..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm"
            onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
          />
          <button
            onClick={handleGenerate}
            disabled={!topic.trim() || generating}
            className="px-4 py-2 bg-orange-500 text-white rounded-lg text-sm disabled:opacity-50 flex items-center gap-2"
          >
            {generating ? <Loader2 size={14} className="animate-spin" /> : 'Generate'}
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="px-4 py-2 bg-red-50 text-red-600 text-sm">
            {error}
          </div>
        )}

        {/* Mindmap Display */}
        {mindmap?.mindmap && (
          <div className="p-4 flex justify-center overflow-auto">
            <svg
              viewBox="0 0 600 440"
              className="w-full"
              style={{ maxWidth: 500 }}
            >
              {/* Central Node */}
              <circle
                cx={centerX}
                cy={centerY}
                r="40"
                fill="#6366F1"
                stroke="#4F46E5"
                strokeWidth="3"
              />
              <text
                x={centerX}
                y={centerY}
                textAnchor="middle"
                dominantBaseline="middle"
                fill="white"
                fontSize="11"
                fontWeight="bold"
              >
                {mindmap.mindmap.central_node.label.slice(0, 12)}
              </text>

              {/* Branches */}
              {branchPositions.map((branch: MindmapBranch) => (
                <g key={branch.id}>
                  {/* Connection Line */}
                  <path
                    d={`M ${centerX} ${centerY} Q ${(centerX + (branch.x || 0)) / 2} ${centerY - 20} ${branch.x || 0} ${branch.y || 0}`}
                    fill="none"
                    stroke={branch.color}
                    strokeWidth="2"
                  />
                  {/* Branch Circle */}
                  <circle
                    cx={branch.x}
                    cy={branch.y}
                    r="28"
                    fill="white"
                    stroke={branch.color}
                    strokeWidth="2"
                  />
                  <text
                    x={branch.x}
                    y={branch.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill={branch.color}
                    fontSize="9"
                    fontWeight="600"
                  >
                    {branch.label.slice(0, 10)}
                  </text>

                  {/* Sub-branches */}
                  {branch.sub_branches.slice(0, 2).map((sub, i) => {
                    const offsetY = i === 0 ? -18 : 18
                    const bx = branch.x || 0
                    const by = branch.y || 0
                    return (
                      <g key={sub.id}>
                        <line
                          x1={bx}
                          y1={by}
                          x2={bx + offsetY}
                          y2={by + 35}
                          stroke={branch.color}
                          strokeWidth="1"
                          opacity="0.5"
                        />
                        <circle
                          cx={bx + offsetY}
                          cy={by + 35}
                          r="12"
                          fill="white"
                          stroke={branch.color}
                          strokeWidth="1"
                        />
                        <text
                          x={bx + offsetY}
                          y={by + 35}
                          textAnchor="middle"
                          dominantBaseline="middle"
                          fill="#666"
                          fontSize="7"
                        >
                          {sub.label.slice(0, 8)}
                        </text>
                      </g>
                    )
                  })}
                </g>
              ))}
            </svg>
          </div>
        )}
      </motion.div>
    </div>
  )
}
