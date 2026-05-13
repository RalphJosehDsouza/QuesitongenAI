import { useState } from 'react';
import axios from 'axios';
import type { PaperAnalysis } from '@/types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

interface AnalyseParams {
  paper_text: string;
  subject: string;
  total_marks: number;
  duration_minutes: number;
}

export function useAnalyser() {
  const [analysis, setAnalysis] = useState<PaperAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function analyse(params: AnalyseParams) {
    setLoading(true);
    setError(null);
    try {
      const res = await axios.post(`${API_URL}/analyse`, params);
      setAnalysis(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'Analysis failed. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setLoading(false);
    }
  }

  async function analysePdf(file: File, params: AnalyseParams) {
    setLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('question_paper', file);
      formData.append('subject', params.subject);
      formData.append('total_marks', String(params.total_marks));
      formData.append('duration_minutes', String(params.duration_minutes));

      const res = await axios.post(`${API_URL}/analyse/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setAnalysis(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'PDF analysis failed. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setLoading(false);
    }
  }

  function clearAnalysis() {
    setAnalysis(null);
    setError(null);
  }

  return { analysis, loading, error, analyse, analysePdf, clearAnalysis };
}
