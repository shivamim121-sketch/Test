import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  Users,
  UserPlus,
  AlertTriangle,
  FileText,
  Building2,
  Shield,
  LogOut,
  Activity,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard', permission: null },
  { to: '/patients', icon: Users, label: 'Patients', permission: null },
  { to: '/enrollment', icon: UserPlus, label: 'Enrollment', permission: 'patient:create' },
  { to: '/escalations', icon: AlertTriangle, label: 'Escalations', permission: null },
  { to: '/reports', icon: FileText, label: 'Reports', permission: 'report:generate' },
]

const superAdminItems = [
  { to: '/superadmin/hospitals', icon: Building2, label: 'Hospitals' },
  { to: '/superadmin/audit-logs', icon: Shield, label: 'Audit Logs' },
]

export function Sidebar() {
  const { user, isSuperAdmin, logout } = useAuth()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [collapsed, setCollapsed] = useState(false)

  const toggleMobile = () => setMobileOpen(!mobileOpen)
  const closeMobile = () => setMobileOpen(false)

  return (
    <>
      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/40 z-40 lg:hidden"
          onClick={closeMobile}
        />
      )}

      {/* Mobile toggle button */}
      <button
        onClick={toggleMobile}
        className="fixed top-4 left-4 z-50 p-2 rounded-lg bg-white shadow-md border border-gray-200 lg:hidden"
      >
        {mobileOpen ? <X size={20} /> : <Menu size={20} />}
      </button>

      {/* Sidebar */}
      <aside
        className={cn(
          'fixed top-0 left-0 z-40 h-full bg-white border-r border-gray-200 flex flex-col',
          'transition-all duration-200 ease-in-out',
          collapsed ? 'lg:w-20' : 'lg:w-64',
          mobileOpen ? 'translate-x-0 w-64' : '-translate-x-full lg:translate-x-0',
        )}
      >
        {/* Logo */}
        <div className="flex items-center justify-between h-16 px-4 border-b border-gray-100">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="w-9 h-9 rounded-xl bg-ojas-600 flex items-center justify-center shrink-0 shadow-sm">
              <Activity className="w-5 h-5 text-white" />
            </div>
            {!collapsed && (
              <div className="animate-fade-in">
                <h1 className="text-base font-bold text-gray-900 leading-tight">Ojas</h1>
                <p className="text-[10px] text-gray-500 leading-tight">HealthTech</p>
              </div>
            )}
          </div>
          <button
            onClick={() => setCollapsed(!collapsed)}
            className="hidden lg:flex p-1 rounded-md hover:bg-gray-100 text-gray-400"
          >
            {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto py-4 px-3 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={closeMobile}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150',
                  isActive
                    ? 'bg-ojas-50 text-ojas-700 shadow-sm'
                    : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900',
                  collapsed && 'justify-center px-2',
                )
              }
              title={collapsed ? item.label : undefined}
            >
              <item.icon size={20} className="shrink-0" />
              {!collapsed && <span className="animate-fade-in">{item.label}</span>}
            </NavLink>
          ))}

          {/* Super Admin section */}
          {isSuperAdmin && (
            <>
              {!collapsed && (
                <div className="pt-4 pb-2 px-3">
                  <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                    Super Admin
                  </p>
                </div>
              )}
              {collapsed && <div className="my-3 border-t border-gray-100 mx-3" />}
              {superAdminItems.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={closeMobile}
                  className={({ isActive }) =>
                    cn(
                      'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150',
                      isActive
                        ? 'bg-ojas-50 text-ojas-700 shadow-sm'
                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900',
                      collapsed && 'justify-center px-2',
                    )
                  }
                  title={collapsed ? item.label : undefined}
                >
                  <item.icon size={20} className="shrink-0" />
                  {!collapsed && <span className="animate-fade-in">{item.label}</span>}
                </NavLink>
              ))}
            </>
          )}
        </nav>

        {/* User section */}
        <div className="border-t border-gray-100 p-3">
          <div
            className={cn(
              'flex items-center gap-3 px-3 py-2 rounded-lg bg-gray-50',
              collapsed && 'justify-center px-2',
            )}
          >
            <div className="w-8 h-8 rounded-full bg-ojas-100 flex items-center justify-center shrink-0">
              <span className="text-xs font-semibold text-ojas-700">
                {user?.full_name?.charAt(0)?.toUpperCase() || 'U'}
              </span>
            </div>
            {!collapsed && (
              <div className="flex-1 min-w-0 animate-fade-in">
                <p className="text-sm font-medium text-gray-900 truncate">{user?.full_name}</p>
                <p className="text-xs text-gray-500 truncate">{user?.role?.replace('_', ' ')}</p>
              </div>
            )}
          </div>
          <button
            onClick={logout}
            className={cn(
              'mt-2 flex items-center gap-3 px-3 py-2.5 w-full rounded-lg text-sm font-medium',
              'text-red-600 hover:bg-red-50 transition-colors duration-150',
              collapsed && 'justify-center px-2',
            )}
            title={collapsed ? 'Logout' : undefined}
          >
            <LogOut size={18} className="shrink-0" />
            {!collapsed && <span className="animate-fade-in">Logout</span>}
          </button>
        </div>
      </aside>
    </>
  )
}
