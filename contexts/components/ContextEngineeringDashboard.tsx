import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle
} from '@/components/ui/card';
import {
  Button,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue
} from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  Loader2,
  CheckCircle,
  XCircle,
  AlertTriangle,
  FileText,
  Zap,
  Globe,
  TrendingUp
} from 'lucide-react';

import {
  ContextEngineeringClient,
  useContextAssembly,
  useValidation,
  usePerformanceReport,
  useLanguageDetection,
  QualityGate,
  PerformanceMetric,
  LanguageContext,
  TaskType
} from '../client';

interface ContextEngineeringDashboardProps {
  client: ContextEngineeringClient;
}

export const ContextEngineeringDashboard: React.FC<ContextEngineeringDashboardProps> = ({
  client
}) => {
  const [taskType, setTaskType] = useState<TaskType>('translation');
  const [files, setFiles] = useState<string[]>([]);
  const [currentFile, setCurrentFile] = useState('');
  const [customInstructions, setCustomInstructions] = useState('');

  // Hooks for different operations
  const contextAssembly = useContextAssembly(client);
  const validation = useValidation(client);
  const performance = usePerformanceReport(client);
  const languageDetection = useLanguageDetection(client);

  // Quality gates and metrics from current session
  const [qualityGates, setQualityGates] = useState<QualityGate[]>([]);
  const [performanceMetrics, setPerformanceMetrics] = useState<PerformanceMetric[]>([]);

  // Language contexts for current session
  const [languageContexts, setLanguageContexts] = useState<LanguageContext[]>([]);

  useEffect(() => {
    // Load performance report on mount
    performance.generate({ periodDays: 7 });
  }, []);

  useEffect(() => {
    // Update quality gates and metrics when session changes
    if (contextAssembly.session) {
      setQualityGates(contextAssembly.session.qualityGates || []);
      setPerformanceMetrics(contextAssembly.session.performanceMetrics || []);

      // Set language contexts based on task type
      if (taskType === 'translation') {
        setLanguageContexts([
          {
            lang: 'hi',
            fonts: ['Noto Sans Devanagari', 'Mangal'],
            shapingEngine: 'harfbuzz',
            glossaryPath: 'data/ncert_glossary.json'
          },
          {
            lang: 'ta',
            fonts: ['Noto Sans Tamil'],
            shapingEngine: 'harfbuzz',
            glossaryPath: 'data/ncert_glossary.json'
          }
        ]);
      }
    }
  }, [contextAssembly.session, taskType]);

  const handleAssembleContext = async () => {
    const requestFiles = files.length > 0 ? files : undefined;

    await contextAssembly.assemble({
      taskType,
      files: requestFiles,
      customInstructions: customInstructions || undefined,
      validate: true
    });
  };

  const handleValidateFiles = async () => {
    if (files.length === 0) return;

    await validation.validate({
      files,
      checkCompliance: true,
      checkPerformance: true
    });
  };

  const handleLanguageDetection = async () => {
    if (!customInstructions) return;

    await languageDetection.detect(customInstructions);
  };

  const addFile = () => {
    if (currentFile && !files.includes(currentFile)) {
      setFiles([...files, currentFile]);
      setCurrentFile('');
    }
  };

  const removeFile = (file: string) => {
    setFiles(files.filter(f => f !== file));
  };

  const getQualityGateIcon = (gate: QualityGate) => {
    if (gate.pass) return <CheckCircle className="h-4 w-4 text-green-500" />;
    return <XCircle className="h-4 w-4 text-red-500" />;
  };

  const getPerformanceStatusColor = (metric: PerformanceMetric) => {
    if (!metric.observed) return 'gray';
    const target = parseFloat(metric.target.toString());
    const observed = parseFloat(metric.observed.toString());
    const diff = Math.abs(target - observed) / target;

    if (diff <= 0.05) return 'green';
    if (diff <= 0.15) return 'yellow';
    return 'red';
  };

  return (
    <div className="w-full max-w-6xl mx-auto p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Context Engineering Dashboard</h1>
        <Badge variant="outline" className="flex items-center gap-2">
          <Zap className="h-4 w-4" />
          Educational AI Assistant
        </Badge>
      </div>

      <Tabs defaultValue="assembly" className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="assembly">Context Assembly</TabsTrigger>
          <TabsTrigger value="validation">Validation</TabsTrigger>
          <TabsTrigger value="performance">Performance</TabsTrigger>
          <TabsTrigger value="languages">Languages</TabsTrigger>
        </TabsList>

        <TabsContent value="assembly" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5" />
                Context Assembly
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium">Task Type</label>
                  <Select value={taskType} onValueChange={(value: TaskType) => setTaskType(value)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="translation">Translation</SelectItem>
                      <SelectItem value="ocr">OCR Processing</SelectItem>
                      <SelectItem value="ui">UI Development</SelectItem>
                      <SelectItem value="quality">Quality Assurance</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Add File Path</label>
                  <div className="flex gap-2">
                    <Input
                      value={currentFile}
                      onChange={(e) => setCurrentFile(e.target.value)}
                      placeholder="@backend/services/translation_service.py"
                      onKeyPress={(e) => e.key === 'Enter' && addFile()}
                    />
                    <Button onClick={addFile} size="sm">Add</Button>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Custom Instructions</label>
                <Textarea
                  value={customInstructions}
                  onChange={(e) => setCustomInstructions(e.target.value)}
                  placeholder="Additional context or specific requirements..."
                  rows={3}
                />
              </div>

              {files.length > 0 && (
                <div className="space-y-2">
                  <label className="text-sm font-medium">Selected Files</label>
                  <div className="flex flex-wrap gap-2">
                    {files.map((file) => (
                      <Badge key={file} variant="secondary" className="flex items-center gap-1">
                        {file}
                        <button
                          onClick={() => removeFile(file)}
                          className="ml-1 text-xs hover:text-red-500"
                        >
                          ×
                        </button>
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex gap-2">
                <Button
                  onClick={handleAssembleContext}
                  disabled={contextAssembly.loading}
                  className="flex items-center gap-2"
                >
                  {contextAssembly.loading && <Loader2 className="h-4 w-4 animate-spin" />}
                  Assemble Context
                </Button>

                <Button
                  variant="outline"
                  onClick={handleValidateFiles}
                  disabled={validation.loading || files.length === 0}
                  className="flex items-center gap-2"
                >
                  {validation.loading && <Loader2 className="h-4 w-4 animate-spin" />}
                  Validate Files
                </Button>
              </div>

              {contextAssembly.error && (
                <Alert variant="destructive">
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription>{contextAssembly.error}</AlertDescription>
                </Alert>
              )}

              {contextAssembly.session && (
                <Card className="border-green-200 bg-green-50">
                  <CardContent className="pt-4">
                    <div className="flex items-center gap-2 text-green-700">
                      <CheckCircle className="h-5 w-5" />
                      <span className="font-medium">Context Assembled Successfully</span>
                    </div>
                    <div className="mt-2 text-sm text-green-600">
                      Session ID: {contextAssembly.session.sessionId}
                    </div>
                  </CardContent>
                </Card>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="validation" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CheckCircle className="h-5 w-5" />
                Quality Gates
              </CardTitle>
            </CardHeader>
            <CardContent>
              {qualityGates.length === 0 ? (
                <p className="text-muted-foreground">No quality gates to display</p>
              ) : (
                <div className="space-y-3">
                  {qualityGates.map((gate, index) => (
                    <div key={index} className="flex items-center justify-between p-3 border rounded">
                      <div className="flex items-center gap-3">
                        {getQualityGateIcon(gate)}
                        <div>
                          <div className="font-medium">{gate.description}</div>
                          {gate.notes && (
                            <div className="text-sm text-muted-foreground">{gate.notes}</div>
                          )}
                        </div>
                      </div>
                      <Badge variant={gate.required ? "default" : "secondary"}>
                        {gate.required ? "Required" : "Optional"}
                      </Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5" />
                Performance Metrics
              </CardTitle>
            </CardHeader>
            <CardContent>
              {performanceMetrics.length === 0 ? (
                <p className="text-muted-foreground">No performance metrics to display</p>
              ) : (
                <div className="space-y-3">
                  {performanceMetrics.map((metric, index) => (
                    <div key={index} className="flex items-center justify-between p-3 border rounded">
                      <div>
                        <div className="font-medium">{metric.name}</div>
                        <div className="text-sm text-muted-foreground">
                          Target: {metric.target}
                          {metric.observed && ` | Observed: ${metric.observed}`}
                        </div>
                      </div>
                      <div className={`w-3 h-3 rounded-full bg-${getPerformanceStatusColor(metric)}-500`} />
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="performance" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5" />
                Performance Report
              </CardTitle>
            </CardHeader>
            <CardContent>
              {performance.loading ? (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="h-8 w-8 animate-spin" />
                  <span className="ml-2">Generating report...</span>
                </div>
              ) : performance.report ? (
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="text-center p-4 border rounded">
                      <div className="text-2xl font-bold text-blue-600">
                        {performance.report.metrics.totalInteractions}
                      </div>
                      <div className="text-sm text-muted-foreground">Total Interactions</div>
                    </div>
                    <div className="text-center p-4 border rounded">
                      <div className="text-2xl font-bold text-green-600">
                        {(performance.report.metrics.averageQualityScore * 100).toFixed(1)}%
                      </div>
                      <div className="text-sm text-muted-foreground">Average Quality</div>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <h4 className="font-medium">Recommendations</h4>
                    <ul className="list-disc list-inside text-sm space-y-1">
                      {performance.report.recommendations.map((rec, index) => (
                        <li key={index}>{rec}</li>
                      ))}
                    </ul>
                  </div>

                  {performance.report.alerts.length > 0 && (
                    <div className="space-y-2">
                      <h4 className="font-medium text-red-600">Alerts</h4>
                      <ul className="list-disc list-inside text-sm space-y-1 text-red-600">
                        {performance.report.alerts.map((alert, index) => (
                          <li key={index}>{alert}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-muted-foreground">No performance data available</p>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="languages" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Globe className="h-5 w-5" />
                Language Contexts
              </CardTitle>
            </CardHeader>
            <CardContent>
              {languageContexts.length === 0 ? (
                <p className="text-muted-foreground">No language contexts configured</p>
              ) : (
                <div className="space-y-3">
                  {languageContexts.map((context, index) => (
                    <div key={index} className="p-4 border rounded">
                      <div className="flex items-center justify-between mb-2">
                        <div className="font-medium">{context.lang.toUpperCase()}</div>
                        <Badge variant="outline">{context.shapingEngine}</Badge>
                      </div>
                      <div className="text-sm text-muted-foreground space-y-1">
                        <div>Fonts: {context.fonts.join(', ')}</div>
                        <div>Glossary: {context.glossaryPath}</div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Language Detection</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <Button
                onClick={handleLanguageDetection}
                disabled={languageDetection.loading || !customInstructions}
                className="flex items-center gap-2"
              >
                {languageDetection.loading && <Loader2 className="h-4 w-4 animate-spin" />}
                Detect Language
              </Button>

              {languageDetection.result && (
                <div className="p-4 border rounded bg-blue-50">
                  <div className="font-medium text-blue-900">
                    Detected: {languageDetection.result.language.toUpperCase()}
                  </div>
                  <div className="text-sm text-blue-700">
                    Confidence: {(languageDetection.result.confidence * 100).toFixed(1)}%
                  </div>
                  <div className="text-sm text-blue-700">
                    Script: {languageDetection.result.script}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default ContextEngineeringDashboard;
