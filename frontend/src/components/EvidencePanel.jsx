// components/EvidencePanel.jsx — Expandable citation cards with blue/orange accents
import { useState } from 'react'
import { FileText, ChevronDown, ExternalLink } from 'lucide-react'

function CitationCard({ snippet }) {
    const [open, setOpen] = useState(false)
    const pct = Math.round((snippet.similarity_score || 0) * 100)
    const name = snippet.filename?.split('/').pop() || 'Reference'
    const sec = snippet.section_ref || ''
    const ttl = snippet.section_title || ''

    const scoreColor = pct >= 80 ? '#00d084' : pct >= 60 ? '#ff6b35' : '#f87171'

    return (
        <div className="rounded-xl border border-[#2a2a2a] overflow-hidden transition-all duration-300"
            style={{ background: '#111' }}>
            <button onClick={() => setOpen(!open)}
                className="w-full flex items-center gap-3 px-4 py-3 text-left
                   hover:bg-[#1a1a1a] transition-all duration-200 group">
                {/* File icon */}
                <div className="w-7 h-7 rounded-lg flex items-center justify-center flex-shrink-0"
                    style={{ background: 'rgba(59,130,246,0.15)', border: '1px solid rgba(59,130,246,0.25)' }}>
                    <FileText size={12} style={{ color: '#60a5fa' }} />
                </div>

                {/* Label */}
                <div className="flex-1 min-w-0">
                    <div className="font-mono text-xs text-white truncate">{name}</div>
                    {(sec || ttl) && (
                        <div className="text-[10px] text-[#525252] truncate">
                            {[sec, ttl].filter(Boolean).join(' — ')}
                        </div>
                    )}
                </div>

                {/* Score */}
                <span className="text-xs font-bold font-mono flex-shrink-0"
                    style={{ color: scoreColor }}>{pct}%</span>

                <ChevronDown size={13} className="text-[#525252] flex-shrink-0 transition-transform duration-200"
                    style={{ transform: open ? 'rotate(180deg)' : 'rotate(0deg)' }} />
            </button>

            {open && (
                <div className="px-4 pb-4 animate-expand border-t border-[#2a2a2a]">
                    <div className="pt-3 flex items-center gap-2 mb-2">
                        <span className="badge-blue text-[10px]">{sec}</span>
                        {ttl && <span className="text-[10px] text-[#a3a3a3]">{ttl}</span>}
                    </div>
                    <p className="text-xs text-[#a3a3a3] leading-relaxed">{snippet.chunk_text}</p>
                    <div className="mt-3 flex items-center justify-between text-[10px] text-[#525252]">
                        <span>Rank #{snippet.rank} · Similarity {pct}%</span>
                        <span className="font-mono">{name}</span>
                    </div>
                </div>
            )}
        </div>
    )
}

export default function EvidencePanel({ evidence = [] }) {
    if (!evidence?.length) return null
    return (
        <div className="mt-4 space-y-2">
            <div className="flex items-center gap-2 mb-3">
                <span className="label">Citations</span>
                <span className="badge-blue text-[10px]">{evidence.length}</span>
            </div>
            {evidence.map((s, i) => <CitationCard key={s.chunk_id || i} snippet={s} />)}
        </div>
    )
}
