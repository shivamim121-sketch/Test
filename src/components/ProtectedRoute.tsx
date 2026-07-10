import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { LoadingScreen } from './LoadingScreen'

export function ProtectedRoute() {
  const { isLoggedIn, loading } = useAuth()

  if (loading) return <LoadingScreen />
  if (!isLoggedIn) return <Navigate to="/login" replace />

  return <Outlet />
}
