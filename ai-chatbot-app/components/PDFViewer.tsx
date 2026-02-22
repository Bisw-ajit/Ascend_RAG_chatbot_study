'use client'

import React, { useState, useRef } from 'react'
import { ChevronLeft, ChevronRight, ZoomIn, ZoomOut, Download, X } from 'lucide-react'

interface PDFViewerProps {
  fileUrl?: string
  fileName?: string
  onClose?: () => void
}

export default function PDFViewer({ fileUrl, fileName, onClose }: PDFViewerProps) {
  const [currentPage, setCurrentPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [scale, setScale] = useState(1)
  const [loading, setLoading] = useState(false)
  const iframeRef = useRef<HTMLIFrameElement>(null)

  const handleZoomIn = () => {
    setScale(prev => Math.min(prev + 0.25, 3))
  }

  const handleZoomOut = () => {
    setScale(prev => Math.max(prev - 0.25, 0.5))
  }

  const handlePrevPage = () => {
    setCurrentPage(prev => Math.max(prev - 1, 1))
  }

  const handleNextPage = () => {
    setCurrentPage(prev => Math.min(prev + 1, totalPages))
  }

  const handleDownload = () => {
    if (fileUrl) {
      const link = document.createElement('a')
      link.href = fileUrl
      link.download = fileName || 'document.pdf'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
    }
  }

  // If no file URL, show placeholder
  if (!fileUrl) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-50 dark:bg-white/5 rounded-xl">
        <div className="text-center">
          <div className="w-16 h-16 bg-gray-200 dark:bg-gray-700 rounded-lg mx-auto mb-4 flex items-center justify-center">
            <span className="text-2xl text-gray-400">📄</span>
          </div>
          <p className="text-gray-500 dark:text-white/60">No PDF uploaded</p>
          <p className="text-sm text-gray-400 dark:text-white/40 mt-1">
            Upload a PDF file to view it here
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col bg-gray-50 dark:bg-white/5 rounded-xl overflow-hidden">
      {/* PDF Controls */}
      <div className="flex items-center justify-between px-4 py-2 bg-white dark:bg-slate-800 border-b border-gray-200 dark:border-white/10">
        <div className="flex items-center gap-2">
          <button
            onClick={handlePrevPage}
            disabled={currentPage <= 1}
            className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <ChevronLeft size={16} className="text-gray-600 dark:text-white/60" />
          </button>
          <span className="text-sm text-gray-600 dark:text-white/60 min-w-[60px] text-center">
            {currentPage} / {totalPages}
          </span>
          <button
            onClick={handleNextPage}
            disabled={currentPage >= totalPages}
            className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <ChevronRight size={16} className="text-gray-600 dark:text-white/60" />
          </button>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleZoomOut}
            disabled={scale <= 0.5}
            className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <ZoomOut size={16} className="text-gray-600 dark:text-white/60" />
          </button>
          <span className="text-sm text-gray-600 dark:text-white/60 min-w-[50px] text-center">
            {Math.round(scale * 100)}%
          </span>
          <button
            onClick={handleZoomIn}
            disabled={scale >= 3}
            className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <ZoomIn size={16} className="text-gray-600 dark:text-white/60" />
          </button>
          <div className="w-px h-4 bg-gray-300 dark:bg-white/20 mx-2" />
          <button
            onClick={handleDownload}
            className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg"
          >
            <Download size={16} className="text-gray-600 dark:text-white/60" />
          </button>
          {onClose && (
            <>
              <div className="w-px h-4 bg-gray-300 dark:bg-white/20 mx-2" />
              <button
                onClick={onClose}
                className="p-1.5 hover:bg-gray-100 dark:hover:bg-white/10 rounded-lg"
              >
                <X size={16} className="text-gray-600 dark:text-white/60" />
              </button>
            </>
          )}
        </div>
      </div>

      {/* PDF Display */}
      <div className="flex-1 overflow-auto p-4">
        {loading && (
          <div className="flex items-center justify-center h-full">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-500"></div>
          </div>
        )}
        
        <div className="flex justify-center">
          <iframe
            ref={iframeRef}
            src={`${fileUrl}#page=${currentPage}&zoom=${Math.round(scale * 100)}`}
            className="border border-gray-300 dark:border-gray-600 rounded-lg shadow-lg"
            style={{
              width: `${Math.min(800 * scale, 1000)}px`,
              height: `${Math.min(1000 * scale, 1200)}px`,
            }}
            onLoad={() => {
              setLoading(false)
              // Try to get total pages (this is approximate since iframe doesn't expose page count)
              setTotalPages(10) // Default estimate
            }}
            onError={() => {
              setLoading(false)
              setTotalPages(1)
            }}
          />
        </div>
      </div>

      {/* File Info */}
      {fileName && (
        <div className="px-4 py-2 bg-white dark:bg-slate-800 border-t border-gray-200 dark:border-white/10">
          <p className="text-sm text-gray-600 dark:text-white/60 truncate">
            📄 {fileName}
          </p>
        </div>
      )}
    </div>
  )
}
