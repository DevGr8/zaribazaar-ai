import { useState } from 'react'
import { Check, AlertCircle } from 'lucide-react'
import { ALLOWED_ARTISAN_GROUPS, ALLOWED_CATEGORIES } from '../api'

export default function HumanReviewPage({ reviews, onSubmitDecision }) {
  const queue = reviews.filter((r) => r.stage2 && (r.stage2.needs_human_review || r.human_status === 'Pending'))
  const pending = queue.filter((r) => r.human_status === 'Pending')
  const resolved = queue.filter((r) => r.human_status !== 'Pending')

  return (
    <div className="space-y-6">
      <div className="border-b border-[#1F1410]/15 pb-4">
        <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Human-in-the-Loop</p>
        <h2 className="font-editorial text-3xl text-[#1F1410] mt-1">Low-Confidence Verification Queue</h2>
        <p className="text-xs text-[#6B4F43] mt-1">
          Reviews scoring below 70% confidence or marked unclear wait here for human verification before updating rankings.
        </p>
      </div>

      {pending.length === 0 ? (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-10 text-center text-[#6B4F43] text-sm">
          {reviews.some((r) => r.stage2)
            ? 'All flagged reviews have been verified by a human reviewer.'
            : 'Run 4-Stage Analysis first to populate low-confidence items.'}
        </div>
      ) : (
        <div className="space-y-4">
          {pending.map((r) => (
            <ReviewCard key={r.review_id} review={r} onSubmit={onSubmitDecision} />
          ))}
        </div>
      )}

      {resolved.length > 0 && (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-5">
          <h3 className="font-editorial text-xl text-[#1F1410] mb-3">Recently Verified ({resolved.length})</h3>
          <div className="space-y-2 text-xs">
            {resolved.map((r) => (
              <div key={r.review_id} className="flex flex-wrap justify-between gap-2 p-3 bg-[#F3ECE0] border border-[#1F1410]/10">
                <span>
                  <strong className="font-mono-code">{r.review_id}</strong>: {r.stage1?.cleaned_text}
                </span>
                <span className="font-semibold text-emerald-900">
                  {r.human_status}: {r.final_category} ({r.final_artisan_group})
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function ReviewCard({ review, onSubmit }) {
  const [cat, setCat] = useState(review.final_category || review.stage2.category)
  const [artisan, setArtisan] = useState(review.final_artisan_group || review.stage2.artisan_group)
  const [notes, setNotes] = useState('')

  const isOverride = cat !== review.stage2.category || artisan !== review.stage2.artisan_group

  return (
    <div className="border border-[#D94114]/40 bg-[#FBF8F2] p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <AlertCircle className="w-4 h-4 text-[#D94114]" />
          <span className="font-mono-code text-xs font-semibold text-[#1F1410]">{review.review_id}</span>
          <span className="text-[11px] uppercase tracking-wider px-2.5 py-0.5 bg-[#D94114]/15 text-[#B8320B] font-semibold">
            Confidence: {Math.round(review.stage2.confidence * 100)}%
          </span>
        </div>
        <span className="text-xs text-[#6B4F43]">AI Suggestion: {review.stage2.category}</span>
      </div>

      <p className="text-sm text-[#1F1410] bg-[#F3ECE0] p-3.5 border-l-2 border-[#D94114]">
        {review.stage1?.cleaned_text || review.raw_review}
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div>
          <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Final Category</label>
          <select
            value={cat}
            onChange={(e) => setCat(e.target.value)}
            className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
          >
            {ALLOWED_CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Artisan Group</label>
          <select
            value={artisan}
            onChange={(e) => setArtisan(e.target.value)}
            className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
          >
            {ALLOWED_ARTISAN_GROUPS.map((g) => (
              <option key={g} value={g}>{g}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Audit Note</label>
          <input
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Optional reviewer note"
            className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
          />
        </div>
      </div>

      <div className="flex justify-end">
        <button
          onClick={() =>
            onSubmit(review.review_id, {
              final_category: cat,
              final_artisan_group: artisan,
              action: isOverride ? 'Overridden' : 'Approved',
              human_notes: notes,
            })
          }
          className="inline-flex items-center gap-1.5 px-4 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#1F1410] text-[#F7F2EA] hover:bg-[#D94114] transition-colors cursor-pointer"
        >
          <Check className="w-4 h-4" /> {isOverride ? 'Save Override' : 'Approve AI Classification'}
        </button>
      </div>
    </div>
  )
}
