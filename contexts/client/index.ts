// Context Engineering Client - TypeScript/React Integration
// Provides a client library for interacting with the Python backend

import {
  ApiClient,
  ApiClientConfig,
  ApiResponse,
  ContextAssemblyRequest,
  ContextAssemblyResponse,
  ValidationRequest,
  ValidationResponse,
  PerformanceReportRequest,
  PerformanceReportResponse,
  LanguageDetectionRequest,
  LanguageDetectionResponse,
  QualityCheckRequest,
  QualityCheckResponse,
  SessionCreateRequest,
  SessionCreateResponse,
  SessionListRequest,
  SessionListResponse
} from '../types/api';
import {
  ContextSession,
  ContextEffectivenessReport,
  ValidationResult,
  LanguageDetectionResult
} from '../types';

export class ContextEngineeringClient implements ApiClient {
  private baseUrl: string;
  private timeout: number;
  private retries: number;
  private headers: Record<string, string>;

  constructor(config: ApiClientConfig) {
    this.baseUrl = config.baseUrl.replace(/\/$/, ''); // Remove trailing slash
    this.timeout = config.timeout;
    this.retries = config.retries;
    this.headers = {
      'Content-Type': 'application/json',
      ...config.headers
    };
  }

  private async request<T>(
    method: 'GET' | 'POST' | 'PUT' | 'DELETE',
    endpoint: string,
    data?: any,
    params?: any
  ): Promise<ApiResponse<T>> {
    const url = new URL(`${this.baseUrl}${endpoint}`);
    if (params) {
      Object.keys(params).forEach(key => {
        url.searchParams.append(key, params[key]);
      });
    }

    const requestConfig: RequestInit = {
      method,
      headers: this.headers,
      signal: AbortSignal.timeout(this.timeout)
    };

    if (data && (method === 'POST' || method === 'PUT')) {
      requestConfig.body = JSON.stringify(data);
    }

    try {
      const response = await fetch(url.toString(), requestConfig);
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error?.message || `HTTP ${response.status}`);
      }

      return result;
    } catch (error) {
      console.error(`API request failed: ${method} ${endpoint}`, error);
      throw error;
    }
  }

  async get<T = any>(endpoint: string, params?: any): Promise<ApiResponse<T>> {
    return this.request<T>('GET', endpoint, undefined, params);
  }

  async post<T = any>(endpoint: string, data?: any): Promise<ApiResponse<T>> {
    return this.request<T>('POST', endpoint, data);
  }

  async put<T = any>(endpoint: string, data?: any): Promise<ApiResponse<T>> {
    return this.request<T>('PUT', endpoint, data);
  }

  async delete<T = any>(endpoint: string): Promise<ApiResponse<T>> {
    return this.request<T>('DELETE', endpoint);
  }

  async upload<T = any>(endpoint: string, file: File, metadata?: any): Promise<ApiResponse<T>> {
    const formData = new FormData();
    formData.append('file', file);
    if (metadata) {
      formData.append('metadata', JSON.stringify(metadata));
    }

    const url = `${this.baseUrl}${endpoint}`;
    const response = await fetch(url, {
      method: 'POST',
      body: formData,
      signal: AbortSignal.timeout(this.timeout)
    });

    return response.json();
  }

  // Context Assembly Methods
  async assembleContext(request: ContextAssemblyRequest): Promise<ContextAssemblyResponse> {
    const response = await this.post<ContextAssemblyResponse>('/api/context/assemble', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Context assembly failed');
    }
    return response.data;
  }

  // Validation Methods
  async validateContext(request: ValidationRequest): Promise<ValidationResponse> {
    const response = await this.post<ValidationResponse>('/api/validation/check', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Validation failed');
    }
    return response.data;
  }

  async validateFiles(files: string[]): Promise<ValidationResponse> {
    return this.validateContext({ files });
  }

  // Performance Methods
  async getPerformanceReport(request: PerformanceReportRequest = {}): Promise<PerformanceReportResponse> {
    const response = await this.get<PerformanceReportResponse>('/api/performance/report', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Performance report failed');
    }
    return response.data;
  }

  // Language Processing Methods
  async detectLanguage(request: LanguageDetectionRequest): Promise<LanguageDetectionResponse> {
    const response = await this.post<LanguageDetectionResponse>('/api/language/detect', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Language detection failed');
    }
    return response.data;
  }

  // Quality Assurance Methods
  async runQualityCheck(request: QualityCheckRequest): Promise<QualityCheckResponse> {
    const response = await this.post<QualityCheckResponse>('/api/quality/check', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Quality check failed');
    }
    return response.data;
  }

  // Session Management Methods
  async createSession(request: SessionCreateRequest): Promise<SessionCreateResponse> {
    const response = await this.post<SessionCreateResponse>('/api/sessions', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Session creation failed');
    }
    return response.data;
  }

  async getSession(sessionId: string): Promise<ContextSession> {
    const response = await this.get<{ session: ContextSession }>(`/api/sessions/${sessionId}`);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Session retrieval failed');
    }
    return response.data.session;
  }

  async listSessions(request: SessionListRequest = { page: 1, limit: 10 }): Promise<SessionListResponse> {
    const response = await this.get<SessionListResponse>('/api/sessions', request);
    if (!response.success || !response.data) {
      throw new Error(response.error?.message || 'Session list failed');
    }
    return response.data;
  }

  async deleteSession(sessionId: string): Promise<void> {
    const response = await this.delete(`/api/sessions/${sessionId}`);
    if (!response.success) {
      throw new Error(response.error?.message || 'Session deletion failed');
    }
  }
}

