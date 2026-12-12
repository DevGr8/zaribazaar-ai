import { useEffect, useRef, useState } from 'react'
import { Upload, RotateCcw, ShieldCheck, Search, PlusCircle, FileUp } from 'lucide-react'
import { ALLOWED_ARTISAN_GROUPS } from '../api'
import Pagination from '../components/Pagination'

export default function ReviewsPage({ reviews, busy, onUpload, onAddReview, onReloadSample, onClean }) {
  const fileRef = useRef(null)
  const [query, setQuery] = useState('')
  const [onlyPii, setOnlyPii] = useState(false)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const [dragging, setDragging] = useState(false)
  const [showManual, setShowManual] = useState(false)

  const [artisanGroup, setArtisanGroup] = useState('Blue Pottery')
  const [product, setProduct] = useState('Jaipur Tea Mug')
  const [rating, setRating] = useState(2)
  const [rawReview, setRawReview] = useState('')

  const filtered = reviews.filter((r) => {
    if (onlyPii && !r.stage1?.pii_detected) return false
    if (!query.trim()) return true
    const q = query.toLowerCase()
    return (
      r.review_id.toLowerCase().includes(q) ||
      r.raw_review.toLowerCase().includes(q) ||
      r.artisan_group.toLowerCase().includes(q)
    )
  })

  useEffect(() => {
    setPage(1)
  }, [query, onlyPii, reviews.length])

  const paginated = filtered.slice((page - 1) * pageSize, page * pageSize)

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files?.[0]
    if (file) onUpload(file)
  }

  const handleManualSubmit = async (e) => {
    e.preventDefault()
    if (!rawReview.trim()) return
    await onAddReview({
      artisan_group: artisanGroup,
      product,
      rating: Number(rating),
      raw_review: rawReview,
    })
    setRawReview('')
    setShowManual(false)
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[#1F1410]/15 pb-4">
        <div>
          <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Stage 01 • Privacy Gate</p>
          <h2 className="font-editorial text-3xl text-[#1F1410] mt-1">Reviews &amp; PII Anonymisation</h2>
          <p className="text-xs text-[#6B4F43] mt-1">
            Drag &amp; drop CSV/XLSX files, add a review manually, or use the 110 synthetic reviews.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setShowManual((v) => !v)}
            disabled={busy}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs uppercase tracking-[0.14em] font-semibold border border-[#1F1410]/30 bg-[#FBF8F2] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
          >
            <PlusCircle className="w-3.5 h-3.5 text-[#D94114]" /> {showManual ? 'Close Form' : 'Add Manually'}
          </button>
          <button
            onClick={onReloadSample}
            disabled={busy}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs uppercase tracking-[0.14em] font-semibold border border-[#1F1410]/30 bg-[#FBF8F2] hover:bg-[#1F1410] hover:text-[#F7F2EA] transition-colors cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Reload 110
          </button>
          <button
            onClick={onClean}
            disabled={busy}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#D94114] text-[#F7F2EA] hover:bg-[#B8320B] transition-colors cursor-pointer"
          >
            <ShieldCheck className="w-3.5 h-3.5" /> Run Stage 1 Clean
          </button>
        </div>
      </div>

      {/* Drag & Drop Pick-and-Drop Zone */}
      <div
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        onClick={() => fileRef.current?.click()}
        className={`border-2 border-dashed p-5 text-center transition-colors cursor-pointer ${
          dragging
            ? 'border-[#D94114] bg-[#D94114]/10'
            : 'border-[#1F1410]/25 bg-[#FBF8F2] hover:border-[#D94114]/70 hover:bg-[#F3ECE0]'
        }`}
      >
        <input
          ref={fileRef}
          type="file"
          accept=".csv,.xlsx,.xls"
          className="hidden"
          onChange={(e) => {
            if (e.target.files?.[0]) onUpload(e.target.files[0])
            e.target.value = ''
          }}
        />
        <div className="flex flex-col items-center gap-1.5">
          <FileUp className={`w-6 h-6 ${dragging ? 'text-[#D94114]' : 'text-[#6B4F43]'}`} />
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-[#1F1410]">
            {dragging ? 'Drop your CSV or Excel file here' : 'Drag & Drop CSV / XLSX here, or click to pick a file'}
          </p>
          <p className="text-[11px] text-[#6B4F43]">
            Needs at least a <code className="font-mono-code bg-[#EFE5D6] px-1">raw_review</code> column (optional:{' '}
            <code className="font-mono-code bg-[#EFE5D6] px-1">artisan_group</code>,{' '}
            <code className="font-mono-code bg-[#EFE5D6] px-1">product</code>,{' '}
            <code className="font-mono-code bg-[#EFE5D6] px-1">rating</code>).
          </p>
        </div>
      </div>

      {/* Manual Review Entry Panel */}
      {showManual && (
        <form onSubmit={handleManualSubmit} className="border border-[#D94114]/40 bg-[#FBF8F2] p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#1F1410]/10 pb-2">
            <h3 className="font-editorial text-xl text-[#1F1410]">Add Single Customer Review Manually</h3>
            <button
              type="button"
              onClick={() =>
                setRawReview(
                  'My name is Ananya Verma, phone 9876501234, order ZB-9921. Maine Blue Pottery mug order kiya tha par corner toot kar aaya.',
                )
              }
              className="text-[11px] uppercase tracking-[0.12em] text-[#D94114] font-semibold hover:underline cursor-pointer"
            >
              Fill Hinglish + PII Demo Sample
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Artisan Group</label>
              <select
                value={artisanGroup}
                onChange={(e) => setArtisanGroup(e.target.value)}
                className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
              >
                {ALLOWED_ARTISAN_GROUPS.map((g) => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Product</label>
              <input
                value={product}
                onChange={(e) => setProduct(e.target.value)}
                className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
                placeholder="e.g. Jaipur Tea Mug"
              />
            </div>
            <div>
              <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">Rating (1–5)</label>
              <select
                value={rating}
                onChange={(e) => setRating(Number(e.target.value))}
                className="w-full text-sm border border-[#1F1410]/25 px-3 py-2 bg-white"
              >
                {[1, 2, 3, 4, 5].map((n) => (
                  <option key={n} value={n}>{n} Star{n > 1 ? 's' : ''}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-[10px] uppercase tracking-[0.16em] text-[#6B4F43] mb-1">
              Raw Customer Review (Hindi + English)
            </label>
            <textarea
              rows={2}
              required
              value={rawReview}
              onChange={(e) => setRawReview(e.target.value)}
              placeholder="Type or paste a Hinglish customer review (even with synthetic name/phone/order ID to test Stage 1 PII stripping)..."
              className="w-full text-sm border border-[#1F1410]/25 p-3 bg-white focus:outline-none focus:border-[#D94114]"
            />
          </div>

          <div className="flex justify-end gap-2">
            <button
              type="submit"
              disabled={busy || !rawReview.trim()}
              className="inline-flex items-center gap-1.5 px-4 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#1F1410] text-[#F7F2EA] hover:bg-[#D94114] transition-colors disabled:opacity-50 cursor-pointer"
            >
              <Upload className="w-3.5 h-3.5" /> Add to Dataset
            </button>
          </div>
        </form>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-[#6B4F43] absolute left-3 top-2.5" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search ID, artisan group, or text..."
            className="w-full pl-9 pr-3 py-2 text-sm bg-[#FBF8F2] border border-[#1F1410]/20 focus:outline-none focus:border-[#D94114]"
          />
        </div>
        <label className="inline-flex items-center gap-2 text-xs uppercase tracking-[0.12em] text-[#5E473E] cursor-pointer">
          <input type="checkbox" checked={onlyPii} onChange={(e) => setOnlyPii(e.target.checked)} className="accent-[#D94114]" />
          Show only PII-redacted rows
        </label>
      </div>

      <div className="border border-[#1F1410]/15 bg-[#FBF8F2] overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-[#F3ECE0] border-b border-[#1F1410]/15 text-[10px] uppercase tracking-[0.16em] text-[#5E473E]">
              <tr>
                <th className="px-4 py-3">ID</th>
                <th className="px-4 py-3">Artisan &amp; Product</th>
                <th className="px-4 py-3">Raw Review</th>
                <th className="px-4 py-3">Stage 1 Cleaned Text</th>
                <th className="px-4 py-3">Gate 1 (PII)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#1F1410]/10">
              {paginated.map((r) => (
                <tr key={r.review_id} className="hover:bg-[#F3ECE0]/60">
                  <td className="px-4 py-3 font-mono-code text-xs text-[#6B4F43] whitespace-nowrap">{r.review_id}</td>
                  <td className="px-4 py-3 whitespace-nowrap">
                    <div className="font-semibold text-[#1F1410]">{r.artisan_group}</div>
                    <div className="text-xs text-[#6B4F43]">{r.product}</div>
                  </td>
                  <td className="px-4 py-3 text-[#4A362E] max-w-xs">{r.raw_review}</td>
                  <td className="px-4 py-3 text-[#1F1410] max-w-xs">
                    {r.stage1 ? r.stage1.cleaned_text : <span className="text-[#6B4F43]/60 italic">Not cleaned yet</span>}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap">
                    {!r.stage1 ? (
                      <span className="px-2.5 py-1 text-[11px] uppercase tracking-wider bg-[#EFE5D6] text-[#6B4F43]">Pending</span>
                    ) : r.stage1.pii_detected ? (
                      <span className="px-2.5 py-1 text-[11px] uppercase tracking-wider bg-[#D94114]/15 text-[#B8320B] font-semibold">
                        Redacted: {r.stage1.pii_types.join(', ')}
                      </span>
                    ) : (
                      <span className="px-2.5 py-1 text-[11px] uppercase tracking-wider bg-emerald-900/10 text-emerald-900 font-semibold">
                        Clean
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <Pagination
          totalItems={filtered.length}
          page={page}
          pageSize={pageSize}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
        />
      </div>
    </div>
  )
}
