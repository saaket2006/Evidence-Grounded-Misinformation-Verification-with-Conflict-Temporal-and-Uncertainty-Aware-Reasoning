import { useState, type ReactNode } from 'react';
import { NavLink } from 'react-router-dom';
import {
  BarChart3,
  BookOpen,
  Compass,
  History,
  Info,
  Menu,
  Scale,
  SearchCheck,
  X,
} from 'lucide-react';

const PRIMARY_NAV = [
  { to: '/', label: 'Overview', icon: Compass },
  { to: '/verify', label: 'Verify Content', icon: SearchCheck },
  { to: '/benchmarks', label: 'Benchmarks', icon: BarChart3 },
  { to: '/methodology', label: 'Methodology', icon: BookOpen },
  { to: '/history', label: 'Verification History', icon: History },
  { to: '/about', label: 'About & Limitations', icon: Info },
];

export function AppShell({ children }: { children: ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="app-shell">
      <a
        href="#main-content"
        style={{
          position: 'absolute',
          left: '-9999px',
          top: 'auto',
          width: '1px',
          height: '1px',
          overflow: 'hidden',
        }}
        onFocus={(e) => {
          e.currentTarget.style.left = '16px';
          e.currentTarget.style.top = '16px';
          e.currentTarget.style.width = 'auto';
          e.currentTarget.style.height = 'auto';
          e.currentTarget.style.padding = '8px 12px';
          e.currentTarget.style.background = 'var(--bg-surface)';
          e.currentTarget.style.zIndex = '100';
        }}
        onBlur={(e) => {
          e.currentTarget.style.left = '-9999px';
        }}
      >
        Skip to main content
      </a>

      {mobileOpen && (
        <div
          className="drawer-backdrop"
          aria-hidden="true"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside className={`app-sidebar ${mobileOpen ? 'open' : ''}`} aria-label="Primary navigation">
        <div className="brand-header">
          <div className="brand-mark" aria-hidden="true">
            <Scale size={18} strokeWidth={1.75} />
          </div>
          <div style={{ minWidth: 0 }}>
            <div className="brand-title">VeritasLab</div>
            <div className="brand-subtitle">Evidence-Grounded NLI</div>
          </div>
        </div>

        <nav>
          <div className="nav-section-label">Workspace</div>
          <ul className="nav-list">
            {PRIMARY_NAV.map((item) => {
              const Icon = item.icon;
              return (
                <li key={item.to}>
                  <NavLink
                    to={item.to}
                    end={item.to === '/'}
                    className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
                    onClick={() => setMobileOpen(false)}
                  >
                    <Icon size={17} strokeWidth={1.5} aria-hidden="true" />
                    <span>{item.label}</span>
                  </NavLink>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="sidebar-footer">
          <div style={{ fontWeight: 500, color: 'var(--text-secondary)', marginBottom: '4px' }}>
            FastAPI + React Integration
          </div>
          <div>Live textual claim verification connected via FastAPI (<code className="mono">/api</code>).</div>
        </div>
      </aside>

      <div className="app-main">
        <header className="mobile-topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)' }}>
            <Scale size={18} strokeWidth={1.75} aria-hidden="true" />
            <span style={{ fontWeight: 600, fontSize: 'var(--text-sm)' }}>VeritasLab</span>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={mobileOpen}
            onClick={() => setMobileOpen((v) => !v)}
            style={{ minHeight: '36px', padding: '6px 10px' }}
          >
            {mobileOpen ? <X size={18} aria-hidden="true" /> : <Menu size={18} aria-hidden="true" />}
          </button>
        </header>

        <main id="main-content" className="page-container">
          {children}
        </main>
      </div>
    </div>
  );
}
