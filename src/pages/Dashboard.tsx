import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import api from '@/api/client'
import { useAuth } from '@/context/AuthContext'
import { RiskBadge } from '@/components/RiskBadge'
import {
  Users,
  AlertTriangle,
  TrendingUp,
  Activity,
  ArrowRight,
  Loader2,
} from 'lucide-react'

interface DashboardSummary {
  patients: { total: number; active: number; escalated: number; completed: number }
  risk_distribution: { low: number; medium: number; high: number; critical: number }
  avg_response_rate: number
}

interface RecentPatient {
  id: string
  full_name: string
  age: number
  surgery_type: string
  status: string
  risk_level: string
  response_rate: number
  current_day: number
}

export default function Dashboard() {
  const { user } = useAuth()

  const { data: summary, isLoading: summaryLoading } = useQuery<DashboardSummary>({
    queryKey: ['dashboard-summary'],
    queryFn: async () => {
      const { data } = await api.get('/reports/dashboard-summary')
      return data
    },
  })

  const { data: recentPatients, isLoading: patientsLoading } = useQuery<RecentPatient[]>({
    queryKey: ['recent-patients'],
    queryFn: async () => {
      const { data } = await api.get('/patients?limit=5')
      return data.data
    },
  })

  const stats = [
    {
      label: 'Total Patients',
      value: summary?.patients?.total ?? 0,
      icon: Users,
      color: 'text-blue-600',
      bg: 'bg-blue-50',
    },
    {
      label: 'Active Monitoring',
      value: summary?.patients?.active ?? 0,
      icon: Activity,
      color: 'text-ojas-600',
      bg: 'bg-ojas-50',
    },
    {
      label: 'Escalated',
      value: summary?.patients?.escalated ?? 0,
      icon: AlertTriangle,
      color: 'text-red-600',
      bg: 'bg-red-50',
    },
    {
      label: 'Avg Response Rate',
      value: `${summary?.avg_response_rate ?? 0}%`,
      icon: TrendingUp,
      color: 'text-green-600',
      bg: 'bg-green-50',
    },
  ]

  return (
    <div className="page-container animate-fade-in">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">
          Welcome back, {user?.full_name || 'Doctor'}
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat) => (
          <div key={stat.label} className="stat-card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.label}</p>
                {summaryLoading ? (
                  <Loader2 size={20} className="animate-spin text-gray-400 mt-1" />
                ) : (
                  <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
                )}
              </div>
              <div className={`w-11 h-11 rounded-xl ${stat.bg} flex items-center justify-center`}>
                <stat.icon size={20} className={stat.color} />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Risk Distribution + Recent Patients */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Risk Distribution */}
        <div className="card-ojas p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Risk Distribution</h2>
          {summaryLoading ? (
            <div className="flex justify-center py-8">
              <Loader2 size={24} className="animate-spin text-gray-400" />
            </div>
          ) : (
            <div className="space-y-4">
              {[
                { label: 'Low Risk', count: summary?.risk_distribution?.low ?? 0, color: 'bg-green-500', textColor: 'text-green-700' },
                { label: 'Medium Risk', count: summary?.risk_distribution?.medium ?? 0, color: 'bg-yellow-500', textColor: 'text-yellow-700' },
                { label: 'High Risk', count: summary?.risk_distribution?.high ?? 0, color: 'bg-orange-500', textColor: 'text-orange-700' },
                { label: 'Critical', count: summary?.risk_distribution?.critical ?? 0, color: 'bg-red-500', textColor: 'text-red-700' },
              ].map((item) => {
                const total = summary?.patients?.total || 1
                const pct = Math.round((item.count / total) * 100)
                return (
                  <div key={item.label}>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm text-gray-600">{item.label}</span>
                      <span className={`text-sm font-semibold ${item.textColor}`}>{item.count}</span>
                    </div>
                    <div className="w-full bg-gray-100 rounded-full h-2">
                      <div
                        className={`${item.color} h-2 rounded-full transition-all duration-500`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>

        {/* Recent Patients */}
        <div className="lg:col-span-2 card-ojas p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Recent Patients</h2>
            <Link
              to="/patients"
              className="text-sm text-ojas-600 hover:text-ojas-700 font-medium flex items-center gap-1"
            >
              View all <ArrowRight size={16} />
            </Link>
          </div>

          {patientsLoading ? (
            <div className="flex justify-center py-8">
              <Loader2 size={24} className="animate-spin text-gray-400" />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-100">
                    <th className="text-left text-xs font-medium text-gray-500 uppercase tracking-wider py-3 px-2">Patient</th>
                    <th className="text-left text-xs font-medium text-gray-500 uppercase tracking-wider py-3 px-2">Surgery</th>
                    <th className="text-left text-xs font-medium text-gray-500 uppercase tracking-wider py-3 px-2">Status</th>
                    <th className="text-left text-xs font-medium text-gray-500 uppercase tracking-wider py-3 px-2">Risk</th>
                    <th className="text-left text-xs font-medium text-gray-500 uppercase tracking-wider py-3 px-2">Day</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {recentPatients?.map((patient) => (
                    <tr key={patient.id} className="hover:bg-gray-50/50 transition-colors">
                      <td className="py-3 px-2">
                        <Link to={`/patients/${patient.id}`} className="flex items-center gap-3 group">
                          <div className="w-8 h-8 rounded-full bg-ojas-100 flex items-center justify-center">
                            <span className="text-xs font-semibold text-ojas-700">
                              {patient.full_name?.charAt(0)?.toUpperCase()}
                            </span>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-900 group-hover:text-ojas-700 transition-colors">
                              {patient.full_name}
                            </p>
                            <p className="text-xs text-gray-500">Age {patient.age}</p>
                          </div>
                        </Link>
                      </td>
                      <td className="py-3 px-2 text-sm text-gray-600">{patient.surgery_type}</td>
                      <td className="py-3 px-2">
                        <RiskBadge level={patient.status} />
                      </td>
                      <td className="py-3 px-2">
                        <RiskBadge level={patient.risk_level} />
                      </td>
                      <td className="py-3 px-2 text-sm text-gray-600">Day {patient.current_day}/14</td>
                    </tr>
                  ))}
                  {(!recentPatients || recentPatients.length === 0) && (
                    <tr>
                      <td colSpan={5} className="py-8 text-center text-sm text-gray-400">
                        No patients enrolled yet
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
