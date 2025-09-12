import React, { useState } from 'react'
import { 
  History, 
  Search, 
  Filter, 
  Download, 
  Eye, 
  Trash2, 
  Calendar,
  FileText,
  CheckCircle,
  XCircle,
  Clock,
  Languages,
  BookOpen
} from 'lucide-react'
import { motion } from 'framer-motion'
import { useTranslationHistory } from '../contexts/TranslationContext'

const HistoryPage: React.FC = () => {
  const { translations, removeTranslation, clearHistory } = useTranslationHistory()
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<'all' | 'completed' | 'failed' | 'processing'>('all')
  const [languageFilter, setLanguageFilter] = useState('all')
  const [sortBy, setSortBy] = useState<'date' | 'quality' | 'filename'>('date')

  // Mock data if no translations exist
  const mockTranslations = translations.length === 0 ? [
    {
      id: 'mock1',
      filename: 'math_equations_chapter1.svg',
      sourceLanguage: 'en',
      targetLanguage: 'hi',
      subject: 'math',
      qualityScore: 0.98,
      timestamp: '2024-01-15T10:30:00Z',
      status: 'completed' as const
    },
    {
      id: 'mock2', 
      filename: 'physics_diagrams_forces.png',
      sourceLanguage: 'en',
      targetLanguage: 'ta',
      subject: 'physics',
      qualityScore: 0.95,
      timestamp: '2024-01-14T14:20:00Z',
      status: 'completed' as const
    },
    {
      id: 'mock3',
      filename: 'chemistry_periodic_table.svg',
      sourceLanguage: 'en',
      targetLanguage: 'te',
      subject: 'chemistry',
      qualityScore: 0.92,
      timestamp: '2024-01-13T09:15:00Z',
      status: 'failed' as const
    }
  ] : translations

  // Filter and sort translations
  const filteredTranslations = mockTranslations
    .filter(t => {
      const matchesSearch = t.filename.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           t.subject.toLowerCase().includes(searchTerm.toLowerCase())
      const matchesStatus = statusFilter === 'all' || t.status === statusFilter
      const matchesLanguage = languageFilter === 'all' || 
                             t.targetLanguage === languageFilter ||
                             `${t.sourceLanguage}-${t.targetLanguage}` === languageFilter
      
      return matchesSearch && matchesStatus && matchesLanguage
    })
    .sort((a, b) => {
      switch (sortBy) {
        case 'date':
          return new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
        case 'quality':
          return b.qualityScore - a.qualityScore
        case 'filename':
          return a.filename.localeCompare(b.filename)
        default:
          return 0
      }
    })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-600" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-600" />
      case 'processing':
        return <Clock className="h-4 w-4 text-yellow-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-400" />
    }
  }

  const getStatusBadge = (status: string) => {
    const baseClasses = "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
    
    switch (status) {
      case 'completed':
        return `${baseClasses} bg-green-100 text-green-800`
      case 'failed':
        return `${baseClasses} bg-red-100 text-red-800`
      case 'processing':
        return `${baseClasses} bg-yellow-100 text-yellow-800`
      default:
        return `${baseClasses} bg-gray-100 text-gray-800`
    }
  }

  const getLanguageName = (code: string) => {
    const languages: Record<string, string> = {
      en: 'English',
      hi: 'Hindi',
      ta: 'Tamil',
      te: 'Telugu',
      kn: 'Kannada',
      ml: 'Malayalam',
      bn: 'Bengali',
      gu: 'Gujarati',
      mr: 'Marathi',
      pa: 'Punjabi'
    }
    return languages[code] || code.toUpperCase()
  }

  const formatDate = (timestamp: string) => {
    return new Date(timestamp).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const handleDownload = (id: string, filename: string) => {
    // Mock download functionality
    console.log('Downloading:', id, filename)
  }

  const handlePreview = (id: string) => {
    // Mock preview functionality
    console.log('Previewing:', id)
  }

  const handleDelete = (id: string) => {
    if (window.confirm('Are you sure you want to delete this translation?')) {
      removeTranslation(id)
    }
  }

  const handleClearAll = () => {
    if (window.confirm('Are you sure you want to clear all translation history? This action cannot be undone.')) {
      clearHistory()
    }
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 mb-2 flex items-center">
              <History className="h-8 w-8 mr-3" />
              Translation History
            </h1>
            <p className="text-gray-600">
              View and manage your past translations with quality metrics and download options
            </p>
          </div>
          
          {filteredTranslations.length > 0 && (
            <button
              onClick={handleClearAll}
              className="btn-secondary text-red-600 border-red-200 hover:bg-red-50"
            >
              Clear All
            </button>
          )}
        </div>

        {/* Filters and Search */}
        <div className="card p-6 mb-6">
          <div className="grid md:grid-cols-4 gap-4">
            {/* Search */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search translations..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="input-field pl-10"
              />
            </div>

            {/* Status Filter */}
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as any)}
              className="input-field"
            >
              <option value="all">All Status</option>
              <option value="completed">Completed</option>
              <option value="failed">Failed</option>
              <option value="processing">Processing</option>
            </select>

            {/* Language Filter */}
            <select
              value={languageFilter}
              onChange={(e) => setLanguageFilter(e.target.value)}
              className="input-field"
            >
              <option value="all">All Languages</option>
              <option value="en-hi">English → Hindi</option>
              <option value="en-ta">English → Tamil</option>
              <option value="en-te">English → Telugu</option>
              <option value="en-kn">English → Kannada</option>
              <option value="en-ml">English → Malayalam</option>
              <option value="en-bn">English → Bengali</option>
            </select>

            {/* Sort */}
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="input-field"
            >
              <option value="date">Sort by Date</option>
              <option value="quality">Sort by Quality</option>
              <option value="filename">Sort by Filename</option>
            </select>
          </div>
        </div>

        {/* Results */}
        {filteredTranslations.length === 0 ? (
          <div className="card p-12 text-center">
            <History className="h-16 w-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              {translations.length === 0 ? 'No translations yet' : 'No results found'}
            </h3>
            <p className="text-gray-600 mb-6">
              {translations.length === 0 
                ? 'Start translating educational content to see your history here'
                : 'Try adjusting your search or filter criteria'
              }
            </p>
            {translations.length === 0 && (
              <a href="/translate" className="btn-primary">
                Start Translating
              </a>
            )}
          </div>
        ) : (
          <div className="space-y-4">
            {filteredTranslations.map((translation, index) => (
              <motion.div
                key={translation.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                className="card p-6 hover:shadow-md transition-shadow duration-200"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-start space-x-4 flex-1">
                    {/* File Icon */}
                    <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                      <FileText className="h-6 w-6 text-blue-600" />
                    </div>

                    {/* Details */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-3 mb-2">
                        <h3 className="font-semibold text-gray-900 truncate">
                          {translation.filename}
                        </h3>
                        <span className={getStatusBadge(translation.status)}>
                          {getStatusIcon(translation.status)}
                          <span className="ml-1">{translation.status}</span>
                        </span>
                      </div>
                      
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm text-gray-600">
                        <div className="flex items-center">
                          <Languages className="h-4 w-4 mr-2" />
                          {getLanguageName(translation.sourceLanguage)} → {getLanguageName(translation.targetLanguage)}
                        </div>
                        
                        <div className="flex items-center">
                          <BookOpen className="h-4 w-4 mr-2" />
                          {translation.subject.charAt(0).toUpperCase() + translation.subject.slice(1)}
                        </div>
                        
                        <div className="flex items-center">
                          <Calendar className="h-4 w-4 mr-2" />
                          {formatDate(translation.timestamp)}
                        </div>
                        
                        {translation.status === 'completed' && (
                          <div className="flex items-center">
                            <CheckCircle className="h-4 w-4 mr-2 text-green-600" />
                            Quality: {(translation.qualityScore * 100).toFixed(1)}%
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center space-x-2">
                    {translation.status === 'completed' && (
                      <>
                        <button
                          onClick={() => handlePreview(translation.id)}
                          className="p-2 text-gray-400 hover:text-blue-600 transition-colors"
                          title="Preview"
                        >
                          <Eye className="h-4 w-4" />
                        </button>
                        
                        <button
                          onClick={() => handleDownload(translation.id, translation.filename)}
                          className="p-2 text-gray-400 hover:text-green-600 transition-colors"
                          title="Download"
                        >
                          <Download className="h-4 w-4" />
                        </button>
                      </>
                    )}
                    
                    <button
                      onClick={() => handleDelete(translation.id)}
                      className="p-2 text-gray-400 hover:text-red-600 transition-colors"
                      title="Delete"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>

                {/* Quality Score Bar */}
                {translation.status === 'completed' && (
                  <div className="mt-4 pt-4 border-t border-gray-100">
                    <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                      <span>Quality Score</span>
                      <span>{(translation.qualityScore * 100).toFixed(1)}%</span>
                    </div>
                    <div className="progress-bar h-2">
                      <div
                        className={`h-2 rounded-full transition-all duration-300 ${
                          translation.qualityScore >= 0.95 ? 'bg-green-500' :
                          translation.qualityScore >= 0.85 ? 'bg-yellow-500' : 'bg-red-500'
                        }`}
                        style={{ width: `${translation.qualityScore * 100}%` }}
                      />
                    </div>
                  </div>
                )}
              </motion.div>
            ))}
          </div>
        )}

        {/* Summary Stats */}
        {filteredTranslations.length > 0 && (
          <div className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="card p-4 text-center">
              <div className="text-2xl font-bold text-blue-600">
                {filteredTranslations.length}
              </div>
              <div className="text-sm text-gray-600">Total Translations</div>
            </div>
            
            <div className="card p-4 text-center">
              <div className="text-2xl font-bold text-green-600">
                {filteredTranslations.filter(t => t.status === 'completed').length}
              </div>
              <div className="text-sm text-gray-600">Completed</div>
            </div>
            
            <div className="card p-4 text-center">
              <div className="text-2xl font-bold text-yellow-600">
                {(filteredTranslations
                  .filter(t => t.status === 'completed')
                  .reduce((sum, t) => sum + t.qualityScore, 0) / 
                  filteredTranslations.filter(t => t.status === 'completed').length * 100 || 0
                ).toFixed(1)}%
              </div>
              <div className="text-sm text-gray-600">Avg Quality</div>
            </div>
            
            <div className="card p-4 text-center">
              <div className="text-2xl font-bold text-purple-600">
                {Array.from(new Set(filteredTranslations.map(t => `${t.sourceLanguage}-${t.targetLanguage}`))).length}
              </div>
              <div className="text-sm text-gray-600">Language Pairs</div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default HistoryPage
