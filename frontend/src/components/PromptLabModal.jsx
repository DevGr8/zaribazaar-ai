import { useEffect, useState } from 'react'
import { X, Save, Lock } from 'lucide-react'
import { api } from '../api'

export default function PromptLabModal({ open, onClose, canEdit = false, roleName = 'Operations Lead' }) {
  const [prompts, setPrompts] = useState([])
  const [saving, setSaving] = useState(false)
  const [msg, setMsg] = useState('')

  useEffect(() => {
    if (open) {
      api.getPrompts().then((d) => setPrompts(d.prompts)).catch(() => {})
      setMsg('')
    }
  }, [open])

  if (!open) return null

  const updateField = (idx, field, val) => {
    if (!canEdit) return
    setPrompts((prev) => prev.map((p, i) => (i === idx ? { ...p, [field]: val } : p)))
  }

  const savePrompt = async (p) => {
    if (!canEdit) return
    setSaving(true)
    setMsg('')
    try {
      await api.updatePrompt(p.id, {
        version: p.version,
        role: p.role,
        context: p.context,
        task: p.task,
        constraints: p.constraints,
        format: p.format,
      })
      setMsg(`Saved ${p.title} (${p.version})`)
    } catch (err) {
      setMsg(`Error: ${err.message}`)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-[#1F1410]/70 flex items-center justify-center p-4 z-50" onClick={onClose}>
      <div className="bg-[#F7F2EA] border border-[#1F1410]/30 max-w-3xl w-full max-h-[85vh] overflow-y-auto p-6 space-y-5 shadow-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between border-b border-[#1F1410]/15 pb-3">
          <div>
            <p className="text-[10px] uppercase tracking-[0.2em] text-[#D94114] font-semibold">
              Prompt Engineering Studio {canEdit ? '• Edit Enabled' : '• Read-Only'}
            </p>
            <h3 className="font-editorial text-2xl text-[#1F1410]">Live 6-Block Prompt Library</h3>
          </div>
          <button onClick={onClose} className="p-1.5 hover:bg-[#EFE5D6] cursor-pointer">
            <X className="w-5 h-5" />
          </button>
        </div>

        {!canEdit && (
          <div className="flex items-center gap-2 text-xs font-medium text-[#5E473E] bg-[#F3ECE0] border border-[#1F1410]/15 px-3.5 py-2.5">
            <Lock className="w-4 h-4 text-[#D94114] shrink-0" />
            <span>
              Read-only for <strong>{roleName}</strong>. Sign in as <strong>AI Solutions Engineer</strong> to modify and save prompts.
            </span>
          </div>
        )}

        {msg && <div className="text-xs font-semibold text-emerald-900 bg-emerald-900/10 border border-emerald-900/20 px-3 py-2">{msg}</div>}

        {prompts.map((p, idx) => (
          <div key={p.id} className="border border-[#1F1410]/15 p-5 space-y-3 bg-[#FBF8F2]">
            <div className="flex items-center justify-between">
              <h4 className="font-editorial text-lg text-[#1F1410]">{p.title}</h4>
              <input
                value={p.version}
                readOnly={!canEdit}
                onChange={(e) => updateField(idx, 'version', e.target.value)}
                className="w-20 text-xs font-mono-code border border-[#1F1410]/25 px-2 py-1 bg-white read-only:bg-[#F3ECE0]"
              />
            </div>

            {['role', 'context', 'task', 'format'].map((field) => (
              <div key={field}>
                <label className="block text-[10px] font-semibold uppercase tracking-[0.16em] text-[#6B4F43] mb-1">{field}</label>
                <textarea
                  rows={2}
                  readOnly={!canEdit}
                  value={p[field]}
                  onChange={(e) => updateField(idx, field, e.target.value)}
                  className="w-full text-xs border border-[#1F1410]/20 p-2.5 bg-white read-only:bg-[#F3ECE0]"
                />
              </div>
            ))}

            <div>
              <label className="block text-[10px] font-semibold uppercase tracking-[0.16em] text-[#6B4F43] mb-1">
                Constraints (one per line)
              </label>
              <textarea
                rows={3}
                readOnly={!canEdit}
                value={(p.constraints || []).join('\n')}
                onChange={(e) => updateField(idx, 'constraints', e.target.value.split('\n'))}
                className="w-full text-xs border border-[#1F1410]/20 p-2.5 bg-white read-only:bg-[#F3ECE0]"
              />
            </div>

            {canEdit && (
              <div className="flex justify-end">
                <button
                  onClick={() => savePrompt(p)}
                  disabled={saving}
                  className="inline-flex items-center gap-1.5 px-4 py-2 text-xs uppercase tracking-[0.14em] font-semibold bg-[#D94114] text-[#F7F2EA] hover:bg-[#B8320B] cursor-pointer"
                >
                  <Save className="w-3.5 h-3.5" /> Save Prompt Changes
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
