// components/ConfidenceBadge.jsx — Orange/green/red badge with glow tooltip
export default function ConfidenceBadge({ score, explanation }) {
    const pct = Math.round((score || 0) * 100)

    const cfg = pct === 0
        ? { cls: 'badge-red', glow: 'rgba(239,68,68,0.3)', label: 'Not Found', icon: '✕' }
        : pct >= 88
            ? { cls: 'badge-green', glow: 'rgba(0,208,132,0.3)', label: 'High', icon: '↑' }
            : pct >= 65
                ? { cls: 'badge-orange', glow: 'rgba(255,107,53,0.3)', label: 'Medium', icon: '~' }
                : { cls: 'badge-red', glow: 'rgba(239,68,68,0.3)', label: 'Low', icon: '↓' }

    return (
        <div className="group relative inline-flex items-center">
            <div className={`${cfg.cls} cursor-help transition-transform duration-200 group-hover:scale-105`}
                style={{ boxShadow: `0 0 0 0 ${cfg.glow}`, transition: 'box-shadow 0.2s' }}
                onMouseEnter={e => e.currentTarget.style.boxShadow = `0 0 10px ${cfg.glow}`}
                onMouseLeave={e => e.currentTarget.style.boxShadow = `0 0 0 0 ${cfg.glow}`}>
                <span className="font-mono">{pct === 0 ? 'N/A' : `${pct}%`}</span>
                <span className="text-[9px] opacity-70">{cfg.label}</span>
            </div>

            {/* Tooltip */}
            {explanation && (
                <div className="absolute bottom-full right-0 mb-2 w-72 rounded-2xl p-4 text-xs
                        leading-relaxed shadow-2xl invisible group-hover:visible
                        opacity-0 group-hover:opacity-100 transition-all duration-200
                        z-50 pointer-events-none animate-fade-in"
                    style={{ background: '#1a1a1a', border: '1px solid #2a2a2a' }}>
                    <div className="flex items-center gap-2 mb-2">
                        <span className={cfg.cls}>{pct === 0 ? 'N/A' : `${pct}%`}</span>
                        <span className="text-white font-semibold">Confidence Score</span>
                    </div>
                    <p className="text-[#a3a3a3]">{explanation}</p>
                </div>
            )}
        </div>
    )
}
