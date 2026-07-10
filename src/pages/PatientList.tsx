import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import api from '@/api/client'
import { RiskBadge } from '@/components/RiskBadge'
import {
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Loader2,
  Users,
} from 'lucide-react'

interface Patient {
  id: string
  full_name: string
  age: number
  surgery_type: string
  discharge_date: string
  doctor_name: string
  status: string
  current_day: number
  response_rate: number
  risk_score: number
  risk_level: string
  readmission_risk: string
  created_at: string
}

export default function PatientList() {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [page, setPage] = useState(1)
  const limit = 10

  const { data, isLoading } = useQuery({
    queryKey: ['patients', page, statusFilter, search],
    queryFn: async () => {
      const params = new URLSearchParams()
      params.append('page', String(page))
      params.append('limit', String(limit))
      if (statusFilter) params.append('status', statusFilter)
      const { data } = await api.get(`/patients?${params.toString()}`)
      return data
    },
  })

  const patients: Patient[] = data?.data || []
  const total = data?.total || 0
  const totalPages = Math.ceil(total / limit)

  return (
    <div className="page-container animate-fade-in">
      {/* Header */}
      <div className="section-header">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Patients</h1>
          <p className="text-gray-500 mt-1">{total} total patients enrolled</p>
        </div>
        <Link to="/enrollment" className="btn-primary">
          <Users size={18} />
          Enroll Patient
        </Link>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3 mb-6">
        <div className="relative flex-1">
          <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search patients..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
            className="input-ojas pl-10"
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter size={18} className="text-gray-400" />
          <select
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1) }}
            className="input-ojas py-2"
          >
            <option value="">All Status</option>
            <option value="ACTIVE">Active</option>
            <option value="ESCALATED">Escalated</option>
            <option value="COMPLETED">Completed</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="card-ojas overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50/80 border-b border-gray-100">
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Patient</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Surgery</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Doctor</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Status</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Risk</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Response</th>
                <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider py-3.5 px-4">Day</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {isLoading ? (
                <tr>
                  <td colSpan={7} className="py-12 text-center">
                    <Loader2 size={24} className="animate-spin text-gray-400 mx-auto" />
                  </td>
                </tr>
              ) : patients.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-12 text-center text-gray-400">
                    No patients found
                  </td>
                </tr>
              ) : (
                patients.map((p) => (
                  <tr key={p.id} className="hover:bg-gray-50/50 transition-colors">
                    <td className="py-3.5 px-4">
                      <Link to={`/patients/${p.id}`} className="group">
                        <div className="flex items-center gap-3">
                          <div className="w-9 h-9 rounded-full bg-ojas-100 flex items-center justify-center shrink-0">
                            <span className="text-sm font-semibold text-ojas-700">
                              {p.full_name?.charAt(0)?.toUpperCase()}
                            </span>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-900 group-hover:text-ojas-700 transition-colors">
                              {p.full_name}
                            </p>
                            <p className="text-xs text-gray-500">Age {p.age}</p>
                          </div>
                        </div>
                      </Link>
                    </td>
                    <td className="py-3.5 px-4 text-sm text-gray-600">{p.surgery_type}</td>
                    <td className="py-3.5 px-4 text-sm text-gray-600">{p.doctor_name}</td>
                    <td className="py-3.5 px-4"><RiskBadge level={p.status} /></td>
                    <td className="py-3.5 px-4"><RiskBadge level={p.risk_level} /></td>
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-2">
                        <div className="w-16 bg-gray-100 rounded-full h-1.5">
                          <div
                            className="bg-ojas-500 h-1.5 rounded-full"
                            style={{ width: `${p.response_rate}%` }}
                          />
                        </div>
                        <span className="text-xs text-gray-500">{p.response_rate}%</span>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 text-sm text-gray-600">{p.current_day}/14</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100">
            <p className="text-sm text-gray-500">
              Page {page} of {totalPages}
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="btn-secondary py-2 px-3 text-sm disabled:opacity-40"
              >
                <ChevronLeft size={16} />
              </button>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="btn-secondary py-2 px-3 text-sm disabled:opacity-40"
              >
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
