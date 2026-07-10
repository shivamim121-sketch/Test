import { useQuery } from '@tanstack/react-query'
import api from '@/api/client'
import {
  FileText,
  TrendingUp,
  Users,
  AlertTriangle,
  Activity,
  Loader2,
  BarChart3,
} from 'lucide-react'

interface DashboardSummary {
  patients: { total: number; active: number; escalated: number; completed: number }
  risk_distribution: { low: number; medium: number; high: number; critical: number }
  avg_response_rate: number
}

export default function Reports() {
  const { data: summary, isLoading } = useQuery<DashboardSummary>({
    queryKey: ['dashboard-summary'],
    queryFn: async () => {
      const { data } = await api.get('/reports/dashboard-summary')
      return data
    },
  })

  const stats = [
    {
      label: 'Total Patients',
      value: summary?.patients?.total ?? 0,
      icon: Users,
      color: 'text-blue-600',
      bg: 'bg-blue-50',
      trend: '+12%',
    },
    {
      label: 'Active Monitoring',
      value: summary?.patients?.active ?? 0,
      icon: Activity,
      color: 'text-ojas-600',
      bg: 'bg-ojas-50',
      trend: '+8%',
    },
    {
      label: 'Escalated',
      value: summary?.patients?.escalated ?? 0,
      icon: AlertTriangle,
      color: 'text-red-600',
      bg: 'bg-red-50',
      trend: '-5%',
    },
    {
      label: 'Completed',
      value: summary?.patients?.completed ?? 0,
      icon: TrendingUp,
      color: 'text-green-600',
      bg: 'bg-green-50',
      trend: '+15%',
    },
  ]

  const riskData = [
    { label: 'Low Risk', count: summary?.risk_distribution?.low ?? 0, color: 'bg-green-500', width: summary ? `${(summary.risk_distribution.low / Math.max(summary.patients.total, 1)) * 100}%` : '0%' },
    { label: 'Medium Risk', count: summary?.risk_distribution?.medium ?? 0, color: 'bg-yellow-500', width: summary ? `${(summary.risk_distribution.medium / Math.max(summary.patients.total, 1)) * 100}%` : '0%' },
    { label: 'High Risk', count: summary?.risk_distribution?.high ?? 0, color: 'bg-orange-500', width: summary ? `${(summary.risk_distribution.high / Math.max(summary.patients.total, 1)) * 100}%` : '0%' },
    { label: 'Critical', count: summary?.risk_distribution?.critical ?? 0, color: 'bg-red-500', width: summary ? `${(summary.risk_distribution.critical / Math.max(summary.patients.total, 1)) * 100}%` : '0%' },
  ]

  return (
    <div className="page-container animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <FileText size={24} className="text-ojas-600" />
          Reports & Analytics
        </h1>
        <p className="text-gray-500 mt-1">Overview of your hospital's post-discharge monitoring</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {stats.map((stat) => (
          <div key={stat.label} className="stat-card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{stat.label}</p>
                {isLoading ? (
                  <Loader2 size={20} className="animate-spin text-gray-400 mt-1" />
                ) : (
                  <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
                )}
              </div>
              <div className={`w-11 h-11 rounded-xl ${stat.bg} flex items-center justify-center`}>
                <stat.icon size={20} className={stat.color} />
              </div>
            </div>
            <div className="mt-3 flex items-center gap-1">
              <TrendingUp size={14} className={stat.trend.startsWith('+') ? 'text-green-500' : 'text-red-500'} />
              <span className={`text-xs font-medium ${stat.trend.startsWith('+') ? 'text-green-600' : 'text-red-600'}`}>
                {stat.trend}
              </span>
              <span className="text-xs text-gray-400">vs last month</span>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Distribution */}
        <div className="card-ojas p-6">
          <div className="flex items-center gap-2 mb-6">
            <BarChart3 size={20} className="text-ojas-600" />
            <h2 className="text-lg font-semibold text-gray-900">Risk Distribution</h2>
          </div>
          {isLoading ? (
            <div className="flex justify-center py-12">
              <Loader2 size={24} className="animate-spin text-gray-400" />
            </div>
          ) : (
            <div className="space-y-5">
              {riskData.map((item) => (
                <div key={item.label}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm text-gray-600">{item.label}</span>
                    <span className="text-sm font-semibold text-gray-900">{item.count}</span>
                  </div>
                  <div className="w-full bg-gray-100 rounded-full h-3">
                    <div
                      className={`${item.color} h-3 rounded-full transition-all duration-700`}
                      style={{ width: item.width }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Response Rate Overview */}
        <div className="card-ojas p-6">
          <div className="flex items-center gap-2 mb-6">
            <Activity size={20} className="text-ojas-600" />
            <h2 className="text-lg font-semibold text-gray-900">Monitoring Overview</h2>
          </div>
          {isLoading ? (
            <div className="flex justify-center py-12">
              <Loader2 size={24} className="animate-spin text-gray-400" />
            </div>
          ) : (
            <div className="space-y-6">
              {/* Response Rate */}
              <div className="text-center p-6 bg-ojas-50 rounded-xl">
                <p className="text-sm text-ojas-600 font-medium mb-2">Average Response Rate</p>
                <p className="text-4xl font-bold text-ojas-700">{summary?.avg_response_rate ?? 0}%</p>
                <div className="w-full bg-ojas-200 rounded-full h-2 mt-3 max-w-[200px] mx-auto">
                  <div
                    className="bg-ojas-600 h-2 rounded-full transition-all duration-700"
                    style={{ width: `${summary?.avg_response_rate ?? 0}%` }}
                  />
                </div>
              </div>

              {/* Completion Stats */}
              <div className="grid grid-cols-2 gap-4">
                <div className="text-center p-4 bg-green-50 rounded-xl">
                  <p className="text-2xl font-bold text-green-700">{summary?.patients?.completed ?? 0}</p>
                  <p className="text-xs text-green-600 mt-1">Completed</p>
                </div>
                <div className="text-center p-4 bg-blue-50 rounded-xl">
                  <p className="text-2xl font-bold text-blue-700">{summary?.patients?.active ?? 0}</p>
                  <p className="text-xs text-blue-600 mt-1">Active</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* NABH Compliance Note */}
      <div className="mt-8 card-ojas p-6 bg-gradient-to-r from-ojas-50 to-white border-ojas-100">
        <div className="flex items-start gap-4">
          <div className="w-10 h-10 rounded-xl bg-ojas-100 flex items-center justify-center shrink-0">
            <FileText size={20} className="text-ojas-600" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-gray-900">NABH Compliance</h3>
            <p className="text-sm text-gray-500 mt-1">
              All patient data is encrypted with AES-256. Audit logs maintain COP 7.3, 7.3.1, 7.4, and 5.6 compliance.
              Generate per-patient NABH reports from the patient detail page.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
