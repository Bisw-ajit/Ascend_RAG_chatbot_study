'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X, Upload, FileText, CheckCircle, AlertCircle, Loader2, BarChart3, ChevronDown } from 'lucide-react'
import { uploadMaterial, listMaterials, Material } from '@/lib/api'

interface MediaUploadModalProps {
  onClose: () => void
  sessionId?: string
  onUploadComplete?: (data: UploadResult) => void
  onFileUploaded?: (fileInfo: { url: string; name: string }) => void
}

interface UploadResult {
  filename: string
  chunksCreated: number
  grade: string
  subject: string
}

const gradeOptions = [
  { value: '', label: 'Auto-detect (Optional)' },
  { value: '5', label: 'Grade 5' },
  { value: '6', label: 'Grade 6' },
  { value: '7', label: 'Grade 7' },
  { value: '8', label: 'Grade 8' },
  { value: '9', label: 'Grade 9' },
  { value: '10', label: 'Grade 10' },
  { value: '11', label: 'Grade 11' },
  { value: '12', label: 'Grade 12' },
  { value: 'college', label: 'College Student' },
  { value: 'researcher', label: 'Researcher Level' },
]

const subjectOptions = [
  { value: '', label: 'Auto-detect (Optional)' },
  { value: 'science', label: 'Science' },
  { value: 'mathematics', label: 'Mathematics' },
  { value: 'physics', label: 'Physics' },
  { value: 'chemistry', label: 'Chemistry' },
  { value: 'biology', label: 'Biology' },
  { value: 'english', label: 'English' },
  { value: 'hindi', label: 'Hindi' },
  { value: 'social_science', label: 'Social Science' },
  { value: 'history', label: 'History' },
  { value: 'geography', label: 'Geography' },
  { value: 'computer_science', label: 'Computer Science' },
  { value: 'general', label: 'General' },
]

const languageOptions = [
  { value: '', label: 'Auto-detect (Optional)' },
  { value: 'english', label: 'English' },
  { value: 'hindi', label: 'Hindi' },
]

const materialTypeOptions = [
  { value: '', label: 'Auto-detect (Optional)' },
  { value: 'class_notes', label: 'Class Notes' },
  { value: 'textbook', label: 'Textbook' },
  { value: 'syllabus', label: 'Syllabus' },
  { value: 'research_paper', label: 'Research Paper' },
  { value: 'reference_material', label: 'Reference Material' },
]

