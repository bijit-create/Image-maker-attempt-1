import React from 'react'
import { Clock, Zap, Target, TrendingUp, Info } from 'lucide-react'
import { motion } from 'framer-motion'

interface PerformanceMetric {
  name: string
  target: string
  observed?: string
  status: 'achieved' | 'below_target' | 'above_target' | 'not_measured'
  unit?: string
  category?: string
}

interface PerformanceMetricsProps {
  metrics: PerformanceMetric[]
  showDetails?: boolean
}

export const PerformanceMetrics: React.FC<PerformanceMetricsProps> = ({
  metrics,
  showDetails = true
}) => {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'achieved':
        return <Target className="h-4 w-4 text-green-600" />
      case 'below_target':
        return <TrendingUp className="h-4 w-4 text-red-600" />
      case 'above_target':
        return <Zap className="h-4 w-4 text-yellow-600" />
      default:
        return <Clock className="h-4 w-4 text-gray-400" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'achieved':
        return 'text-green-600'
      case 'below_target':
        return 'text-red-600'
      case 'above_target':
        return 'text-yellow-600'
      default:
        return 'text-gray-500'
    }
  }

  const getStatusBadge = (status: string) => {
    const baseClasses = "inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium"
    
    switch (status) {
      case 'achieved':
        return `${baseClasses} bg-green-100 text-green-800`
      case 'below_target':
        return `${baseClasses} bg-red-100 text-red-800`
      case 'above_target':
        return `${baseClasses} bg-yellow-100 text-yellow-800`
      default:
        return `${baseClasses} bg-gray-100 text-gray-800`
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'achieved':
        return 'Target Met'
      case 'below_target':
        return 'Below Target'
      case 'above_target':
        return 'Above Target'
      default:
        return 'Not Measured'
    }
  }

  // Group metrics by category
  const categorizedMetrics = metrics.reduce((acc, metric) => {
    const category = metric.category || 'General'
    if (!acc[category]) {
      acc[category] = []
    }
    acc[category].push(metric)
    return acc
  }, {} as Record<string, PerformanceMetric[]>)

  const achievedCount = metrics.filter(m => m.status === 'achieved').length
  const overallPerformance = metrics.length > 0 ? (achievedCount / metrics.length) * 100 : 0

  return (
    <div className="card">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold flex items-center">
          Performance Metrics
          <Info className="h-4 w-4 ml-2 text-gray-400" />
        </h3>
        
        <div className="text-right">
          <div className={`text-xl font-bold ${overallPerformance >= 80 ? 'text-green-600' : overallPerformance >= 60 ? 'text-yellow-600' : 'text-red-600'}`}>
            {overallPerformance.toFixed(0)}%
          </div>
          <div className="text-xs text-gray-500">Targets Met</div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        <div className="performance-metric">
          <div className="text-sm text-gray-600">Total Metrics</div>
          <div className="text-lg font-semibold text-gray-900">{metrics.length}</div>
        </div>
        
        <div className="performance-metric">
          <div className="text-sm text-gray-600">Achieved</div>
          <div className="text-lg font-semibold text-green-600">
            {metrics.filter(m => m.status === 'achieved').length}
          </div>
        </div>
        
        <div className="performance-metric">
          <div className="text-sm text-gray-600">Below Target</div>
          <div className="text-lg font-semibold text-red-600">
            {metrics.filter(m => m.status === 'below_target').length}
          </div>
        </div>
        
        <div className="performance-metric">
          <div className="text-sm text-gray-600">Above Target</div>
          <div className="text-lg font-semibold text-yellow-600">
            {metrics.filter(m => m.status === 'above_target').length}
          </div>
        </div>
      </div>

      {/* Detailed Metrics */}
      {showDetails && (
        <div className="space-y-4">
          {Object.entries(categorizedMetrics).map(([category, categoryMetrics]) => (
            <div key={category} className="space-y-3">
              {Object.keys(categorizedMetrics).length > 1 && (
                <h4 className="font-medium text-gray-900 text-sm uppercase tracking-wider">
                  {category}
                </h4>
              )}
              
              <div className="space-y-2">
                {categoryMetrics.map((metric, index) => (
                  <motion.div
                    key={`${category}-${index}`}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                  >
                    <div className="flex items-center space-x-3 flex-1">
                      {getStatusIcon(metric.status)}
                      
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <span className="font-medium text-gray-900">{metric.name}</span>
                          <span className={getStatusBadge(metric.status)}>
                            {getStatusText(metric.status)}
                          </span>
                        </div>
                        
                        <div className="flex items-center space-x-4 mt-1 text-sm text-gray-600">
                          <span>Target: {metric.target}</span>
                          {metric.observed && (
                            <>
                              <span>•</span>
                              <span className={getStatusColor(metric.status)}>
                                Observed: {metric.observed}
                              </span>
                            </>
                          )}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Performance Insights */}
      <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
        <h4 className="font-medium text-blue-900 mb-2">Performance Insights</h4>
        <div className="text-sm text-blue-800 space-y-1">
          {overallPerformance >= 90 && (
            <p>✨ Excellent performance! All key metrics are meeting or exceeding targets.</p>
          )}
          
          {overallPerformance >= 70 && overallPerformance < 90 && (
            <p>👍 Good performance with room for optimization in some areas.</p>
          )}
          
          {overallPerformance < 70 && (
            <p>⚠️ Performance needs improvement. Consider reviewing system configuration.</p>
          )}
          
          {metrics.some(m => m.status === 'below_target') && (
            <p>
              💡 Tip: Focus on optimizing {metrics.filter(m => m.status === 'below_target').map(m => m.name.toLowerCase()).join(', ')} 
              for better overall performance.
            </p>
          )}
        </div>
      </div>

      {/* Legend */}
      <div className="mt-4 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between text-xs text-gray-500">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-1">
              <Target className="h-3 w-3 text-green-600" />
              <span>Target Met</span>
            </div>
            <div className="flex items-center space-x-1">
              <TrendingUp className="h-3 w-3 text-red-600" />
              <span>Below Target</span>
            </div>
            <div className="flex items-center space-x-1">
              <Zap className="h-3 w-3 text-yellow-600" />
              <span>Above Target</span>
            </div>
          </div>
          <span>Last updated: {new Date().toLocaleTimeString()}</span>
        </div>
      </div>
    </div>
  )
}
