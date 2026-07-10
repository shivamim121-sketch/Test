import { useQuery, useMutation } from '@tanstack/react-query'
import { useState } from 'react'
import api from '@/api/client'
import { toast } from 'sonner'
import {
  Building2,
  Plus,
  Loader2,
  Users,
  FileText,
  X,
} from 'lucide-react'

interface Hospital {
  id: string
  name: string
  city: string
  state: string
  bed_count: number
  nabh_level: string
  plan_type: string
  patient_count: number
  user_count: number
  created_at: string
}

export default function Hospitals() {
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({
    name: '',
    city: '',
    state: '',
    bed_count: '100',
    nabh_level: 'Entry Level',
    contact_email: '',
    contact_phone: '',
  })

  const { data: hospitals, isLoading, refetch } = useQuery<Hospital[]>({
    queryKey: ['superadmin-hospitals'],
    queryFn: async () => {
      const { data } = await api.get('/superadmin/hospitals')
      return data
    },
  })

  const createMutation = useMutation({
    mutationFn: async () => {
      const { data } = await api.post('/superadmin/hospitals', {
        ...form,
        bed_count: parseInt(form.bed_count),
      })
      return data
    },
    onSuccess: () => {
      toast.success('Hospital created')
      setShowCreate(false)
      setForm({ name: '', city: '', state: '', bed_count: '100', nabh_level: 'Entry Level', contact_email: '', contact_phone: '' })
      refetch()
    },
    onError: (err: any) => toast.error(err.response?.data?.detail || 'Failed to create'),
  })

  return (
    <div className="page-container animate-fade-in">
      <div className="section-header">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Building2 size={24} className="text-ojas-600" />
            Hospitals
          </h1>
          <p className="text-gray-500 mt-1">{hospitals?.length || 0} hospitals registered</p>
        </div>
        <button onClick={() => setShowCreate(true)} className="btn-primary">
          <Plus size={18} />
          Add Hospital
        </button>
      </div>

      {isLoading ? (
        <div className="flex justify-center py-16">
          <Loader2 size={28} className="animate-spin text-ojas-500" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {hospitals?.map((h) => (
            <div key={h.id} className="card-ojas p-5 animate-fade-in">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{h.name}</h3>
                  <p className="text-sm text-gray-500">{h.city}, {h.state}</p>
                </div>
                <span className="text-xs px-2 py-1 bg-gray-100 rounded-full text-gray-600 capitalize">
                  {h.plan_type}
                </span>
              </div>
              <div className="flex items-center gap-4 mt-4 text-sm text-gray-500">
                <span className="flex items-center gap-1">
                  <Building2 size={14} />
                  {h.bed_count} beds
                </span>
                <span className="flex items-center gap-1">
                  <Users size={14} />
                  {h.patient_count} patients
                </span>
                <span className="flex items-center gap-1">
                  <FileText size={14} />
                  {h.nabh_level}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Modal */}
      {showCreate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-2xl shadow-xl p-6 w-full max-w-lg mx-4 animate-fade-in">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Create Hospital</h3>
              <button onClick={() => setShowCreate(false)} className="text-gray-400 hover:text-gray-600">
                <X size={20} />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-1">Name *</label>
                <input className="input-ojas" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Hospital name" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">City *</label>
                <input className="input-ojas" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} placeholder="City" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">State *</label>
                <input className="input-ojas" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} placeholder="State" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Beds</label>
                <input type="number" className="input-ojas" value={form.bed_count} onChange={(e) => setForm({ ...form, bed_count: e.target.value })} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">NABH Level</label>
                <select className="input-ojas" value={form.nabh_level} onChange={(e) => setForm({ ...form, nabh_level: e.target.value })}>
                  <option>Entry Level</option>
                  <option>Full</option>
                  <option>Accredited</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
                <input type="email" className="input-ojas" value={form.contact_email} onChange={(e) => setForm({ ...form, contact_email: e.target.value })} placeholder="contact@hospital.com" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Phone *</label>
                <input className="input-ojas" value={form.contact_phone} onChange={(e) => setForm({ ...form, contact_phone: e.target.value })} placeholder="Phone number" />
              </div>
            </div>
            <div className="flex gap-3 mt-6">
              <button onClick={() => setShowCreate(false)} className="flex-1 btn-secondary py-2.5">Cancel</button>
              <button
                onClick={() => createMutation.mutate()}
                disabled={createMutation.isPending || !form.name || !form.city || !form.state || !form.contact_email || !form.contact_phone}
                className="flex-1 btn-primary py-2.5 disabled:opacity-50"
              >
                {createMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : 'Create'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
