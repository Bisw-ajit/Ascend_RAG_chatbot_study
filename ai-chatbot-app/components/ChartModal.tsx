'use client'

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { X, BarChart3, FileText, TrendingUp, PieChart, Hexagon } from 'lucide-react'
import PDFViewer from './PDFViewer'

interface ChartModalProps {
  onClose: () => void
  sessionId?: string
  pdfFile?: {
    url: string
    name: string
  }
}

const chartTypes = [
  { id: 'bar', name: 'Bar', icon: BarChart3 },
  { id: 'line', name: 'Line', icon: TrendingUp },
  { id: 'pie', name: 'Pie', icon: PieChart },
  { id: 'radar', name: 'Radar', icon: Hexagon },
]

const sampleData = [
  { name: 'Mon', value: 400 },
  { name: 'Tue', value: 300 },
  { name: 'Wed', value: 200 },
  { name: 'Thu', value: 278 },
  { name: 'Fri', value: 189 },
]

export default function ChartModal({ onClose, pdfFile }: ChartModalProps) {
  const [selectedChart, setSelectedChart] = useState('bar')
  const [viewMode, setViewMode] = useState<'chart' | 'pdf'>(pdfFile ? 'pdf' : 'chart')

  const maxValue = Math.max(...sampleData.map(d => d.value))

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-40 flex items-center justify-center p-6"
      style={{ backgroundColor: 'rgba(0,0,0,0.6)' }}
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.95, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.95, opacity: 0 }}
        className="relative w-full max-w-6xl h-[90vh] rounded-3xl overflow-hidden shadow-2xl bg-white dark:bg-slate-900 border border-gray-200 dark:border-white/10"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-white/10 bg-white dark:bg-slate-900">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gray-100 dark:bg-white/10 rounded-xl">
              <BarChart3 size={20} className="text-gray-600 dark:text-white/70" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Analytics</h2>
              <p className="text-xs text-gray-500 dark:text-white/50">Visualize your data</p>
            </div>
          </div>
          
          {/* View Mode Toggle */}
          {pdfFile && (
            <div className="flex items-center gap-2 bg-gray-100 dark:bg-white/5 rounded-xl p-1">
              <button
                onClick={() => setViewMode('pdf')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  viewMode === 'pdf'
                    ? 'bg-white dark:bg-slate-700 text-gray-900 dark:text-white shadow-sm'
                    : 'text-gray-600 dark:text-white/60 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <FileText size={16} className="inline mr-2" />
                PDF
              </button>
              <button
                onClick={() => setViewMode('chart')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  viewMode === 'chart'
                    ? 'bg-white dark:bg-slate-700 text-gray-900 dark:text-white shadow-sm'
                    : 'text-gray-600 dark:text-white/60 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <BarChart3 size={16} className="inline mr-2" />
                Charts
              </button>
            </div>
          )}
          
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 dark:hover:bg-white/10 rounded-xl transition-colors"
          >
            <X size={20} className="text-gray-500 dark:text-white/60" />
          </button>
        </div>

        {/* Content */}
        <div className="flex h-[calc(90vh-72px)]">
          {viewMode === 'pdf' && pdfFile && (
            <div className="flex-1">
              <PDFViewer 
                fileUrl={pdfFile.url} 
                fileName={pdfFile.name}
              />
            </div>
          )}
          
          {viewMode === 'chart' && (
            <div className="flex-1 flex flex-col">
              {/* Chart Type Tabs - ChatGPT Style */}
              <div className="flex items-center gap-2 px-6 py-3 border-b border-gray-200 dark:border-white/10">
                {chartTypes.map((chart) => {
                  const Icon = chart.icon
                  return (
                    <button
                      key={chart.id}
                      onClick={() => setSelectedChart(chart.id)}
                      className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all ${
                        selectedChart === chart.id
                          ? 'bg-gray-900 dark:bg-white text-white dark:text-gray-900'
                          : 'bg-gray-100 dark:bg-white/5 text-gray-600 dark:text-white/60 hover:bg-gray-200 dark:hover:bg-white/10'
                      }`}
                    >
                      <Icon size={16} />
                      {chart.name}
                    </button>
                  )
                })}
              </div>

              {/* Chart Area */}
              <div className="flex-1 p-6 overflow-auto">
                <div className="h-full flex flex-col">
                  {/* Chart Container - Transparent Background */}
                  <div className="flex-1 min-h-[450px] relative">
                    {selectedChart === 'bar' && (
                      <div className="h-full flex flex-col">
                        {/* Y-Axis Labels */}
                        <div className="flex-1 flex">
                          <div className="w-12 flex flex-col justify-between text-right pr-3 text-xs text-gray-400 dark:text-white/40">
                            <span>{maxValue}</span>
                            <span>{Math.round(maxValue * 0.75)}</span>
                            <span>{Math.round(maxValue * 0.5)}</span>
                            <span>{Math.round(maxValue * 0.25)}</span>
                            <span>0</span>
                          </div>
                          {/* Grid Lines */}
                          <div className="flex-1 relative">
                            {[0, 1, 2, 3, 4].map((i) => (
                              <div
                                key={i}
                                className="absolute w-full border-t border-gray-100 dark:border-white/5"
                                style={{ top: `${i * 25}%` }}
                              />
                            ))}
                            {/* Bars */}
                            <div className="absolute inset-0 flex items-end justify-around gap-8 px-4 pb-8">
                              {sampleData.map((item) => (
                                <div key={item.name} className="flex flex-col items-center gap-3 flex-1">
                                  <div
                                    className="w-full max-w-20 bg-gray-900 dark:bg-white rounded-lg transition-all duration-500 relative group"
                                    style={{ height: `${(item.value / maxValue) * 100}%` }}
                                  >
                                    <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-gray-900 dark:bg-white text-white dark:text-gray-900 text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity">
                                      {item.value}
                                    </div>
                                  </div>
                                  <span className="text-sm text-gray-500 dark:text-white/50">{item.name}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    )}

                    {selectedChart === 'line' && (
                      <svg viewBox="0 0 500 250" className="w-full h-full">
                        <defs>
                          <linearGradient id="lineGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="currentColor" stopOpacity="0.15"/>
                            <stop offset="100%" stopColor="currentColor" stopOpacity="0"/>
                          </linearGradient>
                        </defs>
                        {/* Grid Lines */}
                        {[0, 1, 2, 3, 4].map((i) => (
                          <line
                            key={i}
                            x1="60"
                            y1={20 + i * 50}
                            x2="480"
                            y2={20 + i * 50}
                            stroke="currentColor"
                            strokeOpacity="0.1"
                            className="text-gray-300 dark:text-white/10"
                          />
                        ))}
                        {/* Y-Axis Labels */}
                        {[0, 1, 2, 3, 4].map((i) => (
                          <text
                            key={i}
                            x="50"
                            y={25 + i * 50}
                            textAnchor="end"
                            fill="currentColor"
                            fontSize="12"
                            className="text-gray-400 dark:text-white/40"
                          >
                            {Math.round(maxValue - (maxValue * i) / 4)}
                          </text>
                        ))}
                        {/* Area Fill */}
                        <path
                          d={`M 80 ${200 - (sampleData[0].value / maxValue) * 150} ${sampleData.map((item, i) => `L ${80 + i * 90} ${200 - (item.value / maxValue) * 150}`).join(' ')} L ${80 + (sampleData.length - 1) * 90} 200 L 80 200 Z`}
                          fill="url(#lineGradient)"
                          className="text-gray-900 dark:text-white"
                        />
                        {/* Line */}
                        <path
                          d={`M 80 ${200 - (sampleData[0].value / maxValue) * 150} ${sampleData.map((item, i) => `L ${80 + i * 90} ${200 - (item.value / maxValue) * 150}`).join(' ')}`}
                          fill="none"
                          stroke="currentColor"
                          strokeWidth="3"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          className="text-gray-900 dark:text-white"
                        />
                        {/* Points */}
                        {sampleData.map((item, i) => (
                          <g key={item.name}>
                            <circle
                              cx={80 + i * 90}
                              cy={200 - (item.value / maxValue) * 150}
                              r="6"
                              fill="currentColor"
                              className="text-gray-900 dark:text-white"
                            />
                            <circle
                              cx={80 + i * 90}
                              cy={200 - (item.value / maxValue) * 150}
                              r="3"
                              fill="currentColor"
                              className="text-white dark:text-gray-900"
                            />
                            <text
                              x={80 + i * 90}
                              y={225}
                              textAnchor="middle"
                              fill="currentColor"
                              fontSize="12"
                              className="text-gray-500 dark:text-white/50"
                            >
                              {item.name}
                            </text>
                          </g>
                        ))}
                      </svg>
                    )}

                    {selectedChart === 'pie' && (
                      <div className="h-full flex items-center justify-center">
                        <svg viewBox="0 0 300 300" className="w-full h-full max-w-lg">
                          {sampleData.reduce((acc, item, i) => {
                            const startAngle = acc.angle
                            const angle = (item.value / sampleData.reduce((s, d) => s + d.value, 0)) * 360
                            const x1 = 150 + 100 * Math.cos((startAngle * Math.PI) / 180)
                            const y1 = 150 + 100 * Math.sin((startAngle * Math.PI) / 180)
                            const x2 = 150 + 100 * Math.cos(((startAngle + angle) * Math.PI) / 180)
                            const y2 = 150 + 100 * Math.sin(((startAngle + angle) * Math.PI) / 180)
                            const largeArc = angle > 180 ? 1 : 0
                            const colors = ['#171717', '#404040', '#525252', '#737373', '#a3a3a3']
                            const darkColors = ['#ffffff', '#e5e5e5', '#d4d4d4', '#a3a3a3', '#737373']
                            acc.paths.push(
                              <path
                                key={item.name}
                                d={`M 150 150 L ${x1} ${y1} A 100 100 0 ${largeArc} 1 ${x2} ${y2} Z`}
                                fill={colors[i]}
                                className="dark:fill-[var(--pie-color)]"
                                style={{ '--pie-color': darkColors[i] } as React.CSSProperties}
                              />
                            )
                            acc.angle += angle
                            return acc
                          }, { paths: [] as React.ReactNode[], angle: -90 }).paths}
                          {/* Center hole for donut effect */}
                          <circle cx="150" cy="150" r="50" fill="currentColor" className="text-white dark:text-slate-900" />
                          <text x="150" y="145" textAnchor="middle" fill="currentColor" fontSize="14" fontWeight="600" className="text-gray-900 dark:text-white">
                            Total
                          </text>
                          <text x="150" y="165" textAnchor="middle" fill="currentColor" fontSize="20" fontWeight="700" className="text-gray-900 dark:text-white">
                            {sampleData.reduce((s, d) => s + d.value, 0)}
                          </text>
                        </svg>
                      </div>
                    )}

                    {selectedChart === 'radar' && (
                      <div className="h-full flex items-center justify-center">
                        <svg viewBox="0 0 300 300" className="w-full h-full max-w-lg">
                          {/* Background rings */}
                          {[0.2, 0.4, 0.6, 0.8, 1].map((scale, i) => (
                            <polygon
                              key={i}
                              points={Array.from({ length: 5 }, (_, j) => {
                                const angle = (j * 72 - 90) * Math.PI / 180
                                const x = 150 + 100 * scale * Math.cos(angle)
                                const y = 150 + 100 * scale * Math.sin(angle)
                                return `${x},${y}`
                              }).join(' ')}
                              fill="none"
                              stroke="currentColor"
                              strokeWidth="1"
                              className="text-gray-200 dark:text-white/10"
                            />
                          ))}
                          {/* Axis lines */}
                          {Array.from({ length: 5 }, (_, i) => {
                            const angle = (i * 72 - 90) * Math.PI / 180
                            return (
                              <line
                                key={i}
                                x1="150"
                                y1="150"
                                x2={150 + 100 * Math.cos(angle)}
                                y2={150 + 100 * Math.sin(angle)}
                                stroke="currentColor"
                                strokeWidth="1"
                                className="text-gray-200 dark:text-white/10"
                              />
                            )
                          })}
                          {/* Data polygon */}
                          <polygon
                            points={sampleData.map((item, i) => {
                              const angle = (i * 72 - 90) * Math.PI / 180
                              const scale = item.value / maxValue
                              return `${150 + 100 * scale * Math.cos(angle)},${150 + 100 * scale * Math.sin(angle)}`
                            }).join(' ')}
                            fill="currentColor"
                            fillOpacity="0.2"
                            stroke="currentColor"
                            strokeWidth="2"
                            className="text-gray-900 dark:text-white"
                          />
                          {/* Data points */}
                          {sampleData.map((item, i) => {
                            const angle = (i * 72 - 90) * Math.PI / 180
                            const scale = item.value / maxValue
                            return (
                              <circle
                                key={item.name}
                                cx={150 + 100 * scale * Math.cos(angle)}
                                cy={150 + 100 * scale * Math.sin(angle)}
                                r="5"
                                fill="currentColor"
                                className="text-gray-900 dark:text-white"
                              />
                            )
                          })}
                          {/* Labels */}
                          {sampleData.map((item, i) => {
                            const angle = (i * 72 - 90) * Math.PI / 180
                            const x = 150 + 120 * Math.cos(angle)
                            const y = 150 + 120 * Math.sin(angle)
                            return (
                              <text
                                key={item.name}
                                x={x}
                                y={y}
                                textAnchor="middle"
                                dominantBaseline="middle"
                                fill="currentColor"
                                fontSize="12"
                                className="text-gray-500 dark:text-white/50"
                              >
                                {item.name}
                              </text>
                            )
                          })}
                        </svg>
                      </div>
                    )}
                  </div>

                  {/* Legend */}
                  <div className="flex flex-wrap gap-6 justify-center pt-4 border-t border-gray-100 dark:border-white/5 mt-4">
                    {sampleData.map((item) => (
                      <div key={item.name} className="flex items-center gap-2">
                        <div className="w-3 h-3 rounded-full bg-gray-900 dark:bg-white" />
                        <span className="text-sm text-gray-600 dark:text-white/50">{item.name}</span>
                        <span className="text-sm font-medium text-gray-900 dark:text-white">{item.value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </motion.div>
    </motion.div>
  )
}
