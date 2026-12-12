import { ChevronLeft, ChevronRight } from 'lucide-react'

export default function Pagination({
  totalItems,
  page,
  pageSize,
  onPageChange,
  onPageSizeChange,
  pageSizeOptions = [10, 20, 50],
}) {
  if (totalItems === 0) return null

  const totalPages = Math.max(1, Math.ceil(totalItems / pageSize))
  const safePage = Math.min(page, totalPages)
  const startIdx = (safePage - 1) * pageSize + 1
  const endIdx = Math.min(totalItems, safePage * pageSize)

  const pageNumbers = []
  for (let i = 1; i <= totalPages; i += 1) {
    if (i === 1 || i === totalPages || Math.abs(i - safePage) <= 1) {
      pageNumbers.push(i)
    } else if (pageNumbers[pageNumbers.length - 1] !== '...') {
      pageNumbers.push('...')
    }
  }

  return (
    <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 bg-[#F3ECE0] border-t border-[#1F1410]/15 text-xs text-[#5E473E]">
      <div className="flex items-center gap-3">
        <span>
          Showing <strong className="text-[#1F1410]">{startIdx}–{endIdx}</strong> of{' '}
          <strong className="text-[#1F1410]">{totalItems}</strong>
        </span>
        {onPageSizeChange && (
          <label className="inline-flex items-center gap-1.5">
            <span className="text-[10px] uppercase tracking-wider">Rows:</span>
            <select
              value={pageSize}
              onChange={(e) => {
                onPageSizeChange(Number(e.target.value))
                onPageChange(1)
              }}
              className="border border-[#1F1410]/25 bg-white px-2 py-1 text-xs"
            >
              {pageSizeOptions.map((opt) => (
                <option key={opt} value={opt}>{opt}</option>
              ))}
            </select>
          </label>
        )}
      </div>

      <div className="flex items-center gap-1">
        <button
          onClick={() => onPageChange(Math.max(1, safePage - 1))}
          disabled={safePage <= 1}
          className="inline-flex items-center gap-1 px-2.5 py-1 border border-[#1F1410]/25 bg-[#FBF8F2] hover:bg-[#1F1410] hover:text-[#F7F2EA] disabled:opacity-40 disabled:hover:bg-[#FBF8F2] disabled:hover:text-[#5E473E] cursor-pointer"
        >
          <ChevronLeft className="w-3.5 h-3.5" /> Prev
        </button>

        {pageNumbers.map((num, idx) =>
          num === '...' ? (
            <span key={`dots-${idx}`} className="px-2">
              …
            </span>
          ) : (
            <button
              key={num}
              onClick={() => onPageChange(num)}
              className={`px-2.5 py-1 border text-xs font-medium cursor-pointer ${
                num === safePage
                  ? 'bg-[#D94114] text-[#F7F2EA] border-[#D94114]'
                  : 'bg-[#FBF8F2] text-[#1F1410] border-[#1F1410]/25 hover:bg-[#EFE5D6]'
              }`}
            >
              {num}
            </button>
          ),
        )}

        <button
          onClick={() => onPageChange(Math.min(totalPages, safePage + 1))}
          disabled={safePage >= totalPages}
          className="inline-flex items-center gap-1 px-2.5 py-1 border border-[#1F1410]/25 bg-[#FBF8F2] hover:bg-[#1F1410] hover:text-[#F7F2EA] disabled:opacity-40 disabled:hover:bg-[#FBF8F2] disabled:hover:text-[#5E473E] cursor-pointer"
        >
          Next <ChevronRight className="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  )
}
