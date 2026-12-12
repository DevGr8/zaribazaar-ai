import { useEffect, useState } from 'react'
import { CheckCheck, MessageSquareReply } from 'lucide-react'
import Pagination from '../components/Pagination'

export default function RepliesPage({ reviews, onSaveReply }) {
  const [filter, setFilter] = useState('all')
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)

  const analyzed = reviews.filter((r) => r.stage4)
  const visible = analyzed.filter((r) => (filter === 'approval' ? r.reply_status === 'Needs Approval' : true))

  useEffect(() => {
    setPage(1)
  }, [filter, analyzed.length])

  const paginated = visible.slice((page - 1) * pageSize, page * pageSize)

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3 border-b border-[#1F1410]/15 pb-4">
        <div>
          <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Stage 04 • Customer Care</p>
          <h2 className="font-editorial text-3xl text-[#1F1410] mt-1">AI Reply Studio</h2>
          <p className="text-xs text-[#6B4F43] mt-1">
            Empathetic Hinglish &amp; English reply drafts with human sign-off for high-severity complaints.
          </p>
        </div>
        <div className="flex gap-2 text-xs">
          <button
            onClick={() => setFilter('all')}
            className={`px-3.5 py-2 uppercase tracking-[0.12em] font-semibold border cursor-pointer ${
              filter === 'all' ? 'bg-[#1F1410] text-[#F7F2EA] border-[#1F1410]' : 'bg-[#FBF8F2] text-[#5E473E] border-[#1F1410]/25'
            }`}
          >
            All ({analyzed.length})
          </button>
          <button
            onClick={() => setFilter('approval')}
            className={`px-3.5 py-2 uppercase tracking-[0.12em] font-semibold border cursor-pointer ${
              filter === 'approval' ? 'bg-[#D94114] text-[#F7F2EA] border-[#D94114]' : 'bg-[#FBF8F2] text-[#5E473E] border-[#1F1410]/25'
            }`}
          >
            Needs Approval ({analyzed.filter((r) => r.reply_status === 'Needs Approval').length})
          </button>
        </div>
      </div>

      {visible.length === 0 ? (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-10 text-center text-[#6B4F43] text-sm">
          Run 4-Stage Analysis first to generate customer reply drafts.
        </div>
      ) : (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2]">
          <div className="divide-y divide-[#1F1410]/15">
            {paginated.map((r) => (
              <ReplyRow key={r.review_id} review={r} onSave={onSaveReply} />
            ))}
          </div>
          <Pagination
            totalItems={visible.length}
            page={page}
            pageSize={pageSize}
            onPageChange={setPage}
            onPageSizeChange={setPageSize}
            pageSizeOptions={[10, 20, 40]}
          />
        </div>
      )}
    </div>
  )
}

function ReplyRow({ review, onSave }) {
  const [draft, setDraft] = useState(review.stage4.reply_draft)

  useEffect(() => {
    setDraft(review.stage4.reply_draft)
  }, [review.stage4.reply_draft])

  return (
    <div className="p-5 space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2.5">
          <MessageSquareReply className="w-4 h-4 text-[#D94114]" />
          <span className="font-mono-code font-semibold text-[#1F1410]">{review.review_id}</span>
          <span className="px-2.5 py-0.5 bg-[#EFE5D6] text-[#1F1410] font-medium">
            {review.final_category || review.stage2?.category}
          </span>
          <span className="text-[#6B4F43]">{review.final_artisan_group || review.artisan_group}</span>
        </div>
        <span
          className={`px-2.5 py-0.5 text-[11px] uppercase tracking-wider font-semibold ${
            review.reply_status === 'Approved'
              ? 'bg-emerald-900/10 text-emerald-900'
              : review.reply_status === 'Needs Approval'
                ? 'bg-[#D94114]/15 text-[#B8320B]'
                : 'bg-[#EFE5D6] text-[#5E473E]'
          }`}
        >
          {review.reply_status}
        </span>
      </div>

      <p className="text-xs text-[#6B4F43] italic">&ldquo;{review.stage1?.cleaned_text || review.raw_review}&rdquo;</p>

      <textarea
        rows={2}
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        className="w-full text-sm border border-[#1F1410]/20 p-3 bg-white focus:outline-none focus:border-[#D94114]"
      />

      <div className="flex justify-end">
        <button
          onClick={() => onSave(review.review_id, { reply_draft: draft, reply_status: 'Approved' })}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#1F1410] text-[#F7F2EA] hover:bg-[#D94114] transition-colors cursor-pointer"
        >
          <CheckCheck className="w-3.5 h-3.5" /> Approve &amp; Save Reply
        </button>
      </div>
    </div>
  )
}
