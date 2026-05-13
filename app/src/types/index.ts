export type ConceptualDifficulty = 'Easy' | 'Medium' | 'Hard';
export type BloomLevel = 'Remember' | 'Understand' | 'Apply' | 'Analyze' | 'Evaluate' | 'Create';
export type LengthCategory = 'Short' | 'Medium' | 'Long';
export type QuestionType = 'mcq' | 'short' | 'long' | 'descriptive';
export type UserMode = 'teacher' | 'student' | null;

export interface DifficultyTag {
  conceptual: ConceptualDifficulty;
  bloom_level: BloomLevel;
  length_category: LengthCategory;
  estimated_time_minutes: number;
}

export interface Question {
  question_number: number;
  question_text: string;
  question_type: QuestionType;
  marks: number;
  difficulty: DifficultyTag;
  model_answer: string;
  key_concepts: string[];
  length_category?: LengthCategory;
}

export interface PaperAnalytics {
  bloom_distribution: Record<BloomLevel, number>;
  difficulty_distribution: Record<ConceptualDifficulty, number>;
  length_distribution: Record<LengthCategory, number>;
  total_estimated_time: number;
  avg_difficulty_score: number;
}

export interface GeneratedPaper {
  paper_title: string;
  subject: string;
  total_marks: number;
  duration_minutes: number;
  questions: Question[];
  analytics: PaperAnalytics;
}

export interface DifficultyRatio {
  easy: number;
  medium: number;
  hard: number;
}

export interface GeneratorFormData {
  subject: string;
  topics: string[];
  total_marks: number;
  exam_duration_minutes: number;
  question_types: QuestionType[];
  difficulty_ratio: DifficultyRatio;
  num_questions: number;
  grade_level: string;
}

export interface QuestionInsight {
  question_number: number;
  detected_text: string;
  conceptual_difficulty: ConceptualDifficulty;
  bloom_level: BloomLevel;
  length_category: LengthCategory;
  marks: number;
  estimated_time_minutes: number;
  mismatch_warnings: string[];
}

export interface PaperAnalysis {
  overall_difficulty: string;
  bloom_distribution: Record<BloomLevel, number>;
  length_distribution: Record<LengthCategory, number>;
  time_vs_marks_mismatch: boolean;
  student_readiness_report: string;
  question_insights: QuestionInsight[];
  recommendations: string[];
}

export interface AnswerFeedback {
  question_number: number;
  marks_awarded: number;
  max_marks: number;
  percentage: number;
  missing_concepts: string[];
  feedback: string;
  length_warning: string | null;
  improvement_tips: string;
}

export interface EvaluationResult {
  total_marks_awarded: number;
  total_max_marks: number;
  overall_percentage: number;
  performance_level: string;
  feedbacks: AnswerFeedback[];
  summary: string;
}

export interface AnswerSubmission {
  question_number: number;
  question_text: string;
  marks: number;
  length_category: LengthCategory;
  model_answer: string;
  student_answer: string;
}
