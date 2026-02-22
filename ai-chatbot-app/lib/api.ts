const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface QueryRequest {
  query: string;
  grade: number;
  subject: string;
  language?: string;
  top_k?: number;
  session_id?: string;
  explanation_mode?: 'quick' | 'step_by_step' | 'example_based';
  difficulty_level?: 'beginner' | 'intermediate' | 'advanced';
}

export interface Citation {
  chapter: string;
  page: number;
  distance: number;
}

export interface RetrievedChunk {
  chunk_id: string;
  text: string;
  metadata: Record<string, unknown>;
  distance: number;
}

export interface QueryResponse {
  answer: string;
  grade: number;
  subject: string;
  language: string;
  confidence: number;
  citations: Citation[];
  retrieved_chunks: RetrievedChunk[];
  tokens_used?: number;
  model: string;
  suggested_clarification?: string;
  follow_up_question?: string;
}

export interface HealthResponse {
  status: string;
  vector_store_ready: boolean;
  llm_ready: boolean;
  total_documents: number;
}

export async function sendQuery(request: QueryRequest): Promise<QueryResponse> {
  const response = await fetch(`${API_BASE_URL}/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export async function checkHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`);
  
  if (!response.ok) {
    throw new Error(`Health check failed: ${response.status}`);
  }
  
  return response.json();
}

export async function getApiStatus(): Promise<{ status: string; endpoints: Record<string, string> }> {
  const response = await fetch(`${API_BASE_URL}/`);
  
  if (!response.ok) {
    throw new Error(`API status check failed: ${response.status}`);
  }
  
  return response.json();
}

// ========================
// Mindmap API
// ========================

export interface MindmapNode {
  id: string;
  label: string;
  is_central?: boolean;
}

export interface MindmapBranch {
  id: string;
  label: string;
  color: string;
  sub_branches: { id: string; label: string }[];
  x?: number;
  y?: number;
}

export interface MindmapResponse {
  success: boolean;
  mindmap: {
    central_node: MindmapNode;
    branches: MindmapBranch[];
    metadata?: Record<string, unknown>;
  };
  topic: string;
}

export interface MindmapRequest {
  topic?: string;
  session_id?: string;
  question?: string;
  answer?: string;
  grade?: number;
  language?: string;
  max_branches?: number;
  max_subbranches?: number;
}

export async function generateMindmap(request: MindmapRequest): Promise<MindmapResponse> {
  const response = await fetch(`${API_BASE_URL}/mindmap/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

// ========================
// Quiz/Test API
// ========================

export interface QuizQuestion {
  number: number;
  question: string;
  options: Record<string, string>;
}

export interface QuizGenerateRequest {
  session_id?: string;
  question?: string;
  answer?: string;
  grade?: number;
  language?: string;
  num_questions?: number;
}

export interface QuizGenerateResponse {
  quiz_id: string;
  session_id: string;
  questions: QuizQuestion[];
  source_question: string;
  grade: number;
  language: string;
  num_questions: number;
}

export async function generateQuiz(request: QuizGenerateRequest): Promise<QuizGenerateResponse> {
  const response = await fetch(`${API_BASE_URL}/quiz/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export interface QuizAnswerRequest {
  quiz_id: string;
  question_number: number;
  selected_option: string;
}

export interface QuizAnswerResponse {
  success: boolean;
  question_number: number;
  is_correct: boolean;
  message: string;
}

export async function submitQuizAnswer(request: QuizAnswerRequest): Promise<QuizAnswerResponse> {
  const response = await fetch(`${API_BASE_URL}/quiz/answer`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export interface QuizCompleteRequest {
  quiz_id: string;
}

export interface QuizResult {
  question_number: number;
  question: string;
  options: Record<string, string>;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
}

export interface QuizCompleteResponse {
  quiz_id: string;
  score: number;
  total_questions: number;
  correct_answers: number;
  results: QuizResult[];
  message: string;
}

export async function completeQuiz(request: QuizCompleteRequest): Promise<QuizCompleteResponse> {
  const response = await fetch(`${API_BASE_URL}/quiz/complete`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

// ========================
// Materials Upload API
// ========================

export interface MaterialsUploadRequest {
  grade?: number | string;
  subject?: string;
  language?: string;
  session_id?: string;
  material_type?: string;
}

export interface MaterialsUploadResponse {
  material_id: string;
  filename: string;
  chunks_created: number;
  status: string;
  message: string;
}

export async function uploadMaterial(
  file: File,
  request: MaterialsUploadRequest
): Promise<MaterialsUploadResponse> {
  const formData = new FormData();
  formData.append('file', file);
  
  Object.entries(request).forEach(([key, value]) => {
    if (value !== undefined) {
      formData.append(key, String(value));
    }
  });

  const response = await fetch(`${API_BASE_URL}/materials/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export interface Material {
  material_id: string;
  filename: string;
  chunks_created: number;
  grade: number;
  subject: string;
  language: string;
  material_type: string;
  session_id?: string;
}

export interface MaterialsListResponse {
  materials: Material[];
  total_count: number;
}

export async function listMaterials(sessionId?: string): Promise<MaterialsListResponse> {
  const url = sessionId 
    ? `${API_BASE_URL}/materials?session_id=${encodeURIComponent(sessionId)}`
    : `${API_BASE_URL}/materials`;
    
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(`Failed to list materials: ${response.status}`);
  }

  return response.json();
}
