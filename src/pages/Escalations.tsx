import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import api from '@/api/client'
import { RiskBadge } from '@/components/RiskBadge'
import { toast } from 'sonner'
import {
  AlertTriangle,
  Loader2,
  CheckCircle,
  X,
  User,
} from 'lucide-react'

interface Escalation {
  id: string
  patient_id: string
  patient_name: string
  age: number
  surgery_type: string
  level: string
  status: string
  trigger_type: string
  trigger_detail: string
  description: string
  created_at: string
  resolved_at: string | null
  resolution_note: string | null
  suggestions: string[]
}

export default function Escalations() {
  const [statusFilter, setStatusFilter] = useState('OPEN')
  const [resolveModal, setResolveModal] = useState<string | null>(null)
  const [resolveNote, setResolveNote] = useState('')

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['escalations', statusFilter],
    queryFn: async () => {
      const { data } = await api.get(`/escalations?status_filter=${statusFilter}`)
      return data
    },
  })

  const resolveMutation = useMutation({
    mutationFn: async ({ id, note }: { id: string; note: string }) => {
      const { data } = await api.post(`/escalations/${id}/resolve`, { resolution_note: note })
      return data
    },
    onSuccess: () => {
      toast.success('Escalation resolved')
      setResolveModal(null)
      setResolveNote('')
      refetch()
    },
    onError: () => toast.error('Failed to resolve'),
  })

  const escalations: Escalation[] = data?.data || []

  return (
    <div className="page-container animate-fade-in">
      {/* Header */}
      <div className="section-header">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <AlertTriangle size={24} className="text-orange-500" />
            Escalations
          </h1>
          <p className="text-gray-500 mt-1">{data?.total || 0} escalations found</p>
        </div>
        <div className="flex gap-2">
          {['OPEN', 'RESOLVED', 'ALL'].map((status) => (
            <button
              key={status}
              onClick={() => setStatusFilter(status === 'ALL' ? '' : status)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                (statusFilter === status) || (status === 'ALL' && !statusFilter)
                  ? 'bg-ojas-600 text-white'
                  : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'
              }`}
            >
              {status}
            </button>
          ))}
        </div>
      </div>

      {/* Escalations List */}
      {isLoading ? (
        <div className="flex justify-center py-16">
          <Loader2 size={28} className="animate-spin text-ojas-500" />
        </div>
      ) : escalations.length === 0 ? (
        <div className="card-ojas p-12 text-center">
          <CheckCircle size={48} className="mx-auto text-green-400 mb-4" />
          <h3 className="text-lg font-medium text-gray-900">All Clear!</h3>
          <p className="text-gray-500 mt-1">No {statusFilter.toLowerCase()} escalations found.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {escalations.map((esc) => (
            <div key={esc.id} className="card-ojas p-5 animate-fade-in">
              <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4">
                {/* Left: Patient Info */}
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-3">
                    <Link
                      to={`/patients/${esc.patient_id}`}
                      className="flex items-center gap-3 group"
                    >
                      <div className="w-10 h-10 rounded-full bg-ojas-100 flex items-center justify-center">
                        <User size={18} className="text-ojas-600" />
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-gray-900 group-hover:text-ojas-700 transition-colors">
                          {esc.patient_name}
                        </p>
                        <p className="text-xs text-gray-500">
                          Age {esc.age} | {esc.surgery_type}
                        </p>
                      </div>
                    </Link>
                  </div>

                  <div className="flex items-center gap-2 mb-2">
                    <RiskBadge level={esc.level} />
                    <RiskBadge level={esc.status} />
                    <span className="text-xs text-gray-400">{esc.created_at?.slice(0, 10)}</span>
                  </div>

                  <p className="text-sm text-gray-700 mb-3">{esc.trigger_detail}</p>
                  {esc.description && (
                    <p className="text-xs text-gray-500 bg-gray-50 p-2 rounded">{esc.description}</p>
                  )}
                </div>

                {/* Right: AI Suggestions */}
                {esc.status === 'OPEN' && (
                  <div className="lg:w-80 bg-ojas-50 rounded-xl p-4">
                    <p className="text-xs font-semibold text-ojas-700 uppercase tracking-wider mb-2">
                      AI Coach Suggestions
                    </p>
                    <ul className="space-y-2">
                      {esc.suggestions?.slice(0, 3).map((suggestion, i) => (
                        <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                          <span className="w-5 h-5 rounded-full bg-ojas-200 text-ojas-700 flex items-center justify-center text-xs font-medium shrink-0 mt-0.5">
                            {i + 1}
                          </span>
                          {suggestion}
                        </li>
                      ))}
                    </ul>
                    <button
                      onClick={() => setResolveModal(esc.id)}
                      className="w-full btn-primary mt-4 py-2 text-sm"
                    >
                      <CheckCircle size={14} />
                      Resolve
                    </button>
                  </div>
                )}

                {esc.status === 'RESOLVED' && (
                  <div className="lg:w-64 bg-green-50 rounded-xl p-4">
                    <p className="text-xs font-semibold text-green-700 uppercase tracking-wider mb-1">
                      Resolved
                    </p>
                    <p className="text-sm text-green-800">{esc.resolution_note}</p>
                    <p className="text-xs text-green-600 mt-2">{esc.resolved_at?.slice(0, 10)}</p>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Resolve Modal */}
      {resolveModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-2xl shadow-xl p-6 w-full max-w-md mx-4 animate-fade-in">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Resolve Escalation</h3>
              <button onClick={() => setResolveModal(null)} className="text-gray-400 hover:text-gray-600">
                <X size={20} />
              </button>
            </div>
            <textarea
              value={resolveNote}
              onChange={(e) => setResolveNote(e.target.value)}
              className="input-ojas resize-none"
              rows={4}
              placeholder="Enter resolution notes..."
            />
            <div className="flex gap-3 mt-4">
              <button onClick={() => setResolveModal(null)} className="flex-1 btn-secondary py-2.5">
                Cancel
              </button>
              <button
                onClick={() => resolveMutation.mutate({ id: resolveModal, note: resolveNote })}
                disabled={!resolveNote.trim() || resolveMutation.isPending}
                className="flex-1 btn-primary py-2.5 disabled:opacity-50"
              >
                {resolveMutation.isPending ? (
                  <Loader2 size={16} className="animate-spin" />
                ) : (
                  'Resolve'
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
