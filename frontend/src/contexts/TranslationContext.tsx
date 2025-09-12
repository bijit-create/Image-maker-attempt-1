import React, { createContext, useContext, useReducer, ReactNode } from 'react'

interface TranslationState {
  currentJob: string | null
  recentTranslations: TranslationHistoryItem[]
  preferences: UserPreferences
  statistics: TranslationStatistics
}

interface TranslationHistoryItem {
  id: string
  filename: string
  sourceLanguage: string
  targetLanguage: string
  subject: string
  qualityScore: number
  timestamp: string
  status: 'completed' | 'failed' | 'processing'
}

interface UserPreferences {
  defaultSourceLanguage: string
  defaultTargetLanguage: string
  defaultSubject: string
  defaultGradeLevel: number
  autoSave: boolean
  qualityThreshold: number
}

interface TranslationStatistics {
  totalTranslations: number
  successRate: number
  averageQualityScore: number
  favoriteLanguagePair: string
  totalProcessingTime: number
}

type TranslationAction =
  | { type: 'SET_CURRENT_JOB'; payload: string }
  | { type: 'ADD_TRANSLATION'; payload: TranslationHistoryItem }
  | { type: 'UPDATE_PREFERENCES'; payload: Partial<UserPreferences> }
  | { type: 'UPDATE_STATISTICS'; payload: Partial<TranslationStatistics> }
  | { type: 'CLEAR_HISTORY' }
  | { type: 'REMOVE_TRANSLATION'; payload: string }

const initialState: TranslationState = {
  currentJob: null,
  recentTranslations: [],
  preferences: {
    defaultSourceLanguage: 'en',
    defaultTargetLanguage: 'hi',
    defaultSubject: 'math',
    defaultGradeLevel: 10,
    autoSave: true,
    qualityThreshold: 0.95
  },
  statistics: {
    totalTranslations: 0,
    successRate: 0,
    averageQualityScore: 0,
    favoriteLanguagePair: 'en-hi',
    totalProcessingTime: 0
  }
}

const translationReducer = (state: TranslationState, action: TranslationAction): TranslationState => {
  switch (action.type) {
    case 'SET_CURRENT_JOB':
      return {
        ...state,
        currentJob: action.payload
      }

    case 'ADD_TRANSLATION':
      const newTranslation = action.payload
      const updatedTranslations = [newTranslation, ...state.recentTranslations].slice(0, 50) // Keep last 50
      
      // Update statistics
      const totalCompleted = updatedTranslations.filter(t => t.status === 'completed').length
      const totalTranslations = updatedTranslations.length
      const successRate = totalCompleted / totalTranslations
      const averageQuality = updatedTranslations
        .filter(t => t.status === 'completed')
        .reduce((sum, t) => sum + t.qualityScore, 0) / totalCompleted || 0

      return {
        ...state,
        recentTranslations: updatedTranslations,
        statistics: {
          ...state.statistics,
          totalTranslations,
          successRate,
          averageQualityScore: averageQuality
        }
      }

    case 'UPDATE_PREFERENCES':
      return {
        ...state,
        preferences: {
          ...state.preferences,
          ...action.payload
        }
      }

    case 'UPDATE_STATISTICS':
      return {
        ...state,
        statistics: {
          ...state.statistics,
          ...action.payload
        }
      }

    case 'CLEAR_HISTORY':
      return {
        ...state,
        recentTranslations: [],
        statistics: {
          ...state.statistics,
          totalTranslations: 0,
          successRate: 0,
          averageQualityScore: 0
        }
      }

    case 'REMOVE_TRANSLATION':
      const filtered = state.recentTranslations.filter(t => t.id !== action.payload)
      const remaining = filtered.filter(t => t.status === 'completed').length
      const newSuccessRate = filtered.length > 0 ? remaining / filtered.length : 0
      const newAverage = filtered
        .filter(t => t.status === 'completed')
        .reduce((sum, t) => sum + t.qualityScore, 0) / remaining || 0

      return {
        ...state,
        recentTranslations: filtered,
        statistics: {
          ...state.statistics,
          totalTranslations: filtered.length,
          successRate: newSuccessRate,
          averageQualityScore: newAverage
        }
      }

    default:
      return state
  }
}

const TranslationContext = createContext<{
  state: TranslationState
  dispatch: React.Dispatch<TranslationAction>
} | null>(null)

export const TranslationProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [state, dispatch] = useReducer(translationReducer, initialState)

  return (
    <TranslationContext.Provider value={{ state, dispatch }}>
      {children}
    </TranslationContext.Provider>
  )
}

export const useTranslationContext = () => {
  const context = useContext(TranslationContext)
  if (!context) {
    throw new Error('useTranslationContext must be used within a TranslationProvider')
  }
  return context
}

// Helper hooks for common operations
export const useTranslationHistory = () => {
  const { state, dispatch } = useTranslationContext()
  
  const addTranslation = (translation: Omit<TranslationHistoryItem, 'id' | 'timestamp'>) => {
    const fullTranslation: TranslationHistoryItem = {
      ...translation,
      id: `trans_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date().toISOString()
    }
    dispatch({ type: 'ADD_TRANSLATION', payload: fullTranslation })
  }

  const removeTranslation = (id: string) => {
    dispatch({ type: 'REMOVE_TRANSLATION', payload: id })
  }

  const clearHistory = () => {
    dispatch({ type: 'CLEAR_HISTORY' })
  }

  return {
    translations: state.recentTranslations,
    addTranslation,
    removeTranslation,
    clearHistory
  }
}

export const useTranslationPreferences = () => {
  const { state, dispatch } = useTranslationContext()
  
  const updatePreferences = (updates: Partial<UserPreferences>) => {
    dispatch({ type: 'UPDATE_PREFERENCES', payload: updates })
  }

  return {
    preferences: state.preferences,
    updatePreferences
  }
}

export const useTranslationStatistics = () => {
  const { state, dispatch } = useTranslationContext()
  
  const updateStatistics = (updates: Partial<TranslationStatistics>) => {
    dispatch({ type: 'UPDATE_STATISTICS', payload: updates })
  }

  return {
    statistics: state.statistics,
    updateStatistics
  }
}
