import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { ShieldCheck, Play, ArrowUpRight, AlertTriangle, CheckCircle2, FileSpreadsheet } from 'lucide-react'

export default function DashboardPage({ analytics, health, rolePolicy, busy, onClean, onAnalyze, onNavigate }) {
  const kpis = analytics?.kpis || {
    total_reviews: 0,
    cleaned_reviews: 0,
    pii_redacted_reviews: 0,
    analyzed_reviews: 0,
    pending_human_review: 0,
    count_mismatches: 0,
  }

  const chartData = (analytics?.verification_table || [])
    .filter((row) => row.formula_count > 0)
    .map((row) => ({ name: row.category, count: row.formula_count }))

  const topArtisan = (analytics?.artisan_rankings || []).find((r) => r.total_complaints > 0)

  return (
    <div className="space-y-8">
      {/* Editorial Poster Hero inspired by Heritage Art & Terracotta UI */}
      <section className="border border-[#1F1410]/15 bg-[#FBF8F2] p-6 sm:p-10 relative overflow-hidden">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-2 hidden lg:block text-[10px] uppercase tracking-[0.2em] text-[#6B4F43] leading-relaxed">
            JAIPUR
            <br />
            HANDICRAFT
            <br />
            INSIGHTS
          </div>

          <div className="lg:col-span-8 text-center space-y-3">
            <p className="text-[11px] uppercase tracking-[0.25em] text-[#6B4F43]">
              Hinglish Review &amp; Complaint Intelligence
            </p>
            <h2 className="font-editorial text-4xl sm:text-5xl md:text-6xl leading-[0.95] tracking-tight text-[#D94114] uppercase">
              The Voice
              <br />
              <span className="italic font-normal text-[#1F1410]">Behind</span> Every Craft
            </h2>
            <p className="text-xs sm:text-sm text-[#5E473E] max-w-xl mx-auto pt-2">
              Four-stage prompt workflow: anonymise PII, classify complaints with confidence scoring, verify counts
              against Excel formulas, and surface top quality issues per artisan group.
            </p>
          </div>

          <div className="lg:col-span-2 hidden lg:block text-right text-[10px] uppercase tracking-[0.2em] text-[#6B4F43] leading-relaxed">
            SCALE
            <br />
            1,200 / MO
            <br />
            {health?.api_key_configured ? 'LIVE LLM' : 'DEMO ENGINE'}
          </div>
        </div>

        {/* Bottom Accent Exhibition Bar (Image 1 orange CTA block) */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-12 border border-[#1F1410]/15">
          <div className="md:col-span-6 bg-[#D94114] text-[#F7F2EA] p-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-editorial text-xl leading-tight">
                Current <span className="italic">Pipeline Run</span>
              </p>
              <p className="text-[11px] text-[#F7F2EA]/85 mt-1 uppercase tracking-[0.14em]">
                {kpis.total_reviews} Synthetic Reviews Ready • 5 Artisan Groups
              </p>
            </div>
            {rolePolicy.canRunPipeline ? (
              <button
                onClick={onAnalyze}
                disabled={busy}
                className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#F7F2EA] text-[#1F1410] text-xs font-bold uppercase tracking-[0.15em] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors disabled:opacity-50 cursor-pointer"
              >
                <Play className="w-3.5 h-3.5" />
                {busy ? 'Running...' : 'Run 4 Stages'}
              </button>
            ) : (
              <button
                onClick={() => onNavigate('human-review')}
                className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#F7F2EA] text-[#1F1410] text-xs font-bold uppercase tracking-[0.15em] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
              >
                Review Queue <ArrowUpRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <div className="md:col-span-6 bg-[#F3ECE0] p-5 flex flex-wrap items-center justify-between gap-3">
            {rolePolicy.canRunPipeline ? (
              <button
                onClick={onClean}
                disabled={busy}
                className="inline-flex items-center gap-2 px-4 py-2.5 border border-[#1F1410]/30 text-xs font-semibold uppercase tracking-[0.14em] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors disabled:opacity-50 cursor-pointer"
              >
                <ShieldCheck className="w-4 h-4 text-[#D94114]" /> Stage 1: Clean PII
              </button>
            ) : (
              <button
                onClick={() => onNavigate('replies')}
                className="inline-flex items-center gap-2 px-4 py-2.5 border border-[#1F1410]/30 text-xs font-semibold uppercase tracking-[0.14em] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
              >
                Open Reply Studio <ArrowUpRight className="w-4 h-4 text-[#D94114]" />
              </button>
            )}
            <button
              onClick={() => onNavigate('analytics')}
              className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.14em] text-[#1F1410] hover:text-[#D94114] cursor-pointer"
            >
              {topArtisan ? `Top Issue: ${topArtisan.artisan_group}` : 'View Artisan Insights'}
              <ArrowUpRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </section>

      {/* Hairline 1px Architectural KPI Grid */}
      <section className="grid grid-cols-2 lg:grid-cols-4 border-t border-l border-[#1F1410]/15">
        <KpiCell label="Loaded Reviews" value={kpis.total_reviews} sub="Hindi + English synthetic" />
        <KpiCell
          label="PII Redacted"
          value={kpis.pii_redacted_reviews}
          sub={`${kpis.cleaned_reviews} reviews cleaned`}
          highlight
        />
        <KpiCell
          label="Human Queue"
          value={kpis.pending_human_review}
          sub={rolePolicy.canReviewHuman ? 'Confidence < 70% routed' : 'QA Reviewer restricted'}
          onClick={rolePolicy.canReviewHuman ? () => onNavigate('human-review') : undefined}
        />
        <KpiCell
          label="Formula Check"
          value={kpis.analyzed_reviews > 0 ? `${kpis.count_mismatches} Mismatch` : 'Pending'}
          sub="AI vs COUNTIF recount"
        />
      </section>

      {/* Main Editorial Split: Chart + Luminous Terracotta Gate Panel (Image 2 mood) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 border border-[#1F1410]/15 bg-[#FBF8F2] p-6">
          <div className="flex items-center justify-between border-b border-[#1F1410]/10 pb-3 mb-5">
            <div>
              <h3 className="font-editorial text-2xl text-[#1F1410]">Complaint Distribution</h3>
              <p className="text-[11px] uppercase tracking-[0.15em] text-[#6B4F43] mt-0.5">
                Stage 3 Verified Counts across Categories
              </p>
            </div>
            <button
              onClick={() => onNavigate(rolePolicy.canEditPrompts ? 'analysis' : 'validation')}
              className="text-[11px] uppercase tracking-[0.16em] text-[#D94114] font-semibold hover:underline cursor-pointer"
            >
              {rolePolicy.tabs.includes('analysis') ? 'Inspect JSON →' : 'View Audit →'}
            </button>
          </div>

          {chartData.length === 0 ? (
            <div className="h-64 flex flex-col items-center justify-center text-[#6B4F43] text-sm">
              <FileSpreadsheet className="w-8 h-8 mb-2 text-[#D94114]/60" />
              Click <strong className="mx-1 text-[#1F1410]">Run 4 Stages</strong> above to classify and chart reviews.
            </div>
          ) : (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 28 }}>
                  <CartesianGrid strokeDasharray="2 4" stroke="#1F141020" />
                  <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#4A362E' }} angle={-15} textAnchor="end" interval={0} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#4A362E' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#1F1410',
                      border: 'none',
                      color: '#F7F2EA',
                      fontSize: '12px',
                    }}
                  />
                  <Bar dataKey="count" fill="#D94114" radius={[2, 2, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        {/* Burnt Terracotta Architectural Panel inspired by Image 2 */}
        <div
          className="lg:col-span-4 text-[#F7F2EA] p-6 flex flex-col justify-between border border-[#5A1D0A]"
          style={{
            background: 'radial-gradient(circle at 80% 25%, #D95B1E 0%, #9E3407 48%, #591A06 100%)',
          }}
        >
          <div>
            <p className="text-[10px] uppercase tracking-[0.22em] text-[#F7F2EA]/75">Validation Architecture</p>
            <h3 className="font-editorial text-2xl mt-1 leading-snug">
              Four Gates, <span className="italic">Zero Blind Trust</span>
            </h3>
          </div>

          <div className="space-y-3 my-6">
            <GateItem title="Gate 1 • PII Strip" done={kpis.cleaned_reviews > 0} desc="Names, phones & orders masked" />
            <GateItem title="Gate 2 • JSON Schema" done={kpis.analyzed_reviews > 0} desc="Strict typed extraction" />
            <GateItem
              title="Human-in-the-Loop"
              done={kpis.analyzed_reviews > 0 && kpis.pending_human_review === 0}
              pending={kpis.pending_human_review > 0}
              desc={`${kpis.pending_human_review} pending check`}
            />
            <GateItem title="Gate 3 • COUNTIF Check" done={kpis.analyzed_reviews > 0} desc="Spreadsheet parity verified" />
          </div>

          <button
            onClick={() => onNavigate(rolePolicy.canReviewHuman ? 'human-review' : 'validation')}
            className="w-full py-2.5 border border-[#F7F2EA]/40 text-[11px] uppercase tracking-[0.18em] font-semibold hover:bg-[#F7F2EA] hover:text-[#2C0B07] transition-colors cursor-pointer"
          >
            {rolePolicy.canReviewHuman ? 'Open Human Review Queue' : 'View Validation Evidence'}
          </button>
        </div>
      </section>
    </div>
  )
}

function KpiCell({ label, value, sub, highlight, onClick }) {
  return (
    <div
      onClick={onClick}
      className={`border-r border-b border-[#1F1410]/15 bg-[#FBF8F2] p-5 ${
        onClick ? 'cursor-pointer hover:bg-[#F3ECE0] transition-colors' : ''
      }`}
    >
      <p className="text-[10px] uppercase tracking-[0.2em] text-[#6B4F43]">{label}</p>
      <p className={`font-editorial text-3xl sm:text-4xl mt-2 ${highlight ? 'text-[#D94114]' : 'text-[#1F1410]'}`}>
        {value}
      </p>
      <p className="text-xs text-[#6B4F43] mt-1">{sub}</p>
    </div>
  )
}

function GateItem({ title, done, pending, desc }) {
  return (
    <div className="flex items-start gap-3 border-b border-[#F7F2EA]/15 pb-2.5 last:border-none">
      {pending ? (
        <AlertTriangle className="w-4 h-4 text-amber-300 mt-0.5 shrink-0" />
      ) : (
        <CheckCircle2 className={`w-4 h-4 mt-0.5 shrink-0 ${done ? 'text-emerald-300' : 'text-[#F7F2EA]/35'}`} />
      )}
      <div>
        <p className="text-xs font-semibold tracking-wide">{title}</p>
        <p className="text-[11px] text-[#F7F2EA]/75">{desc}</p>
      </div>
    </div>
  )
}
