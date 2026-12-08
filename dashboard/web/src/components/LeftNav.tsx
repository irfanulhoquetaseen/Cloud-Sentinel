import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { LayoutDashboard, Cpu, ShieldAlert, Activity, DollarSign, Network, Menu, Play, Settings } from 'lucide-react';
import { api } from '../api/client';
import type { HealthResponse } from '../api/types';
import { livePoll } from '../utils/live';

export const LeftNav: React.FC<{ health?: HealthResponse; onOpenDemo?: () => void; demoOpen: boolean }> = ({ health, onOpenDemo, demoOpen }) => {
  const [collapsed, setCollapsed] = useState(false);

  const { data: pendingCalls } = useQuery({ queryKey: ['tool-calls', 'pending'], queryFn: () => api.getToolCalls('pending'), refetchInterval: livePoll, enabled: !!health });
  const { data: pendingHeals } = useQuery({ queryKey: ['heal-proposals', 'pending'], queryFn: () => api.getHealProposals('pending'), refetchInterval: livePoll, enabled: !!health });

  const pendingCount = (pendingCalls?.items?.length || 0) + (pendingHeals?.items?.length || 0);
  const sections: { title: string; items: { to: string; label: string; icon: React.ReactNode; badge?: number }[] }[] = [
    {
      title: 'Operate',
      items: [
        { to: '/fleet', label: 'Fleet Overview', icon: <LayoutDashboard size={18} /> },
        { to: '/agents/beta', label: 'Agent Details', icon: <Cpu size={18} /> },
        { to: '/approvals', label: 'Approvals Inbox', icon: <ShieldAlert size={18} />, badge: pendingCount > 0 ? pendingCount : undefined },
        { to: '/incidents', label: 'Incidents Replay', icon: <Activity size={18} /> },
        { to: '/settings', label: 'Settings', icon: <Settings size={16} strokeWidth={1.5} /> },
      ],
    },
    {
      title: 'Analysis',
      items: [
        { to: '/cost', label: 'Cost & ROI', icon: <DollarSign size={18} /> },
        { to: '/graph', label: 'Fleet Graph', icon: <Network size={18} /> },
      ],
    },
  ];

  return (
    <nav role="navigation" aria-label="Main Navigation" className={`sb ${collapsed ? 'collapsed' : ''}`}>
      <div className="sb-brand">
        <span className="brand-symbol" aria-hidden="true" />
        <span className="wordmark sb-hide">CloudSentinel</span>
        <button type="button" className="corner-btn sb-hide" aria-label="Collapse sidebar" onClick={() => setCollapsed(true)}>
          <Menu size={16} />
        </button>
      </div>
      {collapsed && (
        <button type="button" className="corner-btn" aria-label="Expand sidebar" onClick={() => setCollapsed(false)} style={{ borderRadius: 'var(--radius-md)', alignSelf: 'center', marginBottom: 6 }}>
          <Menu size={16} />
        </button>
      )}

      {onOpenDemo && (
        <button type="button" className="btn" aria-label={collapsed ? 'Run the 3 AM demo' : undefined} aria-expanded={demoOpen} onClick={onOpenDemo} style={{ height: 44, borderRadius: 'var(--radius-md)', justifyContent: collapsed ? 'center' : 'flex-start' }}>
          <Play size={15} color="var(--color-accent)" fill="var(--color-accent)" />
          <span className="sb-hide" style={{ flex: 1, textAlign: 'left' }}>Run the 3 AM demo</span>
        </button>
      )}

      {sections.map((sec) => (
        <div key={sec.title} style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
          <div className="sb-section sb-hide">{sec.title}</div>
          {sec.items.map((it) => (
            <NavLink key={it.to} to={it.to} aria-label={collapsed ? it.label : undefined} title={collapsed ? it.label : undefined} className={({ isActive }) => `sb-item ${isActive ? 'active' : ''}`} style={{ justifyContent: collapsed ? 'center' : undefined }}>
              {it.icon}
              <span className="sb-hide" style={{ flex: 1 }}>{it.label}</span>
              {it.badge !== undefined && <span className="count-badge sb-hide">{it.badge}</span>}
            </NavLink>
          ))}
        </div>
      ))}

    </nav>
  );
};
