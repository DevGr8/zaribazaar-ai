import { useEffect, useState } from 'react'
import { Play, Code2, CheckCircle2 } from 'lucide-react'
import Pagination from '../components/Pagination'

export default function AnalysisPage({ reviews, analytics, threshold, setThreshold, busy, onAnalyze }) {
  const [selectedJson, setSelectedJson] = useState(null)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)

  const analyzed = reviews.filter((r) => r.stage2)

  useEffect(() => {
    setPage(1)
  }, [analyzed.length])

  const paginated = analyzed.slice((page - 1) * pageSize, page * pageSize)

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#1F1410]/15 pb-4">
        <div>
          <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Stages 02 &amp; 03 • Prompt Chain</p>
          <h2 className="font-editorial text-3xl text-[#1F1410] mt-1">Classification, Confidence &amp; Count Verification</h2>
          <p className="text-xs text-[#6B4F43] mt-1">
            Items scoring below the confidence threshold route automatically to Human Review.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2 bg-[#FBF8F2] border border-[#1F1410]/20 px-3 py-1.5">
            <label className="text-[11px] uppercase tracking-[0.12em] text-[#5E473E]">Threshold:</label>
            <input
              type="range"
              min="0.5"
              max="0.95"
              step="0.05"
              value={threshold}
              onChange={(e) => setThreshold(parseFloat(e.target.value))}
              className="accent-[#D94114]"
            />
            <span className="text-xs font-bold text-[#D94114] w-9">{Math.round(threshold * 100)}%</span>
          </div>
          <button
            onClick={onAnalyze}
            disabled={busy}
            className="inline-flex items-center gap-2 px-4 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#D94114] text-[#F7F2EA] hover:bg-[#B8320B] disabled:opacity-50 cursor-pointer"
          >
            <Play className="w-3.5 h-3.5" /> {busy ? 'Analyzing...' : 'Run Stages 2–4'}
          </button>
        </div>
      </div>

      {analyzed.length > 0 && (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-5">
          <div className="flex items-center justify-between border-b border-[#1F1410]/10 pb-3 mb-3">
            <h3 className="font-editorial text-xl text-[#1F1410]">Stage 3: AI Count vs. Verified Formula Recount</h3>
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-900">
              <CheckCircle2 className="w-4 h-4" /> Recounted on {analyzed.length} reviews
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#F3ECE0] text-[#5E473E] uppercase tracking-[0.14em] text-[10px]">
                <tr>
                  <th className="px-3 py-2.5">Category</th>
                  <th className="px-3 py-2.5">AI Count</th>
                  <th className="px-3 py-2.5">Verified Count</th>
                  <th className="px-3 py-2.5">Delta</th>
                  <th className="px-3 py-2.5">Gate 3 Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F1410]/10">
                {(analytics?.verification_table || []).map((row) => (
                  <tr key={row.category}>
                    <td className="px-3 py-2.5 font-semibold text-[#1F1410]">{row.category}</td>
                    <td className="px-3 py-2.5">{row.ai_count}</td>
                    <td className="px-3 py-2.5 font-bold">{row.formula_count}</td>
                    <td className="px-3 py-2.5 font-mono-code">{row.difference}</td>
                    <td className="px-3 py-2.5">
                      <span
                        className={`px-2 py-0.5 text-[10px] uppercase tracking-wider font-semibold ${
                          row.difference === 0 ? 'bg-emerald-900/10 text-emerald-900' : 'bg-[#D94114]/15 text-[#B8320B]'
                        }`}
                      >
                        {row.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="border border-[#1F1410]/15 bg-[#FBF8F2] overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#F3ECE0] border-b border-[#1F1410]/15 text-[10px] uppercase tracking-[0.16em] text-[#5E473E]">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Artisan</th>
                <th className="px-4 py-3">Language</th>
                <th className="px-4 py-3">Confidence</th>
                <th className="px-4 py-3">Gate Route</th>
                <th className="px-4 py-3">Contract</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F1410]/10">
              {paginated.map((r) => (
                <tr key={r.review_id} className="hover:bg-[#F3ECE0]/60">
                  <td className="px-4 py-3 font-mono-code text-xs text-[#6B4F43]">{r.review_id}</td>
                  <td className="px-4 py-3 font-semibold text-[#1F1410]">{r.final_category || r.stage2.category}</td>
                  <td className="px-4 py-3 text-[#4A362E]">{r.final_artisan_group || r.stage2.artisan_group}</td>
                  <td className="px-4 py-3 text-xs text-[#6B4F43]">{r.stage2.language}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`font-semibold text-xs px-2 py-0.5 ${
                        r.stage2.confidence >= threshold
                          ? 'bg-emerald-900/10 text-emerald-900'
                          : 'bg-[#D94114]/15 text-[#B8320B]'
                      }`}
                    >
                      {Math.round(r.stage2.confidence * 100)}%
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <span
                      className={`px-2 py-0.5 text-[11px] uppercase tracking-wider ${
                        r.human_status === 'Pending'
                          ? 'bg-[#D94114] text-[#F7F2EA] font-semibold'
                          : 'bg-[#EFE5D6] text-[#5E473E]'
                      }`}
                    >
                      {r.human_status}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <button
                      onClick={() => setSelectedJson(r)}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-[#D94114] hover:underline cursor-pointer"
                    >
                      <Code2 className="w-3.5 h-3.5" /> JSON
                    </button>
                  </td>
                </tr>
              ))}
              {analyzed.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-4 py-10 text-center text-[#6B4F43] text-sm">
                    No analyzed reviews yet. Click <strong>Run Stages 2–4</strong> above.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        <Pagination
          totalItems={analyzed.length}
          page={page}
          pageSize={pageSize}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
        />
      </div>

      {selectedJson && (
        <div className="fixed inset-0 bg-[#1F1410]/65 flex items-center justify-center p-4 z-50" onClick={() => setSelectedJson(null)}>
          <div className="bg-[#F7F2EA] border border-[#1F1410]/30 max-w-lg w-full p-6 space-y-3 shadow-2xl" onClick={(e) => e.stopPropagation()}>
            <div className="flex justify-between items-center border-b border-[#1F1410]/15 pb-2">
              <h4 className="font-editorial text-xl text-[#1F1410]">Interface Contract ({selectedJson.review_id})</h4>
              <button onClick={() => setSelectedJson(null)} className="text-xs uppercase tracking-wider text-[#6B4F43] hover:text-[#D94114] cursor-pointer">
                Close
              </button>
            </div>
            <pre className="bg-[#1F1410] text-[#F3D5B5] font-mono-code text-xs p-4 overflow-auto max-h-80">
              {JSON.stringify({ stage1: selectedJson.stage1, stage2: selectedJson.stage2 }, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  )
}
