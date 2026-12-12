import { useState } from 'react'
import { ArrowLeft, KeyRound, Shield } from 'lucide-react'
import { ROLE_POLICIES } from '../roles'

export default function LoginPage({ onBack, onLoginSuccess }) {
  const [email, setEmail] = useState('ops.jaipur@zaribazaar.demo')
  const [password, setPassword] = useState('zaribazaar-demo')
  const [role, setRole] = useState('Operations Lead')
  const [error, setError] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!email.trim() || !password.trim()) {
      setError('Please enter your demo email and access passcode.')
      return
    }
    onLoginSuccess({ email: email.trim(), role })
  }

  const activePolicy = ROLE_POLICIES[role]

  return (
    <div className="min-h-screen bg-[#2C0B07] p-3 sm:p-6 md:p-8 flex items-center justify-center">
      <div className="w-full max-w-4xl bg-[#F7F2EA] text-[#1F1410] border border-[#4D1912] shadow-2xl grid grid-cols-1 md:grid-cols-12">
        {/* Left Burnt Terracotta Editorial Panel */}
        <div
          className="md:col-span-5 text-[#F7F2EA] p-8 flex flex-col justify-between"
          style={{
            background: 'radial-gradient(circle at 75% 30%, #D95B1E 0%, #9E3407 52%, #4A1405 100%)',
          }}
        >
          <div>
            <button
              onClick={onBack}
              className="inline-flex items-center gap-1.5 text-[11px] uppercase tracking-[0.16em] text-[#F7F2EA]/80 hover:text-white cursor-pointer"
            >
              <ArrowLeft className="w-3.5 h-3.5" /> Back to Showcase
            </button>
            <h2 className="font-editorial text-4xl mt-8 leading-tight">
              ZariBazaar <span className="italic font-normal block">Staff Console</span>
            </h2>
            <p className="text-xs text-[#F7F2EA]/85 mt-4 leading-relaxed">
              Role-Based Access Control separates prompt engineering, operations, and human-in-the-loop QA sign-off
              across both the UI and FastAPI endpoints.
            </p>
          </div>

          <div className="border-t border-[#F7F2EA]/20 pt-4 text-[10px] uppercase tracking-[0.18em] text-[#F7F2EA]/75">
            Local Demo Auth • Zero Production Credentials Stored
          </div>
        </div>

        {/* Right Ivory Sign-In Form */}
        <form onSubmit={handleSubmit} className="md:col-span-7 p-8 sm:p-10 space-y-5 flex flex-col justify-center">
          <div>
            <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Workspace Access</p>
            <h3 className="font-editorial text-3xl text-[#1F1410] mt-1">Sign In</h3>
          </div>

          {error && (
            <div className="border-l-4 border-[#D94114] bg-[#EFE5D6] px-3 py-2 text-xs text-[#2C0B07]">{error}</div>
          )}

          <div>
            <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1.5">Staff Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full px-3.5 py-2.5 text-sm bg-white border border-[#1F1410]/25 focus:outline-none focus:border-[#D94114]"
              placeholder="ops.jaipur@zaribazaar.demo"
            />
          </div>

          <div>
            <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1.5">Passcode</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-3.5 py-2.5 text-sm bg-white border border-[#1F1410]/25 focus:outline-none focus:border-[#D94114]"
              placeholder="Enter demo passcode"
            />
          </div>

          <div>
            <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1.5">Workspace Role</label>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="w-full px-3.5 py-2.5 text-sm bg-white border border-[#1F1410]/25 focus:outline-none focus:border-[#D94114]"
            >
              <option value="Operations Lead">Operations Lead (Jaipur)</option>
              <option value="QA Reviewer">QA Reviewer (Human-in-the-Loop)</option>
              <option value="AI Solutions Engineer">AI Solutions Engineer</option>
            </select>
          </div>

          {/* Live Role Permission Preview */}
          <div className="border border-[#1F1410]/15 bg-[#F3ECE0] p-3.5 text-xs space-y-1">
            <div className="flex items-center gap-1.5 font-semibold text-[#1F1410]">
              <Shield className="w-3.5 h-3.5 text-[#D94114]" />
              <span>{activePolicy.label} Permissions</span>
            </div>
            <p className="text-[#5E473E] leading-relaxed">{activePolicy.summary}</p>
          </div>

          <div className="pt-1 flex flex-wrap gap-3">
            <button
              type="submit"
              className="flex-1 inline-flex items-center justify-center gap-2 px-5 py-3 bg-[#D94114] text-[#F7F2EA] text-xs font-bold uppercase tracking-[0.16em] hover:bg-[#B8320B] transition-colors cursor-pointer"
            >
              <KeyRound className="w-4 h-4" /> Enter Workspace
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
