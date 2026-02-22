'use client'

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { X, Brain, Loader2, AlertCircle, CheckCircle, XCircle, Trophy } from 'lucide-react'
import { generateQuiz, submitQuizAnswer, completeQuiz, QuizQuestion, QuizResult } from '@/lib/api'

interface QuizModalProps {
  onClose: () => void
  sessionId?: string
  question?: string
  answer?: string
}

type QuizState = 'input' | 'questions' | 'results'

export default function QuizModal({ onClose, sessionId, question, answer }: QuizModalProps) {
  const [quizState, setQuizState] = useState<QuizState>('input')
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [quizId, setQuizId] = useState<string>('')
  const [questions, setQuestions] = useState<QuizQuestion[]>([])
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null)
  const [answerResult, setAnswerResult] = useState<{ is_correct: boolean; message: string } | null>(null)
  const [userAnswers, setUserAnswers] = useState<Record<number, string>>({})
  const [finalResults, setFinalResults] = useState<QuizResult[]>([])
  const [score, setScore] = useState(0)
  
  const [numQuestions, setNumQuestions] = useState(5)
  const [grade, setGrade] = useState(6)

  const handleGenerateQuiz = async () => {
    if (!question || !answer) {
      setError('Please ask a question first before generating a quiz')
      return
    }
    
    setGenerating(true)
    setError(null)
    
    try {
      const result = await generateQuiz({
        session_id: sessionId,
        question,
        answer,
        grade,
        num_questions: numQuestions
      })
      setQuizId(result.quiz_id)
      setQuestions(result.questions)
      setCurrentQuestion(0)
      setUserAnswers({})
      setQuizState('questions')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate quiz')
    } finally {
      setGenerating(false)
    }
  }

  const handleSubmitAnswer = async () => {
    if (!selectedAnswer) return
    
    try {
      const result = await submitQuizAnswer({
        quiz_id: quizId,
        question_number: currentQuestion + 1,
        selected_option: selectedAnswer
      })
      setAnswerResult({
        is_correct: result.is_correct,
        message: result.message
      })
      setUserAnswers(prev => ({
        ...prev,
        [currentQuestion]: selectedAnswer
      }))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit answer')
    }
  }

  const handleNextQuestion = () => {
    setSelectedAnswer(null)
    setAnswerResult(null)
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(prev => prev + 1)
    }
  }

  const handleFinishQuiz = async () => {
    try {
      const result = await completeQuiz({ quiz_id: quizId })
      setFinalResults(result.results)
      setScore(result.score)
      setQuizState('results')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to complete quiz')
    }
  }

  const handleRetake = () => {
    setQuizState('input')
    setQuestions([])
    setCurrentQuestion(0)
    setUserAnswers({})
    setSelectedAnswer(null)
    setAnswerResult(null)
    setFinalResults([])
    setError(null)
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
      onClick={onClose}
    >
      <motion.div
        initial={{ scale: 0.95, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.95, opacity: 0 }}
        className="bg-white dark:bg-slate-800 rounded-2xl shadow-2xl w-full max-w-lg max-h-[85vh] overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/10 dark:border-white/5">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-purple-400 to-purple-600 rounded-lg">
              <Brain size={20} className="text-white" />
            </div>
            <h2 className="text-lg font-semibold text-navy dark:text-white">
              {quizState === 'input' && 'Generate Quiz'}
              {quizState === 'questions' && `Question ${currentQuestion + 1} of ${questions.length}`}
              {quizState === 'results' && 'Quiz Results'}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1 hover:bg-black/10 dark:hover:bg-white/10 rounded-lg transition-colors"
          >
            <X size={20} className="text-navy dark:text-white" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(85vh-140px)]">
          
          {/* Input State */}
          {quizState === 'input' && (
            <>
              {question && answer ? (
                <>
                  <div className="mb-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                    <p className="text-sm font-medium text-blue-700 dark:text-blue-300 mb-2">
                      Generating quiz from:
                    </p>
                    <p className="text-sm text-navy dark:text-white">Q: {question.slice(0, 100)}...</p>
                  </div>

                  <div className="grid grid-cols-2 gap-4 mb-6">
                    <div>
                      <label className="block text-sm font-medium text-navy dark:text-white mb-1">Grade</label>
                      <select
                        value={grade}
                        onChange={(e) => setGrade(Number(e.target.value))}
                        className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-slate-700 text-navy dark:text-white text-sm"
                      >
                        {[5, 6, 7, 8, 9, 10].map((g) => (
                          <option key={g} value={g}>Grade {g}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-navy dark:text-white mb-1">Questions</label>
                      <select
                        value={numQuestions}
                        onChange={(e) => setNumQuestions(Number(e.target.value))}
                        className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-slate-700 text-navy dark:text-white text-sm"
                      >
                        {[3, 5, 7, 10].map((n) => (
                          <option key={n} value={n}>{n} Questions</option>
                        ))}
                      </select>
                    </div>
                  </div>

                  <button
                    onClick={handleGenerateQuiz}
                    disabled={generating}
                    className="w-full py-3 bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white font-medium rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                  >
                    {generating ? (
                      <>
                        <Loader2 size={18} className="animate-spin" />
                        Generating Quiz...
                      </>
                    ) : (
                      <>
                        <Brain size={18} />
                        Generate Quiz
                      </>
                    )}
                  </button>
                </>
              ) : (
                <div className="text-center py-8">
                  <AlertCircle size={48} className="mx-auto text-gray-400 mb-4" />
                  <p className="text-navy dark:text-white mb-2">No question context available</p>
                  <p className="text-sm text-gray-500">
                    Ask a question in the chat first, then generate a quiz based on it.
                  </p>
                </div>
              )}

              {error && (
                <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-center gap-2 text-red-600 dark:text-red-400 text-sm">
                  <AlertCircle size={16} />
                  {error}
                </div>
              )}
            </>
          )}

          {/* Questions State */}
          {quizState === 'questions' && questions.length > 0 && (
            <>
              {/* Progress Bar */}
              <div className="mb-6">
                <div className="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-purple-500 to-purple-600 transition-all"
                    style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}
                  />
                </div>
              </div>

              {/* Question */}
              <div className="mb-6">
                <h3 className="text-lg font-medium text-navy dark:text-white mb-4">
                  {questions[currentQuestion].question}
                </h3>

                <div className="space-y-3">
                  {Object.entries(questions[currentQuestion].options).map(([key, value]) => (
                    <button
                      key={key}
                      onClick={() => !answerResult && setSelectedAnswer(key)}
                      disabled={!!answerResult}
                      className={`w-full p-4 rounded-xl border-2 text-left transition-all ${
                        selectedAnswer === key
                          ? 'border-purple-500 bg-purple-50 dark:bg-purple-900/20'
                          : answerResult && userAnswers[currentQuestion] === key
                            ? 'border-red-500 bg-red-50 dark:bg-red-900/20'
                            : 'border-gray-200 dark:border-gray-600 hover:border-purple-300 dark:hover:border-purple-500'
                      }`}
                    >
                      <span className="font-medium text-navy dark:text-white">{key})</span>{' '}
                      <span className="text-navy dark:text-white">{value}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Answer Result */}
              {answerResult && (
                <div className={`mb-6 p-4 rounded-xl flex items-center gap-3 ${
                  answerResult.is_correct 
                    ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800' 
                    : 'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800'
                }`}>
                  {answerResult.is_correct ? (
                    <CheckCircle size={24} className="text-green-500" />
                  ) : (
                    <XCircle size={24} className="text-red-500" />
                  )}
                  <span className={answerResult.is_correct ? 'text-green-700 dark:text-green-300' : 'text-red-700 dark:text-red-300'}>
                    {answerResult.message}
                  </span>
                </div>
              )}

              {/* Actions */}
              <div className="flex gap-3">
                {!answerResult ? (
                  <button
                    onClick={handleSubmitAnswer}
                    disabled={!selectedAnswer}
                    className="flex-1 py-3 bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white font-medium rounded-xl transition-all disabled:opacity-50"
                  >
                    Submit Answer
                  </button>
                ) : currentQuestion < questions.length - 1 ? (
                  <button
                    onClick={handleNextQuestion}
                    className="flex-1 py-3 bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white font-medium rounded-xl transition-all"
                  >
                    Next Question
                  </button>
                ) : (
                  <button
                    onClick={handleFinishQuiz}
                    className="flex-1 py-3 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white font-medium rounded-xl transition-all"
                  >
                    See Results
                  </button>
                )}
              </div>
            </>
          )}

          {/* Results State */}
          {quizState === 'results' && (
            <>
              {/* Score */}
              <div className="text-center mb-8">
                <div className="inline-flex items-center justify-center w-24 h-24 rounded-full bg-gradient-to-br from-yellow-400 to-orange-500 mb-4">
                  <Trophy size={40} className="text-white" />
                </div>
                <h3 className="text-3xl font-bold text-navy dark:text-white mb-2">
                  {Math.round(score)}%
                </h3>
                <p className="text-gray-500 dark:text-gray-400">
                  You got {finalResults.filter(r => r.is_correct).length} out of {finalResults.length} correct
                </p>
              </div>

              {/* Results Breakdown */}
              <div className="space-y-3 mb-6">
                {finalResults.map((result, index) => (
                  <div 
                    key={index}
                    className={`p-4 rounded-xl border ${
                      result.is_correct 
                        ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
                        : 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800'
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      {result.is_correct ? (
                        <CheckCircle size={18} className="text-green-500 mt-0.5" />
                      ) : (
                        <XCircle size={18} className="text-red-500 mt-0.5" />
                      )}
                      <div className="flex-1">
                        <p className="text-sm font-medium text-navy dark:text-white mb-1">
                          {result.question}
                        </p>
                        <p className="text-xs text-gray-500">
                          Your answer: {result.user_answer || 'No answer'} • Correct: {result.correct_answer}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Retake Button */}
              <button
                onClick={handleRetake}
                className="w-full py-3 bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white font-medium rounded-xl transition-all"
              >
                Take Another Quiz
              </button>
            </>
          )}
        </div>
      </motion.div>
    </motion.div>
  )
}
