import React from 'react'
import { motion } from 'framer-motion'
import { CheckCircle, Clock, Upload, Languages, Download, AlertCircle } from 'lucide-react'

interface ProgressStep {
  id: string
  label: string
  description: string
  status: 'pending' | 'active' | 'completed' | 'error'
  icon: React.ReactNode
  progress?: number
}

interface TranslationProgressProps {
  progress: {
    currentStep: number
    totalSteps: number
    stepProgress: number
    message: string
    estimatedTimeRemaining?: number
  }
}

export const TranslationProgress: React.FC<TranslationProgressProps> = ({
  progress
}) => {
  const steps: ProgressStep[] = [
    {
      id: 'upload',
      label: 'File Processing',
      description: 'Analyzing uploaded file and extracting content',
      status: progress.currentStep > 0 ? 'completed' : progress.currentStep === 0 ? 'active' : 'pending',
      icon: <Upload className="h-5 w-5" />,
      progress: progress.currentStep === 0 ? progress.stepProgress : progress.currentStep > 0 ? 100 : 0
    },
    {
      id: 'ocr',
      label: 'Text Extraction',
      description: 'Extracting text from images using advanced OCR',
      status: progress.currentStep > 1 ? 'completed' : progress.currentStep === 1 ? 'active' : 'pending',
      icon: <Clock className="h-5 w-5" />,
      progress: progress.currentStep === 1 ? progress.stepProgress : progress.currentStep > 1 ? 100 : 0
    },
    {
      id: 'translation',
      label: 'AI Translation',
      description: 'Translating content with NCERT compliance',
      status: progress.currentStep > 2 ? 'completed' : progress.currentStep === 2 ? 'active' : 'pending',
      icon: <Languages className="h-5 w-5" />,
      progress: progress.currentStep === 2 ? progress.stepProgress : progress.currentStep > 2 ? 100 : 0
    },
    {
      id: 'validation',
      label: 'Quality Validation',
      description: 'Validating geometry and educational compliance',
      status: progress.currentStep > 3 ? 'completed' : progress.currentStep === 3 ? 'active' : 'pending',
      icon: <CheckCircle className="h-5 w-5" />,
      progress: progress.currentStep === 3 ? progress.stepProgress : progress.currentStep > 3 ? 100 : 0
    },
    {
      id: 'finalization',
      label: 'Finalization',
      description: 'Generating final output and quality reports',
      status: progress.currentStep > 4 ? 'completed' : progress.currentStep === 4 ? 'active' : 'pending',
      icon: <Download className="h-5 w-5" />,
      progress: progress.currentStep === 4 ? progress.stepProgress : progress.currentStep > 4 ? 100 : 0
    }
  ]

  const getStepColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600'
      case 'active':
        return 'text-blue-600'
      case 'error':
        return 'text-red-600'
      default:
        return 'text-gray-400'
    }
  }

  const getStepBgColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100'
      case 'active':
        return 'bg-blue-100'
      case 'error':
        return 'bg-red-100'
      default:
        return 'bg-gray-100'
    }
  }

  const overallProgress = ((progress.currentStep * 100 + progress.stepProgress) / (progress.totalSteps * 100)) * 100

  return (
    <div className="card">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold">Translation Progress</h3>
        <div className="text-right">
          <div className="text-2xl font-bold text-blue-600">
            {overallProgress.toFixed(0)}%
          </div>
          <div className="text-xs text-gray-500">Complete</div>
        </div>
      </div>

      {/* Overall Progress Bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-gray-600 mb-2">
          <span>Overall Progress</span>
          {progress.estimatedTimeRemaining && (
            <span>Est. {Math.ceil(progress.estimatedTimeRemaining / 60)} min remaining</span>
          )}
        </div>
        <div className="progress-bar">
          <motion.div
            className="progress-fill"
            initial={{ width: 0 }}
            animate={{ width: `${overallProgress}%` }}
            transition={{ duration: 0.5 }}
          />
        </div>
      </div>

      {/* Current Status Message */}
      <div className="mb-6 p-3 bg-blue-50 rounded-lg border border-blue-200">
        <p className="text-blue-800 font-medium">{progress.message}</p>
      </div>

      {/* Step-by-Step Progress */}
      <div className="space-y-4">
        {steps.map((step, index) => (
          <motion.div
            key={step.id}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="flex items-start space-x-4"
          >
            {/* Step Icon */}
            <div className={`flex items-center justify-center w-10 h-10 rounded-full ${getStepBgColor(step.status)}`}>
              <div className={getStepColor(step.status)}>
                {step.status === 'completed' ? (
                  <CheckCircle className="h-5 w-5" />
                ) : step.status === 'error' ? (
                  <AlertCircle className="h-5 w-5" />
                ) : (
                  step.icon
                )}
              </div>
            </div>

            {/* Step Content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between">
                <h4 className={`font-medium ${step.status === 'completed' ? 'text-green-900' : step.status === 'active' ? 'text-blue-900' : 'text-gray-700'}`}>
                  {step.label}
                </h4>
                
                {step.status === 'active' && (
                  <span className="text-blue-600 text-sm font-medium">
                    {step.progress?.toFixed(0)}%
                  </span>
                )}
                
                {step.status === 'completed' && (
                  <span className="text-green-600 text-sm font-medium">
                    ✓ Done
                  </span>
                )}
              </div>
              
              <p className="text-sm text-gray-600 mt-1">{step.description}</p>
              
              {/* Individual Step Progress */}
              {step.status === 'active' && step.progress !== undefined && (
                <div className="mt-2">
                  <div className="progress-bar h-1">
                    <motion.div
                      className="h-1 bg-blue-600 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${step.progress}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                </div>
              )}
            </div>

            {/* Connection Line */}
            {index < steps.length - 1 && (
              <div className="absolute left-[1.25rem] mt-12 w-0.5 h-8 bg-gray-200" />
            )}
          </motion.div>
        ))}
      </div>

      {/* Additional Information */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-500">Current Step:</span>
            <p className="font-medium">
              {steps[progress.currentStep]?.label || 'Initializing...'}
            </p>
          </div>
          <div>
            <span className="text-gray-500">Step Progress:</span>
            <p className="font-medium">{progress.stepProgress.toFixed(0)}%</p>
          </div>
        </div>
      </div>

      {/* Tips */}
      <div className="mt-4 p-3 bg-gray-50 rounded-lg">
        <p className="text-xs text-gray-600">
          💡 Tip: Translation time depends on content complexity and file size. 
          Educational content with mathematical notation may take longer to process accurately.
        </p>
      </div>
    </div>
  )
}
