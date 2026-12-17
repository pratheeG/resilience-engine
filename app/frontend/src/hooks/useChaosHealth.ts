import { useCallback, useEffect, useState } from 'react';
import { fetchActuatorHealth } from '../services/api';
import type { HealthStatus } from '../types';

export const POLL_INTERVAL_MS = 5000;

export function useChaosHealth() {
  const [health, setHealth] = useState<HealthStatus>({ status: 'CHECKING' });
  const [lastChecked, setLastChecked] = useState<Date | null>(null);
  const [uptime, setUptime] = useState<number>(0);
  const [checkCount, setCheckCount] = useState<number>(0);

  const checkHealth = useCallback(async () => {
    try {
      const data = await fetchActuatorHealth();
      setHealth(data);
      if (data.status === 'UP') {
        setUptime((u) => u + POLL_INTERVAL_MS / 1000);
      }
    } catch {
      setHealth({ status: 'DOWN' });
    } finally {
      setLastChecked(new Date());
      setCheckCount((c) => c + 1);
    }
  }, []);

  useEffect(() => {
    void checkHealth();
    const interval = setInterval(() => void checkHealth(), POLL_INTERVAL_MS);
    return () => clearInterval(interval);
  }, [checkHealth]);

  return { health, lastChecked, uptime, checkCount, checkHealth };
}
