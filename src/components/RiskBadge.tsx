import { cn } from '@/lib/utils'

interface RiskBadgeProps {
  level: string
  className?: string
  showLabel?: boolean
}

const riskConfig: Record<string, { className: string; label: string }> = {
  LOW: { className: 'bg-green-100 text-green-800 border-green-200', label: 'Low' },
  MEDIUM: { className: 'bg-yellow-100 text-yellow-800 border-yellow-200', label: 'Medium' },
  HIGH: { className: 'bg-orange-100 text-orange-800 border-orange-200', label: 'High' },
  CRITICAL: { className: 'bg-red-100 text-red-800 border-red-200', label: 'Critical' },
  ACTIVE: { className: 'bg-blue-100 text-blue-800 border-blue-200', label: 'Active' },
  ESCALATED: { className: 'bg-red-100 text-red-800 border-red-200', label: 'Escalated' },
  COMPLETED: { className: 'bg-green-100 text-green-800 border-green-200', label: 'Completed' },
  PENDING: { className: 'bg-gray-100 text-gray-800 border-gray-200', label: 'Pending' },
  OPEN: { className: 'bg-orange-100 text-orange-800 border-orange-200', label: 'Open' },
  RESOLVED: { className: 'bg-green-100 text-green-800 border-green-200', label: 'Resolved' },
}

export function RiskBadge({ level, className, showLabel = true }: RiskBadgeProps) {
  const config = riskConfig[level?.toUpperCase()] || riskConfig.PENDING

  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border',
        config.className,
        className,
      )}
    >
      <span
        className={cn('w-1.5 h-1.5 rounded-full', {
          'bg-green-500': level?.toUpperCase() === 'LOW' || level?.toUpperCase() === 'ACTIVE' || level?.toUpperCase() === 'COMPLETED' || level?.toUpperCase() === 'RESOLVED',
          'bg-yellow-500': level?.toUpperCase() === 'MEDIUM',
          'bg-orange-500': level?.toUpperCase() === 'HIGH' || level?.toUpperCase() === 'OPEN',
          'bg-red-500': level?.toUpperCase() === 'CRITICAL' || level?.toUpperCase() === 'ESCALATED',
          'bg-gray-500': level?.toUpperCase() === 'PENDING',
        })}
      />
      {showLabel && config.label}
    </span>
  )
}
