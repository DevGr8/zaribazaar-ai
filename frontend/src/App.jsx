import { useEffect, useState } from 'react'
import { Home, Sparkles, LogOut, Shield } from 'lucide-react'
import { api } from './api'
import { getRolePolicy } from './roles'
import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import ReviewsPage from './pages/ReviewsPage'
import AnalysisPage from './pages/AnalysisPage'
import HumanReviewPage from './pages/HumanReviewPage'
import AnalyticsPage from './pages/AnalyticsPage'
import RepliesPage from './pages/RepliesPage'
import ValidationPage from './pages/ValidationPage'
import PromptLabModal from './components/PromptLabModal'

const NAV = [
  { id: 'dashboard', label: 'Overview' },
  { id: 'reviews', label: 'Reviews' },
  { id: 'analysis', label: 'AI Analysis' },
  { id: 'human-review', label: 'Human Review' },
  { id: 'analytics', label: 'Artisan Insights' },
  { id: 'replies', label: 'Reply Studio' },
  { id: 'validation', label: 'Validation' },
]

export default function App() {
  const [view, setView] = useState(() => (sessionStorage.getItem('zb_user') ? 'app' : 'landing'))
  const [user, setUser] = useState(() => {
    try {
      const saved = sessionStorage.getItem('zb_user')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })

  const [page, setPage] = useState('dashboard')
  const [health, setHealth] = useState(null)
  const [reviews, setReviews] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [threshold, setThreshold] = useState(0.7)
  const [busy, setBusy] = useState(false)
  const [banner, setBanner] = useState('')
  const [promptModal, setPromptModal] = useState(false)
  const [istTime, setIstTime] = useState('')

  const activeRole = user?.role || 'Operations Lead'
  const rolePolicy = getRolePolicy(activeRole)
  const allowedNav = NAV.filter((item) => rolePolicy.tabs.includes(item.id))

  const refreshAll = async () => {
    const [h, r, a] = await Promise.all([api.health(), api.getReviews(), api.getAnalytics()])
    setHealth(h)
    setReviews(r.reviews)
    setAnalytics(a)
  }

  useEffect(() => {
    if (view === 'app') {
      refreshAll().catch((err) => setBanner(`Backend unreachable: ${err.message}`))
    }
  }, [view])

  useEffect(() => {
    if (!rolePolicy.tabs.includes(page)) {
      setPage('dashboard')
    }
  }, [activeRole, page, rolePolicy.tabs])

  useEffect(() => {
    const tick = () => {
      const now = new Date()
      setIstTime(
        now.toLocaleTimeString('en-IN', {
          timeZone: 'Asia/Kolkata',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
          hour12: false,
        }) + ' IST',
      )
    }
    tick()
    const id = setInterval(tick, 1000)
    return () => clearInterval(id)
  }, [])

  const handleLogin = (sessionUser) => {
    sessionStorage.setItem('zb_user', JSON.stringify(sessionUser))
    setUser(sessionUser)
    setPage('dashboard')
    setBanner('')
    setView('app')
  }

  const handleSignOut = () => {
    sessionStorage.removeItem('zb_user')
    setUser(null)
    setView('landing')
  }

  if (view === 'landing') {
    return (
      <LandingPage
        onOpenLogin={() => setView('login')}
        onQuickDemo={() => handleLogin({ email: 'ops.jaipur@zaribazaar.demo', role: 'Operations Lead' })}
      />
    )
  }

  if (view === 'login') {
    return <LoginPage onBack={() => setView('landing')} onLoginSuccess={handleLogin} />
  }

  const runAction = async (fn) => {
    setBusy(true)
    setBanner('')
    try {
      const res = await fn()
      if (res?.message) setBanner(res.message)
      await refreshAll()
    } catch (err) {
      setBanner(`Error: ${err.message}`)
    } finally {
      setBusy(false)
    }
  }

  const pendingCount = analytics?.kpis?.pending_human_review || 0

  return (
    <div className="min-h-screen bg-[#2C0B07] p-3 sm:p-6 md:p-8 flex flex-col items-center">
      <div className="w-full max-w-[1340px] bg-[#F7F2EA] text-[#1F1410] shadow-2xl border border-[#4D1912] flex flex-col min-h-[calc(100vh-4rem)]">
        <header className="border-b border-[#1F1410]/15 px-5 sm:px-8 py-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setView('landing')}
              className="w-8 h-8 border border-[#1F1410]/25 flex items-center justify-center hover:bg-[#D94114] hover:text-[#F7F2EA] hover:border-[#D94114] transition-colors cursor-pointer"
              title="Back to Landing Showcase"
            >
              <Home className="w-4 h-4" />
            </button>
            <span className="inline-flex items-center gap-1.5 text-[10px] uppercase tracking-[0.18em] px-2.5 py-1 bg-[#F3ECE0] border border-[#1F1410]/15 text-[#1F1410] font-semibold">
              <Shield className="w-3 h-3 text-[#D94114]" />
              {activeRole}
            </span>
          </div>

          <button onClick={() => setPage('dashboard')} className="text-center cursor-pointer group">
            <span className="font-editorial italic text-2xl sm:text-3xl tracking-tight text-[#1F1410] group-hover:text-[#D94114] transition-colors">
              ZariBazaar
            </span>
          </button>

          <div className="flex items-center gap-2.5">
            {rolePolicy.canViewPrompts && (
              <button
                onClick={() => setPromptModal(true)}
                className="inline-flex items-center gap-1.5 text-[11px] uppercase tracking-[0.16em] font-semibold px-3 py-2 border border-[#1F1410]/30 hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
              >
                <Sparkles className="w-3.5 h-3.5 text-[#D94114]" />
                {rolePolicy.canEditPrompts ? 'Prompt Lab (Edit)' : 'Prompt Lab (View)'}
              </button>
            )}
            {rolePolicy.canExportXlsx && (
              <a
                href={api.getExportXlsxUrl()}
                className="text-[11px] uppercase tracking-[0.16em] font-semibold px-3.5 py-2 bg-[#D94114] text-[#F7F2EA] hover:bg-[#B8320B] transition-colors"
              >
                Export XLSX
              </a>
            )}
            <button
              onClick={handleSignOut}
              className="inline-flex items-center gap-1 text-[11px] uppercase tracking-[0.14em] px-2.5 py-2 border border-[#1F1410]/20 text-[#6B4F43] hover:text-[#D94114] cursor-pointer"
              title="Sign Out / Switch Role"
            >
              <LogOut className="w-3.5 h-3.5" />
            </button>
          </div>
        </header>

        <nav className="border-b border-[#1F1410]/15 px-5 sm:px-8 py-2.5 flex items-center justify-between gap-4 overflow-x-auto bg-[#F3ECE0]">
          <div className="flex items-center gap-5 sm:gap-7">
            {allowedNav.map((item) => {
              const active = page === item.id
              return (
                <button
                  key={item.id}
                  onClick={() => setPage(item.id)}
                  className={`inline-flex items-center gap-2 text-xs uppercase tracking-[0.15em] whitespace-nowrap py-1 transition-colors cursor-pointer border-b-2 ${
                    active
                      ? 'border-[#D94114] text-[#D94114] font-semibold'
                      : 'border-transparent text-[#5E473E] hover:text-[#1F1410]'
                  }`}
                >
                  <span className={`w-1.5 h-1.5 rounded-full ${active ? 'bg-[#D94114]' : 'bg-[#1F1410]/30'}`} />
                  {item.label}
                  {item.id === 'human-review' && pendingCount > 0 && (
                    <span className="ml-0.5 px-1.5 py-0.5 text-[10px] font-bold bg-[#D94114] text-[#F7F2EA] rounded-full">
                      {pendingCount}
                    </span>
                  )}
                </button>
              )
            })}
          </div>
          <span className="hidden lg:inline text-[11px] font-mono-code text-[#6B4F43] whitespace-nowrap">
            {istTime}
          </span>
        </nav>

        <div className="border-b border-[#1F1410]/10 px-5 sm:px-8 py-1.5 bg-[#FBF8F2] text-[11px] text-[#6B4F43] flex flex-wrap items-center justify-between gap-2">
          <span>
            <strong className="text-[#1F1410]">Role Scope:</strong> {rolePolicy.summary}
          </span>
          <button onClick={handleSignOut} className="underline text-[#D94114] font-medium cursor-pointer">
            Switch Role
          </button>
        </div>

        <main className="flex-1 px-5 sm:px-8 py-6 space-y-6">
          {banner && (
            <div className="border-l-4 border-[#D94114] bg-[#EFE5D6] px-4 py-3 text-xs font-medium text-[#2C0B07] flex items-center justify-between">
              <span>{banner}</span>
              <button onClick={() => setBanner('')} className="text-[10px] uppercase tracking-wider underline cursor-pointer">
                Dismiss
              </button>
            </div>
          )}

          {page === 'dashboard' && (
            <DashboardPage
              analytics={analytics}
              health={health}
              rolePolicy={rolePolicy}
              busy={busy}
              onClean={() => runAction(() => api.runClean())}
              onAnalyze={() => runAction(() => api.runAnalyze(threshold))}
              onNavigate={setPage}
            />
          )}
          {page === 'reviews' && rolePolicy.canEditData && (
            <ReviewsPage
              reviews={reviews}
              busy={busy}
              onUpload={(file) => runAction(() => api.uploadReviews(file))}
              onAddReview={(payload) => runAction(() => api.addReview(payload))}
              onReloadSample={() => runAction(() => api.loadSample())}
              onClean={() => runAction(() => api.runClean())}
            />
          )}
          {page === 'analysis' && rolePolicy.canRunPipeline && (
            <AnalysisPage
              reviews={reviews}
              analytics={analytics}
              threshold={threshold}
              setThreshold={setThreshold}
              busy={busy}
              onAnalyze={() => runAction(() => api.runAnalyze(threshold))}
            />
          )}
          {page === 'human-review' && rolePolicy.canReviewHuman && (
            <HumanReviewPage
              reviews={reviews}
              onSubmitDecision={(id, decision) => runAction(() => api.submitHumanReview(id, decision))}
            />
          )}
          {page === 'analytics' && <AnalyticsPage analytics={analytics} />}
          {page === 'replies' && rolePolicy.canApproveReplies && (
            <RepliesPage
              reviews={reviews}
              onSaveReply={(id, payload) => runAction(() => api.updateReply(id, payload))}
            />
          )}
          {page === 'validation' && <ValidationPage />}
        </main>

        <footer className="border-t border-[#1F1410]/15 px-5 sm:px-8 py-3 flex flex-wrap items-center justify-between gap-2 text-[11px] uppercase tracking-[0.14em] text-[#6B4F43] bg-[#F3ECE0]">
          <span>Signed in: {user?.email || 'Demo'} ({activeRole})</span>
          <span>Jaipur, Rajasthan • {istTime}</span>
          <span>
            Engine:{' '}
            {health?.api_key_configured ? `${health.llm_provider} (${health.llm_model})` : 'Local Rule Demo'}
          </span>
        </footer>
      </div>

      <PromptLabModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        canEdit={rolePolicy.canEditPrompts}
        roleName={activeRole}
      />
    </div>
  )
}
