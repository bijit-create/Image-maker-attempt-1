import React from 'react'
import { CheckCircle, XCircle, AlertCircle, Info } from 'lucide-react'
import { motion } from 'framer-motion'

interface QualityGate {
  id: string
  description: string
  required: boolean
  pass: boolean
  score?: number
  notes?: string
  threshold?: number
  observed?: number
}

interface QualityGatesDisplayProps {
  qualityGates: QualityGate[]
  showDetails?: boolean
}

export const QualityGatesDisplay: React.FC<QualityGatesDisplayProps> = ({
  qualityGates,
  showDetails = true
}) => {
  const passedGates = qualityGates.filter(gate => gate.pass)
  const failedGates = qualityGates.filter(gate => !gate.pass)
  const requiredGates = qualityGates.filter(gate => gate.required)
  const requiredPassed = requiredGates.filter(gate => gate.pass)
  
  const overallScore = qualityGates.length > 0 
    ? (passedGates.length / qualityGates.length) * 100 
    : 0
    
  const allRequiredPassed = requiredPassed.length === requiredGates.length

  const getStatusIcon = (gate: QualityGate) => {
    if (gate.pass) {
      return <CheckCircle className="h-5 w-5 text-green-600" />
    } else if (gate.required) {
      return <XCircle className="h-5 w-5 text-red-600" />
    } else {
      return <AlertCircle className="h-5 w-5 text-yellow-600" />
    }
  }

  const getStatusBadge = (gate: QualityGate) => {
    if (gate.pass) {
      return <span className="quality-gate-pass">Pass</span>
    } else if (gate.required) {
      return <span className="quality-gate-fail">Fail</span>
    } else {
      return <span className="quality-gate-warning">Warning</span>
    }
  }

  const getGradeColor = (score: number) => {
    if (score >= 90) return 'text-green-600'
    if (score >= 70) return 'text-yellow-600'
    return 'text-red-600'
  }

  return (
    <div className="card">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold flex items-center">
          Quality Gates
          <Info className="h-4 w-4 ml-2 text-gray-400" />
        </h3>
        
        <div className="flex items-center space-x-4">
          <div className="text-right">
            <div className={`text-2xl font-bold ${getGradeColor(overallScore)}`}>
              {overallScore.toFixed(0)}%
            </div>
            <div className="text-xs text-gray-500">Overall Score</div>
          </div>
          
          <div className={`px-3 py-1 rounded-full text-sm font-medium ${
            allRequiredPassed 
              ? 'bg-green-100 text-green-800' 
              : 'bg-red-100 text-red-800'
          }`}>
            {allRequiredPassed ? '✓ Passed' : '✗ Failed'}
          </div>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <div className="text-center p-3 bg-gray-50 rounded-lg">
          <div className="text-lg font-semibold text-gray-900">{qualityGates.length}</div>
          <div className="text-xs text-gray-500">Total Gates</div>
        </div>
        
        <div className="text-center p-3 bg-green-50 rounded-lg">
          <div className="text-lg font-semibold text-green-600">{passedGates.length}</div>
          <div className="text-xs text-gray-500">Passed</div>
        </div>
        
        <div className="text-center p-3 bg-red-50 rounded-lg">
          <div className="text-lg font-semibold text-red-600">{failedGates.length}</div>
          <div className="text-xs text-gray-500">Failed</div>
        </div>
        
        <div className="text-center p-3 bg-blue-50 rounded-lg">
          <div className="text-lg font-semibold text-blue-600">{requiredGates.length}</div>
          <div className="text-xs text-gray-500">Required</div>
        </div>
      </div>

      {/* Individual Gates */}
      {showDetails && (
        <div className="space-y-3">
          {qualityGates.map((gate, index) => (
            <motion.div
              key={gate.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className={`p-4 rounded-lg border ${
                gate.pass 
                  ? 'border-green-200 bg-green-50' 
                  : gate.required 
                    ? 'border-red-200 bg-red-50'
                    : 'border-yellow-200 bg-yellow-50'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start space-x-3 flex-1">
                  {getStatusIcon(gate)}
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-1">
                      <h4 className="font-medium text-gray-900">{gate.description}</h4>
                      {getStatusBadge(gate)}
                      {gate.required && (
                        <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                          Required
                        </span>
                      )}
                    </div>
                    
                    {/* Score Display */}
                    {gate.score !== undefined && (
                      <div className="flex items-center space-x-4 mt-2">
                        <div className="flex-1 bg-gray-200 rounded-full h-2">
                          <div
                            className={`h-2 rounded-full transition-all duration-300 ${
                              gate.pass ? 'bg-green-500' : 'bg-red-500'
                            }`}
                            style={{ width: `${(gate.score * 100)}%` }}
                          />
                        </div>
                        <span className="text-sm font-medium">
                          {(gate.score * 100).toFixed(1)}%
                        </span>
                      </div>
                    )}
                    
                    {/* Threshold vs Observed */}
                    {gate.threshold !== undefined && gate.observed !== undefined && (
                      <div className="mt-2 text-sm text-gray-600">
                        <span>Threshold: {gate.threshold}</span>
                        <span className="mx-2">|</span>
                        <span>Observed: {gate.observed}</span>
                      </div>
                    )}
                    
                    {/* Notes */}
                    {gate.notes && (
                      <p className="mt-2 text-sm text-gray-600">{gate.notes}</p>
                    )}
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Critical Gates Summary */}
      {failedGates.some(gate => gate.required) && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
          <div className="flex items-start space-x-3">
            <XCircle className="h-5 w-5 text-red-600 mt-0.5" />
            <div>
              <h4 className="font-medium text-red-900">Critical Issues Found</h4>
              <p className="text-red-700 text-sm mt-1">
                One or more required quality gates have failed. The translation may not meet 
                educational standards and should be reviewed before use.
              </p>
              <ul className="mt-2 text-red-700 text-sm list-disc list-inside">
                {failedGates.filter(gate => gate.required).map(gate => (
                  <li key={gate.id}>{gate.description}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Success Message */}
      {allRequiredPassed && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex items-center space-x-3">
            <CheckCircle className="h-5 w-5 text-green-600" />
            <div>
              <h4 className="font-medium text-green-900">Quality Standards Met</h4>
              <p className="text-green-700 text-sm mt-1">
                All required quality gates have passed. The translation meets educational 
                standards and is ready for use.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
