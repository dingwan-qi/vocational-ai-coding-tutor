import { useEffect } from 'react';
import AppRouter from '@/router';
import { useAuthStore } from '@/stores/authStore';

export default function App() {
  const initialize = useAuthStore((s) => s.initialize);

  useEffect(() => {
    initialize();
  }, [initialize]);

  return <AppRouter />;
}
