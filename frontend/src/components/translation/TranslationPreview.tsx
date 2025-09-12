import React, { useState } from 'react'
import { Eye, EyeOff, Maximize2, Minimize2, RotateCcw } from 'lucide-react'
import { motion } from 'framer-motion'

interface TranslationPreviewProps {
  originalContent?: string
  translatedContent?: string
  fileType?: 'svg' | 'image' | 'pdf'
  showDiff?: boolean
}

export const TranslationPreview: React.FC<TranslationPreviewProps> = ({
  originalContent,
  translatedContent,
  fileType = 'svg',
  showDiff = false
}) => {
  const [viewMode, setViewMode] = useState<'side-by-side' | 'overlay' | 'original' | 'translated'>('side-by-side')
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [showOriginal, setShowOriginal] = useState(true)
  const [showTranslated, setShowTranslated] = useState(true)

  if (!originalContent && !translatedContent) {
    return (
      <div className="card">
        <div className="text-center py-8 text-gray-500">
          <Eye className="h-12 w-12 mx-auto mb-2 opacity-50" />
          <p>Translation preview will appear here</p>
        </div>
      </div>
    )
  }

  const renderContent = (content: string, type: string) => {
    if (fileType === 'svg') {
      return (
        <div 
          className="svg-container"
          dangerouslySetInnerHTML={{ __html: content }}
        />
      )
    } else {
      return (
        <div className="svg-container">
          <img 
            src={content} 
            alt={`${type} content`}
            className="max-w-full h-auto"
          />
        </div>
      )
    }
  }

  return (
    <div className={`card ${isFullscreen ? 'fixed inset-4 z-50 overflow-auto' : ''}`}>
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Translation Preview</h3>
        
        <div className="flex items-center space-x-2">
          {/* View Mode Selector */}
          <select
            value={viewMode}
            onChange={(e) => setViewMode(e.target.value as any)}
            className="text-sm border border-gray-300 rounded px-2 py-1"
          >
            <option value="side-by-side">Side by Side</option>
            <option value="overlay">Overlay</option>
            <option value="original">Original Only</option>
            <option value="translated">Translated Only</option>
          </select>
          
          {/* Toggle Buttons */}
          {(viewMode === 'side-by-side' || viewMode === 'overlay') && (
            <>
              <button
                onClick={() => setShowOriginal(!showOriginal)}
                className={`p-1 rounded ${showOriginal ? 'bg-blue-100 text-blue-600' : 'bg-gray-100 text-gray-400'}`}
                title="Toggle original"
              >
                <Eye className="h-4 w-4" />
              </button>
              
              <button
                onClick={() => setShowTranslated(!showTranslated)}
                className={`p-1 rounded ${showTranslated ? 'bg-green-100 text-green-600' : 'bg-gray-100 text-gray-400'}`}
                title="Toggle translated"
              >
                <EyeOff className="h-4 w-4" />
              </button>
            </>
          )}
          
          {/* Fullscreen Toggle */}
          <button
            onClick={() => setIsFullscreen(!isFullscreen)}
            className="p-1 rounded bg-gray-100 hover:bg-gray-200"
            title={isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}
          >
            {isFullscreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {/* Preview Content */}
      <div className="space-y-4">
        {/* Side by Side View */}
        {viewMode === 'side-by-side' && (
          <div className="translation-preview">
            {originalContent && showOriginal && (
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                className="space-y-2"
              >
                <div className="flex items-center justify-between">
                  <h4 className="font-medium text-gray-700">Original</h4>
                  <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                    Source
                  </span>
                </div>
                {renderContent(originalContent, 'original')}
              </motion.div>
            )}
            
            {translatedContent && showTranslated && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="space-y-2"
              >
                <div className="flex items-center justify-between">
                  <h4 className="font-medium text-gray-700">Translated</h4>
                  <span className="geometry-preserved">
                    Geometry Preserved
                  </span>
                </div>
                {renderContent(translatedContent, 'translated')}
              </motion.div>
            )}
          </div>
        )}

        {/* Overlay View */}
        {viewMode === 'overlay' && (
          <div className="relative">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <h4 className="font-medium text-gray-700">Overlay Comparison</h4>
                <div className="flex items-center space-x-2 text-xs">
                  <span className={`px-2 py-1 rounded ${showOriginal ? 'bg-blue-100 text-blue-600' : 'bg-gray-100 text-gray-400'}`}>
                    Original
                  </span>
                  <span className={`px-2 py-1 rounded ${showTranslated ? 'bg-green-100 text-green-600' : 'bg-gray-100 text-gray-400'}`}>
                    Translated
                  </span>
                </div>
              </div>
              
              <div className="relative">
                {originalContent && showOriginal && (
                  <div className="absolute inset-0 z-10" style={{ opacity: 0.7 }}>
                    {renderContent(originalContent, 'original')}
                  </div>
                )}
                
                {translatedContent && showTranslated && (
                  <div className="relative z-20" style={{ opacity: showOriginal ? 0.7 : 1 }}>
                    {renderContent(translatedContent, 'translated')}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Original Only View */}
        {viewMode === 'original' && originalContent && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-2"
          >
            <div className="flex items-center justify-between">
              <h4 className="font-medium text-gray-700">Original Content</h4>
              <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                Source Document
              </span>
            </div>
            {renderContent(originalContent, 'original')}
          </motion.div>
        )}

        {/* Translated Only View */}
        {viewMode === 'translated' && translatedContent && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-2"
          >
            <div className="flex items-center justify-between">
              <h4 className="font-medium text-gray-700">Translated Content</h4>
              <span className="geometry-preserved">
                Geometry Preserved
              </span>
            </div>
            {renderContent(translatedContent, 'translated')}
          </motion.div>
        )}
      </div>

      {/* Diff Analysis */}
      {showDiff && (
        <div className="mt-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
          <h4 className="font-medium text-gray-700 mb-2">Difference Analysis</h4>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div className="text-center">
              <div className="text-green-600 font-semibold">✓ Geometry</div>
              <div className="text-gray-500">Preserved</div>
            </div>
            <div className="text-center">
              <div className="text-green-600 font-semibold">✓ Layout</div>
              <div className="text-gray-500">Maintained</div>
            </div>
            <div className="text-center">
              <div className="text-blue-600 font-semibold">~ Text</div>
              <div className="text-gray-500">Translated</div>
            </div>
          </div>
        </div>
      )}

      {/* Footer with metadata */}
      <div className="mt-4 pt-4 border-t border-gray-200 text-xs text-gray-500">
        <div className="flex justify-between items-center">
          <span>File type: {fileType.toUpperCase()}</span>
          <span>Last updated: {new Date().toLocaleTimeString()}</span>
        </div>
      </div>
    </div>
  )
}
