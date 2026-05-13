import { useState } from 'react';
import axios from 'axios';
import type { GeneratedPaper, GeneratorFormData } from '@/types';
import { useStore } from '@/store/useStore';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export function useGenerator() {
  const [paper, setPaper] = useState<GeneratedPaper | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { setGeneratedPaper } = useStore();

  async function generate(data: GeneratorFormData) {
    setLoading(true);
    setError(null);
    try {
      const res = await axios.post(`${API_URL}/generate`, data);
      setPaper(res.data);
      // Persist to global store so Evaluator and Analyser can access it
      setGeneratedPaper(res.data);
      return res.data;
    } catch (e: any) {
      const msg = e.response?.data?.detail || 'Generation failed. Please try again.';
      setError(msg);
      throw new Error(msg);
    } finally {
      setLoading(false);
    }
  }

  function clearPaper() {
    setPaper(null);
    setGeneratedPaper(null);
    setError(null);
  }

  return { paper, loading, error, generate, clearPaper };
}
