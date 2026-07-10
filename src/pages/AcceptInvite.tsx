import { useState } from 'react'
import { useSearchParams, useNavigate } from 'react-router-dom'
import { useMutation, useQuery } from '@tanstack/react-query'
import api from '@/api/client'
import { useAuth } from '@/context/AuthContext'
import { toast } from 'sonner'
import {
  UserPlus,
  Eye,
  EyeOff,
  Loader2,
  CheckCircle,
  AlertCircle,
} from 'lucide-react'

export default function AcceptInvite() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { login } = useAuth()
  const token = searchParams.get('token') || ''

  const [fullName, setFullName] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [errors, setErrors] = useState<Record<string, string>>({})

  const { data: inviteData, isLoading: verifying } = useQuery({
    queryKey: ['verify-invite', token],
    queryFn: async () => {
      const { data } = await api.post('/auth/verify-invite', { token })
      return data
    },
    enabled: !!token,
    retry: false,
  })

  const acceptMutation = useMutation({
    mutationFn: async () => {
      const { data } = await api.post('/auth/accept-invite', {
        token,
        full_name: fullName,
        password,
      })
      return data
    },
    onSuccess: (data) => {
      login(data)
      toast.success('Account created! Welcome to Ojas.')
      navigate('/dashboard')
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.detail || 'Failed to create account')
    },
  })

  const validate = () => {
    const newErrors: Record<string, string> = {}
    if (fullName.length < 2) newErrors.fullName = 'Name must be at least 2 characters'
    if (password.length < 8) newErrors.password = 'Password must be at least 8 characters'
    if (!/[A-Z]/.test(password)) newErrors.password = 'Password must contain an uppercase letter'
    if (!/[a-z]/.test(password)) newErrors.password = 'Password must contain a lowercase letter'
    if (!/[0-9]/.test(password)) newErrors.password = 'Password must contain a digit'
    if (password !== confirmPassword) newErrors.confirmPassword = 'Passwords do not match'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (validate()) acceptMutation.mutate()
  }

  if (!token) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="text-center">
          <AlertCircle size={48} className="mx-auto text-red-400 mb-4" />
          <h2 className="text-lg font-medium text-gray-900">Invalid Invite Link</h2>
          <p className="text-gray-500 mt-1">No invite token found in the URL.</p>
        </div>
      </div>
    )
  }

  if (verifying) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <Loader2 size={32} className="animate-spin text-ojas-500" />
      </div>
    )
  }

  if (!inviteData?.valid) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="text-center">
          <AlertCircle size={48} className="mx-auto text-red-400 mb-4" />
          <h2 className="text-lg font-medium text-gray-900">Invalid or Expired Invite</h2>
          <p className="text-gray-500 mt-1">This invite link is no longer valid.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-ojas-50 via-white to-ojas-50 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-16 h-16 bg-gradient-to-br from-ojas-500 to-ojas-700 rounded-2xl flex items-center justify-center mx-auto mb-4 shadow-xl shadow-ojas-200">
            <UserPlus size={28} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Join Ojas</h1>
          <p className="text-gray-500 mt-1">
            Create your account for <span className="font-medium text-ojas-700">{inviteData?.email}</span>
          </p>
          <p className="text-sm text-gray-400 mt-1">Role: {inviteData?.role?.replace('_', ' ')}</p>
        </div>

        <div className="bg-white rounded-2xl shadow-xl shadow-gray-200/50 border border-gray-100 p-8">
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className={errors.fullName ? 'input-ojas-error' : 'input-ojas'}
                placeholder="Your full name"
              />
              {errors.fullName && <p className="text-xs text-red-500 mt-1">{errors.fullName}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Password *</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className={`${errors.password ? 'input-ojas-error' : 'input-ojas'} pr-10`}
                  placeholder="Min 8 chars, upper, lower, digit"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                >
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
              {errors.password && <p className="text-xs text-red-500 mt-1">{errors.password}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Confirm Password *</label>
              <input
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className={errors.confirmPassword ? 'input-ojas-error' : 'input-ojas'}
                placeholder="Repeat password"
              />
              {errors.confirmPassword && <p className="text-xs text-red-500 mt-1">{errors.confirmPassword}</p>}
            </div>

            <button
              type="submit"
              disabled={acceptMutation.isPending}
              className="w-full btn-primary py-3 disabled:opacity-60"
            >
              {acceptMutation.isPending ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <>
                  <CheckCircle size={18} />
                  Create Account
                </>
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
