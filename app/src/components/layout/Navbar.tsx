import { useNavigate, useLocation } from 'react-router-dom';
import { BarChart3, GraduationCap, Home, Sparkles } from 'lucide-react';
import { useStore } from '@/store/useStore';

const NAV_LINKS = [
  { path: '/generate', label: 'GENERATE', icon: Sparkles, mode: 'teacher' as const, accent: 'yellow' },
  { path: '/analyse', label: 'ANALYSE', icon: BarChart3, mode: 'student' as const, accent: 'cyan' },
  { path: '/evaluate', label: 'EVALUATE', icon: GraduationCap, mode: 'student' as const, accent: 'cyan' },
];

export function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();
  const { userMode } = useStore();

  const modeLabel = userMode === 'teacher' ? 'TEACHER' : userMode === 'student' ? 'STUDENT' : '';
  const modeAccent = userMode === 'teacher' ? 'text-yellow' : 'text-cyan';

  return (
    <nav className="bg-ink px-6 py-3 border-b-[3px] border-ink sticky top-0 z-50">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        {/* Brand */}
        <button
          onClick={() => navigate('/')}
          className="flex items-center gap-2 text-bg hover:text-yellow transition-colors group"
        >
          <Home className="w-4 h-4 opacity-0 group-hover:opacity-100 transition-opacity" />
          <span className="font-display text-xl tracking-wide">
            QUESTIONFORGE<span className="text-yellow">AI</span>
          </span>
        </button>

        {/* Nav Links */}
        <div className="hidden md:flex items-center gap-1">
          {NAV_LINKS.map((link) => {
            const isActive = location.pathname === link.path;
            const Icon = link.icon;
            return (
              <button
                key={link.path}
                onClick={() => navigate(link.path)}
                className={`
                  flex items-center gap-2 px-4 py-2 font-mono text-xs tracking-wider transition-all duration-150
                  ${isActive
                    ? `bg-${link.accent} text-ink border-[2px] border-ink shadow-[2px_2px_0px_#F5F0E8]`
                    : 'text-bg/60 hover:text-bg border-[2px] border-transparent'
                  }
                `}
              >
                <Icon className="w-3.5 h-3.5" />
                {link.label}
              </button>
            );
          })}
        </div>

        {/* Mode Indicator */}
        <div className="flex items-center gap-3">
          {modeLabel && (
            <span className={`mono-label ${modeAccent} hidden sm:inline`}>
              // {modeLabel} MODE
            </span>
          )}
          {/* Mobile menu */}
          <div className="flex md:hidden items-center gap-1">
            {NAV_LINKS.map((link) => {
              const isActive = location.pathname === link.path;
              const Icon = link.icon;
              return (
                <button
                  key={link.path}
                  onClick={() => navigate(link.path)}
                  className={`p-2 transition-colors ${isActive ? 'text-yellow' : 'text-bg/50 hover:text-bg'}`}
                  title={link.label}
                >
                  <Icon className="w-4 h-4" />
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </nav>
  );
}
