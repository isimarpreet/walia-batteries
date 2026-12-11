'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '../context/AuthContext';

/**
 * Renders children only for the wanted auth state.
 * requireAuth=true  -> signed-in pages (redirects to /login otherwise)
 * requireAuth=false -> the login page (redirects to / when already signed in)
 */
export default function AuthGate({ children, requireAuth = true }) {
  const router = useRouter();
  const { isAuthenticated, loading } = useAuth();
  const allowed = requireAuth ? isAuthenticated : !isAuthenticated;

  useEffect(() => {
    if (!loading && !allowed) {
      router.replace(requireAuth ? '/login' : '/');
    }
  }, [allowed, loading, requireAuth, router]);

  if (loading) {
    return (
      <div className="w-full h-screen flex items-center justify-center">
        <p className="text-gray-500 text-sm">Loading...</p>
      </div>
    );
  }

  return allowed ? children : null;
}
