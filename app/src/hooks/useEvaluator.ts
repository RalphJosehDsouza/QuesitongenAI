import { useState } from 'react';
import axios from 'axios';
import type { EvaluationResult, AnswerSubmission } from '@/types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

interface EvaluateParams {
  submissions: AnswerSubmission[];
}

export interface ParsedQuestion {
  question_number: number;
  question_text: string;
  marks: number;
  length_category: string;
  model_answer: string;
}

export interface ParsedPaper {
  paper_title: string;
  questions: ParsedQuestion[];
  source: 'llm' | 'regex';
  raw_text_preview: string;
}

export function useEvaluator() {
  const [result, setResult] = useState<EvaluationResult | null>(null);
  const [parsedPaper, setParsedPaper] = useState<ParsedPaper | null>(null);
  const [loading, setLoading] = useState(false);
  const [parsing, setParsing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function parsePdf(file: File): Promise<ParsedPaper> {
    setParsing(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('question_paper', file);

      const res = await axios.post(`${API_URL}/evaluate/parse-pdf`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setParsedPaper(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'Failed to parse PDF. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setParsing(false);
    }
  }

  async function evaluate(params: EvaluateParams) {
    setLoading(true);
    setError(null);
    try {
      // Hits the legacy /api/evaluate endpoint that accepts { submissions: [...] }
      const res = await axios.post(`${API_URL}/evaluate`, params);
      setResult(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'Evaluation failed. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setLoading(false);
    }
  }

  async function evaluatePdf(questionPaper: File, answerSheet: File) {
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('question_paper', questionPaper);
      formData.append('answer_sheet', answerSheet);

      const res = await axios.post(`${API_URL}/evaluate/paper/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'PDF evaluation failed. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setLoading(false);
    }
  }

  function clearResult() {
    setResult(null);
    setParsedPaper(null);
    setError(null);
  }

  return { result, parsedPaper, loading, parsing, error, parsePdf, evaluate, evaluatePdf, clearResult };
}