// React Hooks for Context Engineering
import { useState, useEffect, useCallback } from 'react';

export interface UseContextAssemblyHook {
  session: ContextSession | null;
  loading: boolean;
  error: string | null;
  assemble: (request: ContextAssemblyRequest) => Promise<void>;
  clear: () => void;
}

export function useContextAssembly(client: ContextEngineeringClient): UseContextAssemblyHook {
  const [session, setSession] = useState<ContextSession | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const assemble = useCallback(async (request: ContextAssemblyRequest) => {
    setLoading(true);
    setError(null);

    try {
      const result = await client.assembleContext(request);
      setSession({
        sessionId: result.sessionId,
        taskType: request.taskType,
        context: result.context,
        validation: result.validation,
        files: request.files,
        timestamp: new Date().toISOString(),
        performanceMetrics: result.performanceMetrics,
        qualityGates: result.qualityGates
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Assembly failed');
    } finally {
      setLoading(false);
    }
  }, [client]);

  const clear = useCallback(() => {
    setSession(null);
    setError(null);
  }, []);

  return { session, loading, error, assemble, clear };
}

export interface UseValidationHook {
  result: ValidationResponse | null;
  loading: boolean;
  error: string | null;
  validate: (request: ValidationRequest) => Promise<void>;
  clear: () => void;
}

export function useValidation(client: ContextEngineeringClient): UseValidationHook {
  const [result, setResult] = useState<ValidationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validate = useCallback(async (request: ValidationRequest) => {
    setLoading(true);
    setError(null);

    try {
      const validationResult = await client.validateContext(request);
      setResult(validationResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Validation failed');
    } finally {
      setLoading(false);
    }
  }, [client]);

  const clear = useCallback(() => {
    setResult(null);
    setError(null);
  }, []);

  return { result, loading, error, validate, clear };
}

export interface UsePerformanceReportHook {
  report: ContextEffectivenessReport | null;
  loading: boolean;
  error: string | null;
  generate: (request?: PerformanceReportRequest) => Promise<void>;
  refresh: () => void;
}

export function usePerformanceReport(client: ContextEngineeringClient): UsePerformanceReportHook {
  const [report, setReport] = useState<ContextEffectivenessReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generate = useCallback(async (request: PerformanceReportRequest = {}) => {
    setLoading(true);
    setError(null);

    try {
      const result = await client.getPerformanceReport(request);
      setReport(result.report);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Report generation failed');
    } finally {
      setLoading(false);
    }
  }, [client]);

  const refresh = useCallback(() => {
    if (report) {
      generate();
    }
  }, [generate, report]);

  return { report, loading, error, generate, refresh };
}

export interface UseLanguageDetectionHook {
  result: LanguageDetectionResult | null;
  loading: boolean;
  error: string | null;
  detect: (text: string, request?: Partial<LanguageDetectionRequest>) => Promise<void>;
  clear: () => void;
}

export function useLanguageDetection(client: ContextEngineeringClient): UseLanguageDetectionHook {
  const [result, setResult] = useState<LanguageDetectionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const detect = useCallback(async (
    text: string,
    request: Partial<LanguageDetectionRequest> = {}
  ) => {
    setLoading(true);
    setError(null);

    try {
      const detectionRequest: LanguageDetectionRequest = {
        text,
        ...request
      };
      const detectionResult = await client.detectLanguage(detectionRequest);
      setResult(detectionResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Language detection failed');
    } finally {
      setLoading(false);
    }
  }, [client]);

  const clear = useCallback(() => {
    setResult(null);
    setError(null);
  }, []);

  return { result, loading, error, detect, clear };
}

// Factory function for creating configured client
export function createContextEngineeringClient(config: ApiClientConfig): ContextEngineeringClient {
  return new ContextEngineeringClient(config);
}

// Default client configuration
export const DEFAULT_CLIENT_CONFIG: ApiClientConfig = {
  baseUrl: process.env.REACT_APP_CONTEXT_API_URL || 'http://localhost:8000',
  timeout: 30000,
  retries: 3,
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': process.env.REACT_APP_API_KEY || ''
  }
};

// Export default client instance
export const defaultClient = createContextEngineeringClient(DEFAULT_CLIENT_CONFIG);

// Export everything
export * from '../types';
export { ContextEngineeringClient as default };
