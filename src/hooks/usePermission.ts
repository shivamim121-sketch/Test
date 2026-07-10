import { useAuth } from '@/context/AuthContext'

type Permission = 'patient:create' | 'patient:read' | 'patient:update' | 'patient:delete' | 'report:generate' | 'user:manage' | 'hospital:manage' | 'escalation:resolve'

const PERMISSION_MAP: Record<string, Permission[]> = {
  SUPER_ADMIN: ['patient:create', 'patient:read', 'patient:update', 'patient:delete', 'report:generate', 'user:manage', 'hospital:manage', 'escalation:resolve'],
  HOSPITAL_ADMIN: ['patient:create', 'patient:read', 'patient:update', 'report:generate', 'user:manage', 'escalation:resolve'],
  COORDINATOR: ['patient:create', 'patient:read', 'patient:update', 'escalation:resolve'],
  DOCTOR: ['patient:read', 'report:generate', 'escalation:resolve'],
}

export function usePermission() {
  const { user } = useAuth()
  const role = user?.role || ''
  const permissions = PERMISSION_MAP[role] || []

  const can = (permission: Permission): boolean => permissions.includes(permission)
  const canAny = (...perms: Permission[]): boolean => perms.some((p) => permissions.includes(p))
  const canAll = (...perms: Permission[]): boolean => perms.every((p) => permissions.includes(p))

  return { can, canAny, canAll, permissions, role }
}

export function useRole() {
  const { user, isSuperAdmin, isHospitalAdmin, isCoordinator, isDoctor } = useAuth()
  return { role: user?.role, isSuperAdmin, isHospitalAdmin, isCoordinator, isDoctor }
}
