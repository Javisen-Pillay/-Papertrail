export interface DocumentResult {
  id: number;
  filename: string;
  category: string;
  confidence: number;
  extracted_text: string;
  word_count: number;
  model: string;
  probabilities: Record<string, number>;
  processing_time_seconds: number;
  created_at: string;
}

export interface ModelMetrics {
  id: string;
  model: string;
  evaluation_split: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  training_time_seconds: number;
}

export interface DashboardStats {
  total_documents: number;
  average_confidence: number;
  available_models: number;
  categories: Record<string, number>;
}
