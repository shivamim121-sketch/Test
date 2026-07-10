import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import api from '@/api/client'
import { RiskBadge } from '@/components/RiskBadge'
import { toast } from 'sonner'
import {
  ArrowLeft,
  User,
  FileText,
  AlertTriangle,
  Loader2,
  Download,
  CheckCircle,
  XCircle,
  Clock,
} from 'lucide-react'

interface PatientDetail {
  id: string
  full_name: string
  mobile: string
  family_mobile: string
  age: number
  surgery_type: string
  discharge_date: string
  doctor_name: string
  doctor_specialty: string
  bed_number: string
  uhid: string
  instructions: string
  status: string
  current_day: number
  total_days: number
  response_rate: number
  risk_score: number
  risk_level: string
  readmission_risk: string
  checkins: Array<{
    id: string
    day: number
    status: string
    risk_level: string
    risk_score: number
    responses: Record<string, any>
    pain_level: number | null
    sent_at: string | null
    replied_at: string | null
  }>
  timeline: Array<{
    id: string
    day: number | null
    type: string
    title: string
    description: string
    created_at: string
  }>
  escalations: Array<{
    id: string
    level: string
    status: string
    trigger_type: string
    trigger_detail: string
    created_at: string
    resolved_at: string | null
  }>
}

export default function PatientDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState<'overview' | 'checkins' | 'timeline' | 'escalations'>('overview')

  const { data: patient, isLoading } = useQuery<PatientDetail>({
    queryKey: ['patient', id],
    queryFn: async () => {
      const { data } = await api.get(`/patients/${id}`)
      return data
    },
  })

  const downloadReport = useMutation({
    mutationFn: async () => {
      const response = await api.get(`/reports/patient/${id}/pdf`, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `NABH_Report_${patient?.full_name?.replace(/\s/g, '_')}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    },
    onSuccess: () => toast.success('Report downloaded'),
    onError: () => toast.error('Failed to download report'),
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 size={32} className="animate-spin text-ojas-500" />
      </div>
    )
  }

  if (!patient) {
    return (
      <div className="page-container">
        <div className="text-center py-16">
          <User size={48} className="mx-auto text-gray-300 mb-4" />
          <h2 className="text-lg font-medium text-gray-900">Patient not found</h2>
          <button onClick={() => navigate('/patients')} className="btn-primary mt-4">
            <ArrowLeft size={16} /> Back to Patients
          </button>
        </div>
      </div>
    )
  }

  const tabs = [
    { key: 'overview' as const, label: 'Overview', icon: User },
    { key: 'checkins' as const, label: 'Check-ins', icon: CheckCircle },
    { key: 'timeline' as const, label: 'Timeline', icon: Clock },
    { key: 'escalations' as const, label: 'Escalations', icon: AlertTriangle },
  ]

  return (
    <div className="page-container animate-fade-in">
      {/* Back + Actions */}
      <div className="flex items-center justify-between mb-6">
        <button
          onClick={() => navigate('/patients')}
          className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900 transition-colors"
        >
          <ArrowLeft size={18} />
          Back to Patients
        </button>
        <button
          onClick={() => downloadReport.mutate()}
          disabled={downloadReport.isPending}
          className="btn-secondary text-sm"
        >
          {downloadReport.isPending ? (
            <Loader2 size={16} className="animate-spin" />
          ) : (
            <Download size={16} />
          )}
          NABH Report
        </button>
      </div>

      {/* Patient Header */}
      <div className="card-ojas p-6 mb-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-ojas-500 to-ojas-700 flex items-center justify-center shadow-lg">
              <span className="text-xl font-bold text-white">
                {patient.full_name?.charAt(0)?.toUpperCase()}
              </span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">{patient.full_name}</h1>
              <p className="text-sm text-gray-500">
                {patient.surgery_type} | Age {patient.age} | Dr. {patient.doctor_name}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <RiskBadge level={patient.status} />
            <RiskBadge level={patient.risk_level} />
          </div>
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-6 border-t border-gray-100">
          {[
            { label: 'Current Day', value: `Day ${patient.current_day}/${patient.total_days}`, icon: Clock },
            { label: 'Response Rate', value: `${patient.response_rate}%`, icon: CheckCircle },
            { label: 'Risk Score', value: patient.risk_score, icon: AlertTriangle },
            { label: 'Readmission Risk', value: patient.readmission_risk, icon: FileText },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <stat.icon size={16} className="mx-auto text-gray-400 mb-1" />
              <p className="text-lg font-semibold text-gray-900">{stat.value}</p>
              <p className="text-xs text-gray-500">{stat.label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 bg-gray-100/50 p-1 rounded-xl w-fit">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              activeTab === tab.key
                ? 'bg-white text-ojas-700 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <tab.icon size={16} />
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 animate-fade-in">
          <div className="card-ojas p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-4 uppercase tracking-wider">Personal Info</h3>
            <div className="space-y-3">
              {[
                { label: 'Full Name', value: patient.full_name },
                { label: 'Age', value: patient.age },
                { label: 'Mobile', value: patient.mobile },
                { label: 'Family Mobile', value: patient.family_mobile },
                { label: 'UHID', value: patient.uhid },
                { label: 'Bed Number', value: patient.bed_number },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-2 border-b border-gray-50 last:border-0">
                  <span className="text-sm text-gray-500">{item.label}</span>
                  <span className="text-sm font-medium text-gray-900">{item.value}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="card-ojas p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-4 uppercase tracking-wider">Medical Info</h3>
            <div className="space-y-3">
              {[
                { label: 'Surgery Type', value: patient.surgery_type },
                { label: 'Doctor', value: `${patient.doctor_name} (${patient.doctor_specialty})` },
                { label: 'Discharge Date', value: patient.discharge_date?.slice(0, 10) },
                { label: 'Status', value: patient.status },
                { label: 'Risk Level', value: patient.risk_level },
                { label: 'Readmission Risk', value: patient.readmission_risk },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-2 border-b border-gray-50 last:border-0">
                  <span className="text-sm text-gray-500">{item.label}</span>
                  <span className="text-sm font-medium text-gray-900">{item.value}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-2 card-ojas p-6">
            <h3 className="text-sm font-semibold text-gray-900 mb-3 uppercase tracking-wider">Instructions</h3>
            <p className="text-sm text-gray-700 leading-relaxed bg-ojas-50 p-4 rounded-lg">{patient.instructions}</p>
          </div>
        </div>
      )}

      {activeTab === 'checkins' && (
        <div className="card-ojas overflow-hidden animate-fade-in">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-gray-50/80 border-b border-gray-100">
                  <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Day</th>
                  <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Status</th>
                  <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Risk</th>
                  <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Pain</th>
                  <th className="text-left text-xs font-semibold text-gray-500 uppercase py-3 px-4">Responses</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {patient.checkins?.map((c) => (
                  <tr key={c.id} className="hover:bg-gray-50/50">
                    <td className="py-3 px-4 text-sm font-medium">Day {c.day}</td>
                    <td className="py-3 px-4">
                      {c.status === 'COMPLETED' ? (
                        <span className="flex items-center gap-1 text-green-600 text-sm">
                          <CheckCircle size={14} /> Completed
                        </span>
                      ) : c.status === 'MISSED' ? (
                        <span className="flex items-center gap-1 text-red-500 text-sm">
                          <XCircle size={14} /> Missed
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-gray-400 text-sm">
                          <Clock size={14} /> Pending
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4"><RiskBadge level={c.risk_level} /></td>
                    <td className="py-3 px-4 text-sm text-gray-600">{c.pain_level ?? '-'}</td>
                    <td className="py-3 px-4 text-sm text-gray-600 max-w-xs truncate">
                      {Object.entries(c.responses || {}).map(([k, v]) => `${k}: ${v}`).join(', ') || '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === 'timeline' && (
        <div className="space-y-4 animate-fade-in">
          {patient.timeline?.map((event, i) => (
            <div key={event.id} className="card-ojas p-5 flex gap-4 animate-slide-in" style={{ animationDelay: `${i * 50}ms` }}>
              <div className="w-10 h-10 rounded-full bg-ojas-50 flex items-center justify-center shrink-0">
                <Clock size={16} className="text-ojas-600" />
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-semibold text-gray-900">{event.title}</h4>
                  <span className="text-xs text-gray-400">{event.created_at?.slice(0, 10)}</span>
                </div>
                <p className="text-sm text-gray-500 mt-1">{event.description}</p>
                {event.day && <span className="text-xs text-ojas-600 mt-1 inline-block">Day {event.day}</span>}
              </div>
            </div>
          ))}
        </div>
      )}

      {activeTab === 'escalations' && (
        <div className="space-y-4 animate-fade-in">
          {patient.escalations?.length === 0 && (
            <div className="card-ojas p-8 text-center text-gray-400">
              <AlertTriangle size={32} className="mx-auto mb-3 opacity-50" />
              <p>No escalations recorded</p>
            </div>
          )}
          {patient.escalations?.map((esc) => (
            <div key={esc.id} className="card-ojas p-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <RiskBadge level={esc.level} />
                  <RiskBadge level={esc.status} />
                </div>
                <span className="text-xs text-gray-400">{esc.created_at?.slice(0, 10)}</span>
              </div>
              <p className="text-sm text-gray-700 mt-3">{esc.trigger_detail}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
