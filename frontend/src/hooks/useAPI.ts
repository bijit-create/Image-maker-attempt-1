import { useState, useCallback } from 'react'

interface APIConfig {
  baseURL: string
  timeout: number
}

interface APIResponse<T = any> {
  success: boolean
  data?: T
  error?: string
  status: number
}

const defaultConfig: APIConfig = {
  baseURL: '/api',
  timeout: 30000
}

export const useAPI = (config: Partial<APIConfig> = {}) => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  
  const apiConfig = { ...defaultConfig, ...config }

  const request = useCallback(async <T = any>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<APIResponse<T>> => {
    setLoading(true)
    setError(null)

    try {
      const controller = new AbortController()
      const timeoutId = setTimeout(() => controller.abort(), apiConfig.timeout)

      const response = await fetch(`${apiConfig.baseURL}${endpoint}`, {
        ...options,
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      })

      clearTimeout(timeoutId)

      let data: T | undefined
      const contentType = response.headers.get('content-type')
      
      if (contentType && contentType.includes('application/json')) {
        data = await response.json()
      }

      if (!response.ok) {
        const errorMessage = (data as any)?.detail || 
                           (data as any)?.error?.message || 
                           `Request failed with status ${response.status}`
        throw new Error(errorMessage)
      }

      return {
        success: true,
        data,
        status: response.status
      }

    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred'
      setError(errorMessage)
      
      return {
        success: false,
        error: errorMessage,
        status: 0
      }
    } finally {
      setLoading(false)
    }
  }, [apiConfig])

  const get = useCallback(<T = any>(endpoint: string) => 
    request<T>(endpoint, { method: 'GET' }), [request])

  const post = useCallback(<T = any>(endpoint: string, data?: any) =>
    request<T>(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined
    }), [request])

  const put = useCallback(<T = any>(endpoint: string, data?: any) =>
    request<T>(endpoint, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined
    }), [request])

  const del = useCallback(<T = any>(endpoint: string) =>
    request<T>(endpoint, { method: 'DELETE' }), [request])

  const upload = useCallback(async <T = any>(
    endpoint: string,
    formData: FormData
  ): Promise<APIResponse<T>> => {
    setLoading(true)
    setError(null)

    try {
      const response = await fetch(`${apiConfig.baseURL}${endpoint}`, {
        method: 'POST',
        body: formData
        // Don't set Content-Type for FormData - browser will set it with boundary
      })

      let data: T | undefined
      const contentType = response.headers.get('content-type')
      
      if (contentType && contentType.includes('application/json')) {
        data = await response.json()
      }

      if (!response.ok) {
        const errorMessage = (data as any)?.detail || 
                           (data as any)?.error?.message || 
                           `Upload failed with status ${response.status}`
        throw new Error(errorMessage)
      }

      return {
        success: true,
        data,
        status: response.status
      }

    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Upload failed'
      setError(errorMessage)
      
      return {
        success: false,
        error: errorMessage,
        status: 0
      }
    } finally {
      setLoading(false)
    }
  }, [apiConfig])

  return {
    loading,
    error,
    request,
    get,
    post,
    put,
    delete: del,
    upload,
    clearError: () => setError(null)
  }
}
