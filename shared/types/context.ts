// Shared TypeScript interfaces for the Educational Image Translation system
// These types are used across frontend and backend for consistency

export interface QualityGate {
  id: string;
  description: string;
  required: boolean;
  pass: boolean;
  notes?: string;
}

export interface PerformanceMetric {
  name: string;
  target: string;
  observed?: string;
}

export interface LanguageContext {
  lang: string;
  fonts: string[];
  shapingEngine: 'harfbuzz';
  glossaryPath: string;
}

// Extended interfaces for comprehensive type safety

export interface ContextSession {
  sessionId: string;
  taskType: string;
  context: string;
  validation?: ValidationResult;
  files: string[];
  timestamp: string;
  performanceMetrics?: PerformanceMetric[];
  qualityGates?: QualityGate[];
}

export interface ValidationResult {
  passed: boolean;
  score: number;
  details: string[];
  recommendations: string[];
  tokenCount: number;
  compressionRatio: number;
}

export interface TranslationRequest {
  text: string;
  sourceLanguage: string;
  targetLanguage: string;
  context?: EducationalContext;
  preserveGeometry?: boolean;
  qualityGates?: QualityGate[];
}

export interface TranslationResponse {
  translatedText: string;
  confidence: number;
  qualityGates: QualityGate[];
  performanceMetrics: PerformanceMetric[];
  warnings?: string[];
}

export interface EducationalContext {
  subject: string;
  gradeLevel: number;
  curriculum: string;
  difficulty: 'basic' | 'intermediate' | 'advanced';
  learningObjectives?: string[];
}

export interface SVGTranslationRequest extends TranslationRequest {
  svgContent: string;
  preserveGeometry: true;
  elementMapping?: Record<string, string>;
}

export interface SVGTranslationResponse extends TranslationResponse {
  translatedSvg: string;
  geometryPreserved: boolean;
  elementMapping: Record<string, string>;
}

// API Types
export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

export interface ContextAssemblyRequest {
  taskType: string;
  files?: string[];
  customInstructions?: string;
  validate?: boolean;
}

export interface ContextAssemblyResponse {
  sessionId: string;
  context: string;
  validation?: ValidationResult;
  qualityGates?: QualityGate[];
  performanceMetrics?: PerformanceMetric[];
}

// Performance and Monitoring
export interface PerformanceMetrics {
  totalInteractions: number;
  averageContextSize: number;
  averageTokenCount: number;
  averageQualityScore: number;
  averageComplianceScore: number;
  averageRelevanceScore: number;
  averageTimeSaved?: number;
  averageUserSatisfaction?: number;
  contextEfficiencyRatio: number;
  cacheHitRate: number;
  compressionRatio: number;
}

export interface ContextEffectivenessReport {
  periodStart: string;
  periodEnd: string;
  metrics: PerformanceMetrics;
  taskBreakdown: Record<string, PerformanceMetrics>;
  trends: Record<string, number>;
  recommendations: string[];
  alerts: string[];
}

// Language and Script Processing
export interface IndicLanguageConfig {
  language: string;
  script: string;
  conjunct_handling: 'strict' | 'relaxed';
  matra_positioning: 'traditional' | 'modern';
  numeral_system: 'devanagari' | 'arabic';
  special_characters: string[];
}

export interface GlossaryEntry {
  term: string;
  definition: string;
  translations: Record<string, string>;
  context: string;
  subject: string;
  gradeLevel: number[];
  pronunciation?: string;
  examples?: string[];
  synonyms?: string[];
  antonyms?: string[];
}

export interface GlossaryLookupResult {
  term: string;
  found: boolean;
  entry?: GlossaryEntry;
  confidence: number;
  alternatives?: string[];
  contextMatch: boolean;
}

// Configuration Types
export interface ContextConfig {
  maxTokens: number;
  cacheTtlSeconds: number;
  compressionEnabled: boolean;
  validationEnabled: boolean;
  taskTypes: Record<string, TaskTypeConfig>;
  priorityLevels: Record<string, PriorityLevel>;
  languageSupport: LanguageSupportConfig;
  qualityGates: QualityGateConfig;
  performanceTargets: Record<string, number>;
}

export interface TaskTypeConfig {
  priority: 'low' | 'medium' | 'high';
  requiredFiles: string[];
  contextFocus: string[];
}

export interface PriorityLevel {
  weight: number;
  description: string;
  examples: string[];
}

export interface LanguageSupportConfig {
  primaryLanguages: string[];
  indicLanguages: string[];
  scriptMapping: Record<string, string>;
}

export interface QualityGateConfig {
  contextValidation: Record<string, boolean>;
  thresholds: Record<string, number>;
}

// Error Types
export interface ContextError {
  type: 'validation' | 'assembly' | 'performance' | 'configuration';
  message: string;
  details?: any;
  timestamp: string;
}

// Utility Types
export type TaskType = 'translation' | 'ocr' | 'ui' | 'quality' | 'infrastructure' | 'backend';
export type QualityGateStatus = 'pass' | 'fail' | 'warning' | 'pending';
export type LanguageCode = 'hi' | 'ta' | 'te' | 'kn' | 'ml' | 'bn' | 'gu' | 'mr' | 'pa' | 'or' | 'as' | 'ur' | 'sa';

// Event Types
export interface ContextEvent {
  type: 'session_created' | 'validation_completed' | 'quality_check_passed' | 'performance_updated' | 'error_occurred';
  data: any;
  timestamp: string;
  sessionId?: string;
}

// React Hook Types
export interface UseContextAssemblyHook {
  session: ContextSession | null;
  loading: boolean;
  error: string | null;
  assemble: (request: ContextAssemblyRequest) => Promise<void>;
  clear: () => void;
}

export interface UseValidationHook {
  result: ValidationResult | null;
  loading: boolean;
  error: string | null;
  validate: (request: any) => Promise<void>;
  clear: () => void;
}

// Constants
export const INDIC_LANGUAGES = [
  'hi', 'ta', 'te', 'kn', 'ml', 'bn', 'gu', 'mr', 'pa', 'or', 'as', 'ur', 'sa'
] as const;

export const INDIC_SCRIPTS = {
  hi: 'Devanagari',
  ta: 'Tamil',
  te: 'Telugu',
  kn: 'Kannada',
  ml: 'Malayalam',
  bn: 'Bengali',
  gu: 'Gujarati',
  mr: 'Marathi',
  pa: 'Gurmukhi',
  or: 'Odia',
  as: 'Assamese',
  ur: 'Urdu',
  sa: 'Sanskrit'
} as const;

export const PERFORMANCE_TARGETS = {
  CONTEXT_ASSEMBLY_TIME: 50,
  TOKEN_UTILIZATION: 0.95,
  CACHE_HIT_RATE: 0.8,
  COMPRESSION_RATIO: 3.0,
  QUALITY_SCORE: 0.85,
  COMPLIANCE_SCORE: 0.95,
  PROCESSING_TIME: 30000,
  MEMORY_USAGE: 2048
} as const;
