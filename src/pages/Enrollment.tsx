import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import api from '@/api/client'
import { toast } from 'sonner'
import {
  ArrowLeft,
  Loader2,
  UserPlus,
  CheckCircle,
} from 'lucide-react'

interface FormData {
  full_name: string
  mobile: string
  family_mobile: string
  age: string
  surgery_type: string
  discharge_date: string
  doctor_name: string
  doctor_specialty: string
  bed_number: string
  uhid: string
  instructions: string
}

const initialForm: FormData = {
  full_name: '',
  mobile: '',
  family_mobile: '',
  age: '',
  surgery_type: '',
  discharge_date: '',
  doctor_name: '',
  doctor_specialty: '',
  bed_number: '',
  uhid: '',
  instructions: 'Keep wound dry. Take prescribed medicines. Walk daily.',
}

export default function Enrollment() {
  const navigate = useNavigate()
  const [form, setForm] = useState<FormData>(initialForm)
  const [errors, setErrors] = useState<Partial<Record<keyof FormData, string>>>({})

  const enrollMutation = useMutation({
    mutationFn: async (data: FormData) => {
      const payload = {
        ...data,
        age: parseInt(data.age),
        discharge_date: data.discharge_date,
      }
      const { data: response } = await api.post('/patients', payload)
      return response
    },
    onSuccess: (data) => {
      toast.success('Patient enrolled successfully!')
      navigate(`/patients/${data.id}`)
    },
    onError: (err: any) => {
      toast.error(err.response?.data?.detail || 'Failed to enroll patient')
    },
  })

  const validate = (): boolean => {
    const newErrors: Partial<Record<keyof FormData, string>> = {}
    if (!form.full_name.trim() || form.full_name.length < 2) newErrors.full_name = 'Full name required (min 2 chars)'
    if (!form.mobile.trim() || form.mobile.length < 10) newErrors.mobile = 'Valid mobile required'
    if (!form.family_mobile.trim() || form.family_mobile.length < 10) newErrors.family_mobile = 'Valid family mobile required'
    if (!form.age || parseInt(form.age) <= 0 || parseInt(form.age) > 150) newErrors.age = 'Valid age required'
    if (!form.surgery_type.trim()) newErrors.surgery_type = 'Surgery type required'
    if (!form.discharge_date) newErrors.discharge_date = 'Discharge date required'
    if (!form.doctor_name.trim()) newErrors.doctor_name = 'Doctor name required'
    if (!form.doctor_specialty.trim()) newErrors.doctor_specialty = 'Specialty required'
    if (!form.bed_number.trim()) newErrors.bed_number = 'Bed number required'
    if (!form.uhid.trim()) newErrors.uhid = 'UHID required'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (validate()) {
      enrollMutation.mutate(form)
    }
  }

  const updateField = (field: keyof FormData, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }))
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: undefined }))
    }
  }

  const inputClass = (field: keyof FormData) =>
    errors[field] ? 'input-ojas-error' : 'input-ojas'

  return (
    <div className="page-container animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <button
          onClick={() => navigate('/patients')}
          className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900 transition-colors"
        >
          <ArrowLeft size={18} />
          Back to Patients
        </button>
      </div>

      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-ojas-100 flex items-center justify-center mx-auto mb-4">
            <UserPlus size={24} className="text-ojas-600" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Enroll New Patient</h1>
          <p className="text-gray-500 mt-1">Start 14-day post-discharge monitoring</p>
        </div>

        <form onSubmit={handleSubmit} className="card-ojas p-6 sm:p-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {/* Full Name */}
            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input
                type="text"
                value={form.full_name}
                onChange={(e) => updateField('full_name', e.target.value)}
                className={inputClass('full_name')}
                placeholder="Patient's full name"
              />
              {errors.full_name && <p className="text-xs text-red-500 mt-1">{errors.full_name}</p>}
            </div>

            {/* Mobile */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Mobile *</label>
              <input
                type="tel"
                value={form.mobile}
                onChange={(e) => updateField('mobile', e.target.value)}
                className={inputClass('mobile')}
                placeholder="+91XXXXXXXXXX"
              />
              {errors.mobile && <p className="text-xs text-red-500 mt-1">{errors.mobile}</p>}
            </div>

            {/* Family Mobile */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Family Mobile *</label>
              <input
                type="tel"
                value={form.family_mobile}
                onChange={(e) => updateField('family_mobile', e.target.value)}
                className={inputClass('family_mobile')}
                placeholder="+91XXXXXXXXXX"
              />
              {errors.family_mobile && <p className="text-xs text-red-500 mt-1">{errors.family_mobile}</p>}
            </div>

            {/* Age */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Age *</label>
              <input
                type="number"
                value={form.age}
                onChange={(e) => updateField('age', e.target.value)}
                className={inputClass('age')}
                placeholder="Years"
                min="0"
                max="150"
              />
              {errors.age && <p className="text-xs text-red-500 mt-1">{errors.age}</p>}
            </div>

            {/* Surgery Type */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Surgery Type *</label>
              <input
                type="text"
                value={form.surgery_type}
                onChange={(e) => updateField('surgery_type', e.target.value)}
                className={inputClass('surgery_type')}
                placeholder="e.g., Knee Replacement"
                list="surgery-types"
              />
              <datalist id="surgery-types">
                <option value="Knee Replacement" />
                <option value="Hip Replacement" />
                <option value="CABG" />
                <option value="Appendectomy" />
                <option value="Cholecystectomy" />
                <option value="Hernia Repair" />
                <option value="Cataract Surgery" />
                <option value="C-Section" />
                <option value="Hysterectomy" />
                <option value="Spinal Surgery" />
              </datalist>
              {errors.surgery_type && <p className="text-xs text-red-500 mt-1">{errors.surgery_type}</p>}
            </div>

            {/* Discharge Date */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Discharge Date *</label>
              <input
                type="date"
                value={form.discharge_date}
                onChange={(e) => updateField('discharge_date', e.target.value)}
                className={inputClass('discharge_date')}
              />
              {errors.discharge_date && <p className="text-xs text-red-500 mt-1">{errors.discharge_date}</p>}
            </div>

            {/* Doctor Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Doctor Name *</label>
              <input
                type="text"
                value={form.doctor_name}
                onChange={(e) => updateField('doctor_name', e.target.value)}
                className={inputClass('doctor_name')}
                placeholder="Treating doctor"
              />
              {errors.doctor_name && <p className="text-xs text-red-500 mt-1">{errors.doctor_name}</p>}
            </div>

            {/* Specialty */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Specialty *</label>
              <input
                type="text"
                value={form.doctor_specialty}
                onChange={(e) => updateField('doctor_specialty', e.target.value)}
                className={inputClass('doctor_specialty')}
                placeholder="e.g., Orthopedics"
              />
              {errors.doctor_specialty && <p className="text-xs text-red-500 mt-1">{errors.doctor_specialty}</p>}
            </div>

            {/* Bed Number */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Bed Number *</label>
              <input
                type="text"
                value={form.bed_number}
                onChange={(e) => updateField('bed_number', e.target.value)}
                className={inputClass('bed_number')}
                placeholder="e.g., ICU-101"
              />
              {errors.bed_number && <p className="text-xs text-red-500 mt-1">{errors.bed_number}</p>}
            </div>

            {/* UHID */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">UHID *</label>
              <input
                type="text"
                value={form.uhid}
                onChange={(e) => updateField('uhid', e.target.value)}
                className={inputClass('uhid')}
                placeholder="Unique Hospital ID"
              />
              {errors.uhid && <p className="text-xs text-red-500 mt-1">{errors.uhid}</p>}
            </div>

            {/* Instructions */}
            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Instructions</label>
              <textarea
                value={form.instructions}
                onChange={(e) => updateField('instructions', e.target.value)}
                rows={3}
                className="input-ojas resize-none"
                placeholder="Post-discharge instructions for patient"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={enrollMutation.isPending}
            className="w-full btn-primary mt-6 py-3 text-base disabled:opacity-60"
          >
            {enrollMutation.isPending ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Enrolling...
              </>
            ) : (
              <>
                <CheckCircle size={18} />
                Enroll Patient
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  )
}
