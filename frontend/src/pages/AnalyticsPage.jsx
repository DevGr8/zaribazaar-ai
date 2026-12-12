import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts'

export default function AnalyticsPage({ analytics }) {
  const rankings = analytics?.artisan_rankings || []
  const hasData = rankings.some((r) => r.total_reviews > 0)

  const chartData = rankings.map((r) => {
    const row = { artisan_group: r.artisan_group }
    r.breakdown.forEach((b) => {
      row[b.category] = b.count
    })
    return row
  })

  return (
    <div className="space-y-6">
      <div className="border-b border-[#1F1410]/15 pb-4">
        <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">Stage 04 • Business Question</p>
        <h2 className="font-editorial text-3xl text-[#1F1410] mt-1">
          Top Quality Complaints by Artisan Group
        </h2>
        <p className="text-xs text-[#6B4F43] mt-1">
          Core Insight: &ldquo;What are the top quality complaints for each artisan group?&rdquo;
        </p>
      </div>

      {!hasData ? (
        <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-10 text-center text-[#6B4F43] text-sm">
          Run 4-Stage Analysis first to generate per-artisan complaint rankings.
        </div>
      ) : (
        <>
          <div className="border border-[#1F1410]/15 bg-[#FBF8F2] overflow-hidden">
            <table className="w-full text-left text-sm">
              <thead className="bg-[#F3ECE0] border-b border-[#1F1410]/15 text-[10px] uppercase tracking-[0.16em] text-[#5E473E]">
                <tr>
                  <th className="px-4 py-3">Artisan Group</th>
                  <th className="px-4 py-3">Total Reviews</th>
                  <th className="px-4 py-3">Complaints</th>
                  <th className="px-4 py-3">Top Quality Complaint</th>
                  <th className="px-4 py-3">Full Breakdown</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#1F1410]/10">
                {rankings.map((r) => (
                  <tr key={r.artisan_group} className="hover:bg-[#F3ECE0]/60">
                    <td className="px-4 py-3.5 font-editorial text-lg text-[#1F1410]">{r.artisan_group}</td>
                    <td className="px-4 py-3.5">{r.total_reviews}</td>
                    <td className="px-4 py-3.5 font-semibold">{r.total_complaints}</td>
                    <td className="px-4 py-3.5">
                      <span className="px-3 py-1 text-xs font-semibold bg-[#D94114] text-[#F7F2EA]">
                        {r.top_complaint} ({r.top_complaint_count})
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-xs text-[#5E473E]">
                      {r.breakdown.map((b) => `${b.category}: ${b.count}`).join('  •  ') || 'None'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="border border-[#1F1410]/15 bg-[#FBF8F2] p-6">
            <h3 className="font-editorial text-2xl text-[#1F1410] mb-4">Artisan Complaint Matrix</h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 16 }}>
                  <CartesianGrid strokeDasharray="2 4" stroke="#1F141020" />
                  <XAxis dataKey="artisan_group" tick={{ fontSize: 11, fill: '#4A362E' }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#4A362E' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#1F1410',
                      border: 'none',
                      color: '#F7F2EA',
                      fontSize: '12px',
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: '11px' }} />
                  <Bar dataKey="Product Damage" stackId="a" fill="#D94114" />
                  <Bar dataKey="Material Quality" stackId="a" fill="#9E3407" />
                  <Bar dataKey="Stitching & Finishing" stackId="a" fill="#1F1410" />
                  <Bar dataKey="Colour Mismatch" stackId="a" fill="#B45309" />
                  <Bar dataKey="Delivery Delay" stackId="a" fill="#6B4F43" />
                  <Bar dataKey="Wrong Item" stackId="a" fill="#4A362E" />
                  <Bar dataKey="Unclear Complaint" stackId="a" fill="#A8988E" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
