import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { LandingPage } from '@/pages/LandingPage';
import { GeneratorPage } from '@/pages/GeneratorPage';
import { AnalyserPage } from '@/pages/AnalyserPage';
import { EvaluatorPage } from '@/pages/EvaluatorPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/generate" element={<GeneratorPage />} />
        <Route path="/analyse" element={<AnalyserPage />} />
        <Route path="/evaluate" element={<EvaluatorPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
