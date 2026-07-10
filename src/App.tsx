import { Routes, Route, Navigate } from 'react-router-dom'
import { Suspense, lazy } from 'react'
import { useAuth } from '@/context/AuthContext'
import { Layout } from '@/components/layout/Layout'
import { LoadingScreen } from '@/components/LoadingScreen'
import { ProtectedRoute } from '@/components/ProtectedRoute'

// Lazy load pages for code splitting
const Login = lazy(() => import('@/pages/Login'))
const Dashboard = lazy(() => import('@/pages/Dashboard'))
const PatientList = lazy(() => import('@/pages/PatientList'))
const PatientDetail = lazy(() => import('@/pages/PatientDetail'))
const Enrollment = lazy(() => import('@/pages/Enrollment'))
const Escalations = lazy(() => import('@/pages/Escalations'))
const Reports = lazy(() => import('@/pages/Reports'))
const AcceptInvite = lazy(() => import('@/pages/AcceptInvite'))
const Hospitals = lazy(() => import('@/pages/SuperAdmin/Hospitals'))
const AuditLogs = lazy(() => import('@/pages/SuperAdmin/AuditLogs'))

function App() {
  const { isLoggedIn, loading } = useAuth()

  if (loading) {
    return <LoadingScreen />
  }

  return (
    <Suspense fallback={<LoadingScreen />}>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={!isLoggedIn ? <Login /> : <Navigate to="/dashboard" replace />} />
        <Route path="/accept-invite" element={<AcceptInvite />} />
        
        {/* Protected routes */}
        <Route element={<ProtectedRoute />}>
          <Route element={<Layout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/patients" element={<PatientList />} />
            <Route path="/patients/:id" element={<PatientDetail />} />
            <Route path="/enrollment" element={<Enrollment />} />
            <Route path="/escalations" element={<Escalations />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/superadmin/hospitals" element={<Hospitals />} />
            <Route path="/superadmin/audit-logs" element={<AuditLogs />} />
          </Route>
        </Route>
        
        {/* Fallback */}
        <Route path="*" element={<Navigate to={isLoggedIn ? "/dashboard" : "/login"} replace />} />
      </Routes>
    </Suspense>
  )
}

export default App