export default function MediaUploadModal({ onClose, sessionId, onFileUploaded }: MediaUploadModalProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)
  const [materials, setMaterials] = useState<Material[]>([])
  const [uploadResult, setUploadResult] = useState<UploadResult | null>(null)
  const [showChart, setShowChart] = useState(false)
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [uploadStatus, setUploadStatus] = useState<'uploading' | 'embedding' | 'chunking' | 'vectoring' | 'completed'>('uploading')
  
  const [grade, setGrade] = useState('')
  const [subject, setSubject] = useState('')
  const [language, setLanguage] = useState('')
  const [materialType, setMaterialType] = useState('')

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      const validTypes = ['application/pdf', 'text/plain']
      const fileName = file.name.toLowerCase()
      if (!validTypes.includes(file.type) && !fileName.endsWith('.pdf') && !fileName.endsWith('.txt')) {
        setError('Only PDF and TXT files are supported')
        return
      }
      if (file.size > 50 * 1024 * 1024) {
        setError('File size must be less than 50MB')
        return
      }
      setSelectedFile(file)
      setError(null)
      setSuccess(null)
      setUploadResult(null)
    }
  }

  const handleUpload = async () => {
    if (!selectedFile) return
    
    setUploading(true)
    setError(null)
    setSuccess(null)
    setUploadProgress(0)
    setUploadStatus('uploading')
    
    try {
      const options: Record<string, string | number | undefined> = {}
      if (grade) options.grade = grade
      if (subject) options.subject = subject
      if (language) options.language = language
      if (materialType) options.material_type = materialType
      if (sessionId) options.session_id = sessionId
      
      // Simulate upload progress
      const uploadInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 30) {
            clearInterval(uploadInterval)
            return 30
          }
          return prev + 5
        })
      }, 100)
      
      const result = await uploadMaterial(selectedFile, options)
      
      clearInterval(uploadInterval)
      setUploadProgress(30)
      setUploadStatus('embedding')
      
      // Simulate embedding process
      const embeddingInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 60) {
            clearInterval(embeddingInterval)
            return 60
          }
          return prev + 5
        })
      }, 200)
      
      await new Promise(resolve => setTimeout(resolve, 2000))
      clearInterval(embeddingInterval)
      setUploadProgress(60)
      setUploadStatus('chunking')
      
      // Simulate chunking process
      const chunkingInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 85) {
            clearInterval(chunkingInterval)
            return 85
          }
          return prev + 5
        })
      }, 150)
      
      await new Promise(resolve => setTimeout(resolve, 1500))
      clearInterval(chunkingInterval)
      setUploadProgress(85)
      setUploadStatus('vectoring')
      
      // Simulate vectoring process
      await new Promise(resolve => setTimeout(resolve, 1000))
      setUploadProgress(100)
      setUploadStatus('completed')
      
      setSuccess(`Successfully uploaded! Created ${result.chunks_created} chunks.`)
      setUploadResult({
        filename: result.filename,
        chunksCreated: result.chunks_created,
        grade: grade || 'auto',
        subject: subject || 'auto'
      })
      
      // If it's a PDF file, create a blob URL and notify parent
      if (selectedFile.type === 'application/pdf' || selectedFile.name.toLowerCase().endsWith('.pdf')) {
        const blobUrl = URL.createObjectURL(selectedFile)
        onFileUploaded?.({
          url: blobUrl,
          name: selectedFile.name
        })
      }
      
      setSelectedFile(null)
      loadMaterials()
      
      // Reset progress after showing completion
      setTimeout(() => {
        setUploadProgress(0)
        setUploadStatus('uploading')
      }, 2000)
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed')
      setUploadProgress(0)
      setUploadStatus('uploading')
    } finally {
      setUploading(false)
    }
  }

  const loadMaterials = async () => {
    try {
      const result = await listMaterials(sessionId)
      setMaterials(result.materials)
    } catch (err) {
      console.error('Failed to load materials:', err)
    }
  }

  React.useEffect(() => {
    loadMaterials()
  }, [sessionId])

  const totalChunks = materials.reduce((sum, m) => sum + m.chunks_created, 0)

  return (
    <div 
      className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.95, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.95, opacity: 0 }}
        className="bg-white dark:bg-slate-800 rounded-2xl shadow-2xl w-full max-w-lg max-h-[90vh] overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200 dark:border-white/10 bg-gradient-to-r from-indigo-500 to-indigo-600">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-white/20 rounded-xl">
              <Upload size={20} className="text-white" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-white">Upload Material</h2>
              <p className="text-xs text-white/80">All fields are optional</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 hover:bg-white/20 rounded-lg transition-colors"
          >
            <X size={20} className="text-white" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-140px)]">
          
          {!showChart ? (
            <>
              {/* Upload Area */}
              <div className="mb-4">
                <div className="border-2 border-dashed border-gray-300 dark:border-gray-600 rounded-xl p-6 text-center hover:border-indigo-400 transition-colors cursor-pointer">
                  <input
                    type="file"
                    accept=".pdf,.txt"
                    onChange={handleFileSelect}
                    className="hidden"
                    id="file-upload"
                  />
                  <label htmlFor="file-upload" className="cursor-pointer">
                    {selectedFile ? (
                      <div className="flex items-center justify-center gap-2">
                        <FileText size={24} className="text-indigo-500" />
                        <span className="text-gray-700 dark:text-white font-medium">{selectedFile.name}</span>
                      </div>
                    ) : (
                      <>
                        <Upload size={32} className="mx-auto text-gray-400 mb-2" />
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                          Click to upload PDF or TXT
                        </p>
                        <p className="text-xs text-gray-400 mt-1">Max 50MB • All fields optional</p>
                      </>
                    )}
                  </label>
                </div>
              </div>

              {/* Advanced Options Toggle */}
              <button
                onClick={() => setShowAdvanced(!showAdvanced)}
                className="flex items-center gap-2 text-sm text-gray-500 dark:text-gray-400 mb-4 hover:text-gray-700 dark:hover:text-gray-200"
              >
                <ChevronDown size={16} className={`transition-transform ${showAdvanced ? 'rotate-180' : ''}`} />
                Advanced Options (Optional)
              </button>

              {/* Form Fields */}
              <AnimatePresence>
                {showAdvanced && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="grid grid-cols-2 gap-3 mb-4">
                      <div>
                        <label className="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Grade Level</label>
                        <select
                          value={grade}
                          onChange={(e) => setGrade(e.target.value)}
                          className="w-full px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-slate-700 text-gray-700 dark:text-white text-sm"
                        >
                          {gradeOptions.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Subject</label>
                        <select
                          value={subject}
                          onChange={(e) => setSubject(e.target.value)}
                          className="w-full px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-slate-700 text-gray-700 dark:text-white text-sm"
                        >
                          {subjectOptions.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Language</label>
                        <select
                          value={language}
                          onChange={(e) => setLanguage(e.target.value)}
                          className="w-full px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-slate-700 text-gray-700 dark:text-white text-sm"
                        >
                          {languageOptions.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-gray-500 dark:text-gray-400 mb-1">Type</label>
                        <select
                          value={materialType}
                          onChange={(e) => setMaterialType(e.target.value)}
                          className="w-full px-3 py-2 rounded-lg border border-gray-200 dark:border-gray-600 bg-white dark:bg-slate-700 text-gray-700 dark:text-white text-sm"
                        >
                          {materialTypeOptions.map((opt) => (
                            <option key={opt.value} value={opt.value}>{opt.label}</option>
                          ))}
                        </select>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Upload Button */}
              <button
                onClick={handleUpload}
                disabled={!selectedFile || uploading}
                className="w-full py-3 bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-600 hover:to-indigo-700 text-white font-medium rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {uploading ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <Upload size={18} />
                    Upload
                  </>
                )}
              </button>

              {/* Progress Bar */}
              {uploading && (
                <div className="mt-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700 dark:text-white">
                      {uploadStatus === 'uploading' && 'Uploading file...'}
                      {uploadStatus === 'embedding' && 'Creating embeddings...'}
                      {uploadStatus === 'chunking' && 'Chunking document...'}
                      {uploadStatus === 'vectoring' && 'Storing in vector database...'}
                      {uploadStatus === 'completed' && 'Processing complete!'}
                    </span>
                    <span className="text-sm text-gray-500">{uploadProgress}%</span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                    <motion.div
                      className="bg-gradient-to-r from-indigo-500 to-indigo-600 h-2 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${uploadProgress}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                  <div className="mt-2 text-xs text-gray-500">
                    {uploadStatus === 'uploading' && 'Uploading your file to the server...'}
                    {uploadStatus === 'embedding' && 'Converting text to vector embeddings for semantic search...'}
                    {uploadStatus === 'chunking' && 'Breaking document into manageable chunks...'}
                    {uploadStatus === 'vectoring' && 'Storing chunks in ChromaDB for fast retrieval...'}
                    {uploadStatus === 'completed' && 'Document is ready for AI assistance!'}
                  </div>
                </div>
              )}

              {/* Messages */}
              {error && (
                <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-center gap-2 text-red-600 dark:text-red-400 text-sm">
                  <AlertCircle size={16} />
                  {error}
                </div>
              )}
              {success && (
                <div className="mt-4 p-3 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg flex items-center gap-2 text-green-600 dark:text-green-400 text-sm">
                  <CheckCircle size={16} />
                  {success}
                </div>
              )}

              {/* View Chart Button */}
              {uploadResult && (
                <button
                  onClick={() => setShowChart(true)}
                  className="mt-4 w-full py-3 bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white font-medium rounded-xl transition-all flex items-center justify-center gap-2"
                >
                  <BarChart3 size={18} />
                  View Statistics
                </button>
              )}

              {/* Materials List */}
              {materials.length > 0 && (
                <div className="mt-6">
                  <h3 className="text-sm font-medium text-gray-700 dark:text-white mb-3">
                    Uploaded Files ({materials.length})
                  </h3>
                  <div className="space-y-2 max-h-32 overflow-y-auto">
                    {materials.slice(-5).reverse().map((material, index) => (
                      <div
                        key={index}
                        className="p-2 bg-gray-50 dark:bg-slate-700/50 rounded-lg flex items-center gap-3"
                      >
                        <FileText size={14} className="text-gray-400" />
                        <div className="flex-1 min-w-0">
                          <p className="text-xs font-medium text-gray-700 dark:text-white truncate">
                            {material.filename}
                          </p>
                          <p className="text-xs text-gray-400">
                            {material.chunks_created} chunks
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            /* Chart View */
            <div>
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-gray-700 dark:text-white">Upload Statistics</h3>
                <button
                  onClick={() => setShowChart(false)}
                  className="text-sm text-indigo-500 hover:text-indigo-600"
                >
                  ← Back
                </button>
              </div>

              <div className="bg-gray-50 dark:bg-slate-700/30 rounded-xl p-4">
                <div className="flex items-end justify-around gap-4 h-40">
                  <div className="flex flex-col items-center gap-2">
                    <div
                      className="w-12 bg-gradient-to-t from-indigo-500 to-indigo-400 rounded-t-lg"
                      style={{ height: `${Math.min(materials.length * 40, 140)}px` }}
                    />
                    <span className="text-xs text-gray-500">Files</span>
                    <span className="text-lg font-bold text-indigo-500">{materials.length}</span>
                  </div>
                  <div className="flex flex-col items-center gap-2">
                    <div
                      className="w-12 bg-gradient-to-t from-green-500 to-green-400 rounded-t-lg"
                      style={{ height: `${Math.min(totalChunks * 1.5, 140)}px` }}
                    />
                    <span className="text-xs text-gray-500">Chunks</span>
                    <span className="text-lg font-bold text-green-500">{totalChunks}</span>
                  </div>
                  <div className="flex flex-col items-center gap-2">
                    <div
                      className="w-12 bg-gradient-to-t from-purple-500 to-purple-400 rounded-t-lg"
                      style={{ height: `${uploadResult ? 80 : 20}px` }}
                    />
                    <span className="text-xs text-gray-500">Latest</span>
                    <span className="text-lg font-bold text-purple-500">{uploadResult?.chunksCreated || 0}</span>
                  </div>
                </div>
              </div>

              {uploadResult && (
                <div className="mt-4 p-3 bg-green-50 dark:bg-green-900/20 rounded-lg">
                  <p className="text-sm text-green-700 dark:text-green-400">
                    <strong>{uploadResult.filename}</strong>
                  </p>
                  <p className="text-xs text-green-500 mt-1">
                    {uploadResult.chunksCreated} chunks indexed
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </motion.div>
    </div>
  )
}
