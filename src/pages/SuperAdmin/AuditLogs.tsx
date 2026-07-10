import { useQuery } from '@tanstack/react-query'
import api from '@/api/client'
import {
  Shield,
  Loader2,
  Clock,
  CheckCircle,
  XCircle,
} from 'lucide-react'

interface AuditLog {
  id: string
  user_id: string | null
  hospital_id: string | null
  action: string
  resource: string
  resource_id: string
  ip_address: string
  timestamp: string
  success: boolean
  details: Record<string, any>
}

export default function AuditLogs() {
  const { data, isLoading } = useQuery<{ logs: AuditLog[] }>({
    queryKey: ['superadmin-audit-logs'],
    queryFn: async () => {
      const { data } = await api.get('/superadmin/audit-logs?limit=100')
      return data
    },
  })

  const logs = data?.logs || []

  const getActionColor = (action: string) => {
    const colors: Record<string, string> = {
      CREATE: 'text-green-600 bg-green-50',
      READ: 'text-blue-600 bg-blue-50',
      UPDATE: 'text-yellow-600 bg-yellow-50',
      DELETE: 'text-red-600 bg-red-50',
      LOGIN: 'text-purple-600 bg-purple-50',
      RESOLVE: 'text-ojas-600 bg-ojas-50',
      ASSIGN: 'text-indigo-600 bg-indigo-50',
    }
    return colors[action] || 'text-gray-600 bg-gray-50'
  }

  return (
    <div className="page-container animate-fade-in">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <Shield size={24} className="text-ojas-600" />
          Audit Logs
        </h1>
        <p className="text-gray-500 mt-1">NABH compliant action tracking</p>
      </div>

      <div className="card-ojas overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50/80 border-b border-gray-100">
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Action</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Resource</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">User</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">IP Address</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Status</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {isLoading ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center">
                    <Loader2 size={24} className="animate-spin text-gray-400 mx-auto" />
                  </td>
                </tr>
              ) : logs.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center text-gray-400">
                    No audit logs found
                  </td>
                </tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.id} className="hover:bg-gray-50/50 transition-colors">
                    <td className="py-3 px-4">
                      <span className={`inline-flex px-2 py-0.5 rounded text-xs font-medium ${getActionColor(log.action)}`}>
                        {log.action}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-700">
                      {log.resource}
                      {log.resource_id && <span className="text-gray-400 text-xs ml-1">({log.resource_id.slice(0, 8)})</span>}
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">{log.user_id?.slice(0, 8) || 'System'}</td>
                    <td className="py-3 px-4 text-sm text-gray-500 font-mono">{log.ip_address}</td>
                    <td className="py-3 px-4">
                      {log.success ? (
                        <CheckCircle size={16} className="text-green-500" />
                      ) : (
                        <XCircle size={16} className="text-red-500" />
                      )}
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-500 flex items-center gap-1">
                      <Clock size={12} />
                      {log.timestamp?.slice(0, 16).replace('T', ' ')}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
