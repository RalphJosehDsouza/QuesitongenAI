import { create } from 'zustand';
import type { 
  GeneratedPaper, 
  PaperAnalysis, 
  EvaluationResult, 
  UserMode,
  GeneratorFormData 
} from '@/types';

interface AppState {
  // User Mode
  userMode: UserMode;
  setUserMode: (mode: UserMode) => void;
  
  // Generator State
  generatedPaper: GeneratedPaper | null;
  setGeneratedPaper: (paper: GeneratedPaper | null) => void;
  generatorFormData: GeneratorFormData | null;
  setGeneratorFormData: (data: GeneratorFormData | null) => void;
  
  // Analyser State
  analysisResult: PaperAnalysis | null;
  setAnalysisResult: (result: PaperAnalysis | null) => void;
  paperInputText: string;
  setPaperInputText: (text: string) => void;
  
  // Evaluator State
  evaluationResult: EvaluationResult | null;
  setEvaluationResult: (result: EvaluationResult | null) => void;
  
  // Loading States
  isGenerating: boolean;
  setIsGenerating: (loading: boolean) => void;
  isAnalysing: boolean;
  setIsAnalysing: (loading: boolean) => void;
  isEvaluating: boolean;
  setIsEvaluating: (loading: boolean) => void;
  
  // Reset
  resetStore: () => void;
}

const initialState = {
  userMode: null as UserMode,
  generatedPaper: null as GeneratedPaper | null,
  generatorFormData: null as GeneratorFormData | null,
  analysisResult: null as PaperAnalysis | null,
  paperInputText: '',
  evaluationResult: null as EvaluationResult | null,
  isGenerating: false,
  isAnalysing: false,
  isEvaluating: false,
};

export const useStore = create<AppState>((set) => ({
  ...initialState,
  
  setUserMode: (mode) => set({ userMode: mode }),
  
  setGeneratedPaper: (paper) => set({ generatedPaper: paper }),
  setGeneratorFormData: (data) => set({ generatorFormData: data }),
  
  setAnalysisResult: (result) => set({ analysisResult: result }),
  setPaperInputText: (text) => set({ paperInputText: text }),
  
  setEvaluationResult: (result) => set({ evaluationResult: result }),
  
  setIsGenerating: (loading) => set({ isGenerating: loading }),
  setIsAnalysing: (loading) => set({ isAnalysing: loading }),
  setIsEvaluating: (loading) => set({ isEvaluating: loading }),
  
  resetStore: () => set(initialState),
}));
