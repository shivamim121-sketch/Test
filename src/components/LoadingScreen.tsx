import { Activity } from 'lucide-react'

export function LoadingScreen() {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="flex flex-col items-center gap-4">
        <div className="relative">
          <div className="w-16 h-16 rounded-2xl bg-ojas-600 flex items-center justify-center shadow-lg shadow-ojas-200">
            <Activity className="w-8 h-8 text-white animate-pulse" />
          </div>
          <div className="absolute -inset-2 rounded-3xl border-2 border-ojas-200 animate-ping opacity-20" />
        </div>
        <p className="text-sm text-gray-500 font-medium animate-pulse">Loading Ojas...</p>
      </div>
    </div>
  )
}
