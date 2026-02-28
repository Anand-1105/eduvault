// pages/Upgrade.jsx — Zinc-dark pricing page
import { Check, Sparkles } from 'lucide-react'

const F = "'Plus Jakarta Sans', sans-serif"

const PLANS = [
    {
        name: 'Starter',
        price: '$49',
        period: '/mo',
        desc: 'Perfect for small teams getting started with security automation.',
        features: [
            '50 documents indexed',
            '200 questions answered per month',
            'Basic formatting export (TXT, CSV)',
            'Community support'
        ],
        cta: 'Upgrade to Starter',
        popular: false
    },
    {
        name: 'Professional',
        price: '$199',
        period: '/mo',
        desc: 'For growing companies with frequent compliance & vendor needs.',
        features: [
            '500 documents indexed',
            'Unlimited questions answered',
            'Export to Word & PDF formats',
            'Confidence score auditing',
            'Priority email support'
        ],
        cta: 'Upgrade to Pro',
        popular: true
    },
    {
        name: 'Enterprise',
        price: 'Custom',
        period: '',
        desc: 'Advanced security, custom integrations, and dedicated account management.',
        features: [
            'Unlimited documents & questions',
            'Custom LLM fine-tuning',
            'API access & Webhooks',
            'SSO (SAML, Okta)',
            'Dedicated Success Manager'
        ],
        cta: 'Contact Sales',
        popular: false
    }
]

export default function Upgrade() {
    return (
        <div style={{ padding: '64px 36px', maxWidth: 1000, margin: '0 auto', fontFamily: F }}>

            {/* Header */}
            <div style={{ textAlign: 'center', marginBottom: 48 }}>
                <div style={{
                    display: 'inline-flex', alignItems: 'center', gap: 6,
                    background: 'rgba(129,140,248,0.1)', border: '1px solid rgba(129,140,248,0.2)',
                    color: '#818CF8', fontSize: 12, fontWeight: 600,
                    padding: '4px 12px', borderRadius: 20, marginBottom: 16
                }}>
                    <Sparkles size={14} /> Upgrade your plan
                </div>
                <h1 style={{ fontSize: 32, fontWeight: 700, color: '#F4F4F5', letterSpacing: '-0.03em', marginBottom: 12 }}>
                    Scale your security reviews
                </h1>
                <p style={{ fontSize: 16, color: '#A1A1AA', maxWidth: 480, margin: '0 auto', lineHeight: 1.5 }}>
                    Choose the plan that fits your team's volume. Answer hundreds of security questions in minutes, not days.
                </p>
            </div>

            {/* Pricing Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 24, alignItems: 'stretch' }}>
                {PLANS.map((plan, i) => (
                    <div key={i} style={{
                        background: plan.popular ? '#1F1F23' : '#18181B',
                        border: `1px solid ${plan.popular ? '#818CF8' : '#27272A'}`,
                        borderRadius: 16, padding: '32px 24px',
                        display: 'flex', flexDirection: 'column',
                        position: 'relative', overflow: 'hidden'
                    }}>
                        {plan.popular && (
                            <div style={{
                                position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)',
                                background: '#818CF8', color: '#09090B', fontSize: 11, fontWeight: 700,
                                padding: '4px 16px', borderRadius: '0 0 8px 8px', letterSpacing: '0.02em', textTransform: 'uppercase'
                            }}>
                                Most Popular
                            </div>
                        )}

                        <div style={{ marginBottom: 24, marginTop: plan.popular ? 8 : 0 }}>
                            <h2 style={{ fontSize: 18, fontWeight: 600, color: '#E4E4E7', marginBottom: 8 }}>{plan.name}</h2>
                            <div style={{ display: 'flex', alignItems: 'baseline', gap: 4, marginBottom: 12 }}>
                                <span style={{ fontSize: 36, fontWeight: 700, color: '#F4F4F5', letterSpacing: '-0.04em' }}>{plan.price}</span>
                                <span style={{ fontSize: 14, color: '#71717A' }}>{plan.period}</span>
                            </div>
                            <p style={{ fontSize: 13, color: '#A1A1AA', lineHeight: 1.5, minHeight: 40 }}>{plan.desc}</p>
                        </div>

                        <button style={{
                            width: '100%', padding: '12px', borderRadius: 8,
                            background: plan.popular ? '#F4F4F5' : '#27272A',
                            color: plan.popular ? '#09090B' : '#E4E4E7',
                            border: plan.popular ? 'none' : '1px solid #3F3F46',
                            fontSize: 14, fontWeight: 600, fontFamily: F, cursor: 'pointer',
                            marginBottom: 32, transition: 'background 0.1s'
                        }}
                            onMouseEnter={e => {
                                if (plan.popular) e.currentTarget.style.background = '#D4D4D8'
                                else { e.currentTarget.style.background = '#3F3F46' }
                            }}
                            onMouseLeave={e => {
                                if (plan.popular) e.currentTarget.style.background = '#F4F4F5'
                                else { e.currentTarget.style.background = '#27272A' }
                            }}>
                            {plan.cta}
                        </button>

                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: 12, fontWeight: 600, color: '#E4E4E7', marginBottom: 16 }}>What's included:</p>
                            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 12 }}>
                                {plan.features.map((feat, idx) => (
                                    <li key={idx} style={{ display: 'flex', alignItems: 'flex-start', gap: 10, fontSize: 13, color: '#A1A1AA', lineHeight: 1.4 }}>
                                        <div style={{ width: 16, height: 16, borderRadius: '50%', background: 'rgba(129,140,248,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, marginTop: 1 }}>
                                            <Check size={10} style={{ color: '#818CF8' }} />
                                        </div>
                                        {feat}
                                    </li>
                                ))}
                            </ul>
                        </div>
                    </div>
                ))}
            </div>

        </div>
    )
}
