import React from 'react';
import { POLL_INTERVAL_MS, useChaosHealth } from '../hooks/useChaosHealth';

const STATUS_STYLE = {
  UP: { color: '#10b981', label: '● SYSTEM OPERATIONAL' },
  DOWN: { color: '#ef4444', label: '● SERVICE DOWN' },
  CHECKING: { color: '#f59e0b', label: '◌ CHECKING...' },
} as const;

interface StatProps {
  label: string;
  value: string | number;
  color?: string;
  small?: boolean;
}

const StatItem: React.FC<StatProps> = ({ label, value, color, small }) => (
  <div className="chaos-stat">
    <span className="chaos-stat-label">{label}</span>
    <span
      className="chaos-stat-value"
      style={{ ...(color ? { color } : {}), ...(small ? { fontSize: '0.8rem' } : {}) }}
    >
      {value}
    </span>
  </div>
);

const ChaosStatus: React.FC = () => {
  const { health, lastChecked, uptime, checkCount, checkHealth } = useChaosHealth();
  const current = STATUS_STYLE[health.status];
  const mongo = health.components?.mongo?.status ?? (health.status === 'CHECKING' ? '...' : health.status);

  return (
    <div className="chaos-status-card">
      <div className="chaos-status-header">
        <span className="chaos-status-title">⚡ Chaos Status Monitor</span>
        <span className="chaos-status-badge" style={{ background: current.color }}>{current.label}</span>
      </div>
      <div className="chaos-status-grid">
        <StatItem label="MongoDB" value={mongo} color={mongo === 'UP' ? '#10b981' : current.color} />
        <StatItem label="Health Checks" value={checkCount} />
        <StatItem label="Uptime (s)" value={Math.round(uptime)} />
        <StatItem label="Last Polled" value={lastChecked ? lastChecked.toLocaleTimeString() : '—'} small />
      </div>
      <div className="chaos-status-footer">
        <span>Polls every {POLL_INTERVAL_MS / 1000}s via <code>/actuator/health</code></span>
        <button className="refresh-btn" onClick={() => void checkHealth()}>↺ Refresh</button>
      </div>
    </div>
  );
};

export default ChaosStatus;
