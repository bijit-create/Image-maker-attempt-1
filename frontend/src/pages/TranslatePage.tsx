import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Upload, 
  FileText, 
  Image as ImageIcon, 
  Languages, 
  CheckCircle, 
  AlertCircle,
  Download,
  Eye,
  Settings
} from 'lucide-react'

import { LanguageSelector } from '../components/translation/LanguageSelector'
import { EducationalContextSelector } from '../components/translation/EducationalContextSelector'
import { TranslationPreview } from '../components/translation/TranslationPreview'
import { QualityGatesDisplay } from '../components/translation/QualityGatesDisplay'
import { PerformanceMetrics } from '../components/translation/PerformanceMetrics'
import { TranslationProgress } from '../components/translation/TranslationProgress'
import { useTranslation } from '../hooks/useTranslation'

interface FileUpload {
  file: File
  preview: string
  type: 'svg' | 'image' | 'pdf'
}

const TranslatePage: React.FC = () => {
  const [uploadedFile, setUploadedFile] = useState<FileUpload | null>(null)
  const [sourceLanguage, setSourceLanguage] = useState('en')
  const [targetLanguage, setTargetLanguage] = useState('hi')
  const [educationalContext, setEducationalContext] = useState({
    subject: 'math',
    gradeLevel: 10,
    curriculum: 'NCERT'
  })
  const [showAdvancedSettings, setShowAdvancedSettings] = useState(false)
  
  const {
    translateFile,
    translationResult,
    isLoading,
    progress,
    error,
    clearError
  } = useTranslation()

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (!file) return

    // Determine file type
    let fileType: 'svg' | 'image' | 'pdf'
    if (file.type === 'image/svg+xml') {
      fileType = 'svg'
    } else if (file.type === 'application/pdf') {
      fileType = 'pdf'
    } else {
      fileType = 'image'
    }

    // Create preview URL
    const preview = URL.createObjectURL(file)
    
    setUploadedFile({ file, preview, type: fileType })
    clearError()
  }, [clearError])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/svg+xml': ['.svg'],
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'application/pdf': ['.pdf']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: false
  })

  const handleTranslate = async () => {
    if (!uploadedFile) return

    await translateFile(
      uploadedFile.file,
      sourceLanguage,
      targetLanguage,
      educationalContext
    )
  }

  const handleDownload = () => {
    if (!translationResult?.downloadUrl) return
    
    const link = document.createElement('a')
    link.href = translationResult.downloadUrl
    link.download = `translated_${uploadedFile?.file.name}`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const removeFile = () => {
    setUploadedFile(null)
    if (translationResult) {
      // Clear translation result when removing file
    }
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Translate Educational Content
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Upload your educational images, diagrams, or documents for AI-powered translation 
            with NCERT compliance and geometry preservation.
          </p>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Left Column - Upload and Settings */}
          <div className="space-y-6">
            {/* File Upload */}
            <div className="card">
              <h2 className="text-xl font-semibold mb-4 flex items-center">
                <Upload className="h-5 w-5 mr-2" />
                Upload File
              </h2>
              
              {!uploadedFile ? (
                <div
                  {...getRootProps()}
                  className={`file-upload-zone ${isDragActive ? 'dragover' : ''}`}
                >
                  <input {...getInputProps()} />
                  <div className="space-y-4">
                    <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
                      <Upload className="h-8 w-8 text-blue-600" />
                    </div>
                    
                    {isDragActive ? (
                      <p className="text-lg text-blue-600 font-medium">
                        Drop your file here...
                      </p>
                    ) : (
                      <>
                        <p className="text-lg text-gray-700 font-medium">
                          Drag & drop your file here, or click to browse
                        </p>
                        <p className="text-sm text-gray-500">
                          Supports SVG, PNG, JPG, and PDF files up to 10MB
                        </p>
                      </>
                    )}
                  </div>
                </div>
              ) : (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="border border-gray-200 rounded-lg p-4"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {uploadedFile.type === 'svg' ? (
                        <FileText className="h-8 w-8 text-blue-600" />
                      ) : uploadedFile.type === 'pdf' ? (
                        <FileText className="h-8 w-8 text-red-600" />
                      ) : (
                        <ImageIcon className="h-8 w-8 text-green-600" />
                      )}
                      
                      <div>
                        <p className="font-medium text-gray-900">
                          {uploadedFile.file.name}
                        </p>
                        <p className="text-sm text-gray-500">
                          {(uploadedFile.file.size / 1024 / 1024).toFixed(2)} MB
                        </p>
                      </div>
                    </div>
                    
                    <button
                      onClick={removeFile}
                      className="text-gray-400 hover:text-red-500 transition-colors"
                      disabled={isLoading}
                    >
                      ×
                    </button>
                  </div>
                  
                  {/* File Preview */}
                  {uploadedFile.type === 'svg' && (
                    <div className="mt-4 border border-gray-200 rounded-lg overflow-hidden">
                      <div className="bg-gray-50 p-2 text-xs text-gray-600">Preview</div>
                      <div className="p-4 bg-white max-h-64 overflow-auto">
                        <div dangerouslySetInnerHTML={{ 
                          __html: `<img src="${uploadedFile.preview}" alt="SVG Preview" style="max-width: 100%; height: auto;" />` 
                        }} />
                      </div>
                    </div>
                  )}
                </motion.div>
              )}
            </div>

            {/* Language Selection */}
            <div className="card">
              <h2 className="text-xl font-semibold mb-4 flex items-center">
                <Languages className="h-5 w-5 mr-2" />
                Language Settings
              </h2>
              
              <div className="grid md:grid-cols-2 gap-4">
                <LanguageSelector
                  label="From"
                  value={sourceLanguage}
                  onChange={setSourceLanguage}
                  disabled={isLoading}
                />
                
                <LanguageSelector
                  label="To"
                  value={targetLanguage}
                  onChange={setTargetLanguage}
                  disabled={isLoading}
                />
              </div>
              
              {/* Language swap button */}
              <div className="flex justify-center mt-4">
                <button
                  onClick={() => {
                    const temp = sourceLanguage
                    setSourceLanguage(targetLanguage)
                    setTargetLanguage(temp)
                  }}
                  className="btn-secondary"
                  disabled={isLoading}
                >
                  ⇄ Swap Languages
                </button>
              </div>
            </div>

            {/* Educational Context */}
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Educational Context</h2>
              <EducationalContextSelector
                value={educationalContext}
                onChange={setEducationalContext}
                disabled={isLoading}
              />
            </div>

            {/* Advanced Settings */}
            <div className="card">
              <button
                onClick={() => setShowAdvancedSettings(!showAdvancedSettings)}
                className="w-full flex items-center justify-between text-left"
              >
                <h2 className="text-xl font-semibold flex items-center">
                  <Settings className="h-5 w-5 mr-2" />
                  Advanced Settings
                </h2>
                <span className="text-gray-400">
                  {showAdvancedSettings ? '−' : '+'}
                </span>
              </button>
              
              <AnimatePresence>
                {showAdvancedSettings && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="mt-4 space-y-4"
                  >
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Quality Settings
                      </label>
                      <div className="space-y-2">
                        <label className="flex items-center">
                          <input
                            type="checkbox"
                            defaultChecked
                            disabled
                            className="mr-2"
                          />
                          <span className="text-sm">Preserve geometry (required)</span>
                        </label>
                        <label className="flex items-center">
                          <input
                            type="checkbox"
                            defaultChecked
                            disabled
                            className="mr-2"
                          />
                          <span className="text-sm">NCERT compliance validation (required)</span>
                        </label>
                        <label className="flex items-center">
                          <input
                            type="checkbox"
                            defaultChecked
                            className="mr-2"
                          />
                          <span className="text-sm">Indic script shaping validation</span>
                        </label>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>

            {/* Translate Button */}
            <button
              onClick={handleTranslate}
              disabled={!uploadedFile || isLoading}
              className="w-full btn-primary py-4 text-lg font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? 'Translating...' : 'Translate Content'}
            </button>
          </div>

          {/* Right Column - Results */}
          <div className="space-y-6">
            {/* Progress */}
            {isLoading && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <TranslationProgress progress={progress} />
              </motion.div>
            )}

            {/* Error Display */}
            {error && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="card border-red-200 bg-red-50"
              >
                <div className="flex items-start space-x-3">
                  <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
                  <div>
                    <h3 className="font-medium text-red-900">Translation Failed</h3>
                    <p className="text-red-700 mt-1">{error}</p>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Translation Results */}
            {translationResult && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="space-y-6"
              >
                {/* Success Banner */}
                <div className="card border-green-200 bg-green-50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <CheckCircle className="h-5 w-5 text-green-600" />
                      <div>
                        <h3 className="font-medium text-green-900">Translation Complete</h3>
                        <p className="text-green-700">
                          Quality Score: {(translationResult.qualityScore * 100).toFixed(1)}%
                        </p>
                      </div>
                    </div>
                    
                    <div className="flex space-x-2">
                      <button className="btn-secondary flex items-center">
                        <Eye className="h-4 w-4 mr-2" />
                        Preview
                      </button>
                      <button 
                        onClick={handleDownload}
                        className="btn-primary flex items-center"
                      >
                        <Download className="h-4 w-4 mr-2" />
                        Download
                      </button>
                    </div>
                  </div>
                </div>

                {/* Translation Preview */}
                <TranslationPreview
                  originalContent={uploadedFile?.preview}
                  translatedContent={translationResult.translatedContent}
                  fileType={uploadedFile?.type}
                />

                {/* Quality Gates */}
                <QualityGatesDisplay qualityGates={translationResult.qualityGates} />

                {/* Performance Metrics */}
                <PerformanceMetrics metrics={translationResult.performanceMetrics} />
              </motion.div>
            )}

            {/* Help Text */}
            {!uploadedFile && !isLoading && !translationResult && (
              <div className="card border-blue-200 bg-blue-50">
                <h3 className="font-medium text-blue-900 mb-2">Getting Started</h3>
                <ul className="space-y-1 text-blue-800 text-sm">
                  <li>• Upload an educational image, diagram, or document</li>
                  <li>• Select your source and target languages</li>
                  <li>• Provide educational context for better accuracy</li>
                  <li>• Click translate to start the AI-powered translation</li>
                  <li>• Review quality metrics and download your result</li>
                </ul>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default TranslatePage
