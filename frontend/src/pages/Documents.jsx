// pages/Documents.jsx — Minimal Flat List View with better Upload UX
import { useState, useRef } from 'react'
import { Upload, FileText, Trash2, Loader2, CheckCircle2, Clock, CloudUpload, Link as LinkIcon } from 'lucide-react'

const FAKE_DOCS = [
    { id: 1, filename: 'Acme_Security_Architecture_v2.pdf', doc_type: 'architecture', embedding_status: 'done', chunk_count: 142 },
    { id: 2, filename: 'Employee_Handbook.pdf', doc_type: 'policy', embedding_status: 'done', chunk_count: 56 },
    { id: 3, filename: 'SOC2_Type2_Report.pdf', doc_type: 'certification', embedding_status: 'processing', chunk_count: 0 },
]

export default function Documents() {
    const [docs, setDocs] = useState(FAKE_DOCS)
    const [uploading, setUpload] = useState(false)
    const [dragOver, setDragOver] = useState(false)
    const fileInputRef = useRef(null)

    const handleUpload = (e) => {
        e?.preventDefault()
        setUpload(true)
        setTimeout(() => {
            setDocs([...docs, { id: Date.now(), filename: 'New_Security_Policy.pdf', doc_type: 'policy', embedding_status: 'done', chunk_count: 42 }])
            setUpload(false)
            setDragOver(false)
        }, 1500)
    }

    return (
        <div style={{ padding: '32px 40px', maxWidth: 900, margin: '0 auto' }}>
            <div style={{ marginBottom: 32, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                    <h1 style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Knowledge Base</h1>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', margin: 0 }}>Manage the context documents used to power your AI answers.</p>
                </div>
                <button className="btn-primary" onClick={() => fileInputRef.current?.click()}>
                    <Upload size={14} /> Upload Document
                </button>
            </div>

            {/* Drag & Drop Upload Zone */}
            <div
                onDragOver={e => { e.preventDefault(); setDragOver(true) }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleUpload}
                onClick={() => !uploading && fileInputRef.current?.click()}
                style={{
                    background: dragOver ? 'var(--surface-hover)' : 'var(--surface)',
                    border: `1px dashed ${dragOver ? 'var(--text-primary)' : 'var(--border)'}`,
                    borderRadius: 8, padding: '40px', textAlign: 'center', marginBottom: 32,
                    cursor: uploading ? 'default' : 'pointer', transition: 'all 0.2s'
                }}>

                <input type="file" ref={fileInputRef} style={{ display: 'none' }} onChange={handleUpload} accept=".pdf,.txt,.docx" />

                {uploading ? (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
                        <Loader2 size={24} className="animate-spin" style={{ color: 'var(--text-primary)' }} />
                        <div style={{ fontSize: 13, color: 'var(--text-primary)', fontWeight: 500 }}>Uploading & Embedding...</div>
                        <div style={{ width: 200, height: 4, background: 'var(--border)', borderRadius: 2, overflow: 'hidden' }}>
                            <div style={{ height: '100%', width: '60%', background: 'var(--text-primary)', transition: 'width 0.3s' }} />
                        </div>
                    </div>
                ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12 }}>
                        <div style={{ width: 48, height: 48, borderRadius: 8, background: 'var(--background)', display: 'flex', alignItems: 'center', justifyContent: 'center', border: '1px solid var(--border)' }}>
                            <CloudUpload size={20} style={{ color: dragOver ? 'var(--text-primary)' : 'var(--text-secondary)' }} />
                        </div>
                        <div>
                            <div style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 500, marginBottom: 4 }}>Click or drag a file to upload</div>
                            <div style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>Supports PDF, TXT, DOCX up to 50MB</div>
                        </div>
                    </div>
                )}
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 120px 100px 32px', gap: 16, padding: '12px 16px', borderBottom: '1px solid var(--border)', fontSize: 12, fontWeight: 500, color: 'var(--text-tertiary)' }}>
                <span>Document Name</span><span>Type</span><span>Status</span><span></span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column' }}>
                {docs.map(doc => (
                    <div key={doc.id} style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 120px 100px 32px', alignItems: 'center', gap: 16, padding: '12px 16px', borderBottom: '1px solid var(--border)', fontSize: 13 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 10, color: 'var(--text-primary)', fontWeight: 500 }}>
                            <FileText size={14} style={{ color: 'var(--text-secondary)' }} />
                            {doc.filename}
                        </div>
                        <div><span className="pill pill-neutral">{doc.doc_type}</span></div>
                        <div style={{ color: doc.embedding_status === 'done' ? 'var(--success)' : 'var(--warning)', display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, fontWeight: 500 }}>
                            {doc.embedding_status === 'done' ? <CheckCircle2 size={12} /> : <Loader2 size={12} className="animate-spin" />}
                            {doc.embedding_status === 'done' ? 'Ready' : 'Syncing'}
                        </div>
                        <button className="btn-ghost" onClick={() => setDocs(docs.filter(d => d.id !== doc.id))}><Trash2 size={14} /></button>
                    </div>
                ))}
                {docs.length === 0 && <div style={{ padding: 32, textAlign: 'center', fontSize: 13, color: 'var(--text-tertiary)' }}>No documents uploaded yet.</div>}
            </div>
        </div>
    )
}
