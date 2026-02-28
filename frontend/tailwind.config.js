/** @type {import('tailwindcss').Config} */
export default {
    content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
    theme: {
        extend: {
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
                mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
                display: ['Cal Sans', 'Inter', 'system-ui', 'sans-serif'],
            },
            colors: {
                black: '#000000',
                surface: {
                    0: '#0a0a0a',
                    1: '#111111',
                    2: '#1a1a1a',
                    3: '#222222',
                    4: '#2a2a2a',
                },
                border: {
                    DEFAULT: '#2a2a2a',
                    bright: '#404040',
                },
                orange: {
                    DEFAULT: '#ff6b35',
                    light: '#ff8c42',
                    glow: '#ff6b3540',
                    muted: '#ff6b3520',
                },
                green: {
                    DEFAULT: '#00d084',
                    light: '#4ade80',
                    glow: '#00d08440',
                    muted: '#00d08420',
                },
                blue: {
                    DEFAULT: '#3b82f6',
                    light: '#60a5fa',
                    glow: '#3b82f640',
                    muted: '#3b82f620',
                },
                purple: {
                    DEFAULT: '#a855f7',
                    glow: '#a855f740',
                },
                text: {
                    primary: '#ffffff',
                    secondary: '#e5e5e5',
                    muted: '#a3a3a3',
                    faint: '#525252',
                },
            },
            animation: {
                'fade-up': 'fadeUp 0.6s ease forwards',
                'fade-in': 'fadeIn 0.4s ease forwards',
                'slide-right': 'slideRight 0.5s ease forwards',
                'float': 'float 6s ease-in-out infinite',
                'float-slow': 'float 9s ease-in-out infinite',
                'pulse-orange': 'pulseOrange 2s ease-in-out infinite',
                'spin-slow': 'spin 8s linear infinite',
                'bounce-gentle': 'bounceGentle 2s ease-in-out infinite',
                'glow-orange': 'glowOrange 2s ease-in-out infinite',
                'shimmer': 'shimmer 2.5s linear infinite',
                'scale-in': 'scaleIn 0.3s ease forwards',
                'expand': 'expand 0.4s ease forwards',
            },
            keyframes: {
                fadeUp: {
                    from: { opacity: '0', transform: 'translateY(30px)' },
                    to: { opacity: '1', transform: 'translateY(0)' },
                },
                fadeIn: {
                    from: { opacity: '0' },
                    to: { opacity: '1' },
                },
                slideRight: {
                    from: { opacity: '0', transform: 'translateX(-20px)' },
                    to: { opacity: '1', transform: 'translateX(0)' },
                },
                float: {
                    '0%, 100%': { transform: 'translateY(0px)' },
                    '50%': { transform: 'translateY(-14px)' },
                },
                pulseOrange: {
                    '0%, 100%': { boxShadow: '0 0 0 0 rgba(255,107,53,0)' },
                    '50%': { boxShadow: '0 0 0 8px rgba(255,107,53,0)' },
                },
                bounceGentle: {
                    '0%, 100%': { transform: 'translateY(0)' },
                    '50%': { transform: 'translateY(-6px)' },
                },
                glowOrange: {
                    '0%, 100%': { filter: 'drop-shadow(0 0 6px rgba(255,107,53,0.5))' },
                    '50%': { filter: 'drop-shadow(0 0 16px rgba(255,107,53,0.9))' },
                },
                shimmer: {
                    '0%': { backgroundPosition: '-200% 0' },
                    '100%': { backgroundPosition: '200% 0' },
                },
                scaleIn: {
                    from: { opacity: '0', transform: 'scale(0.92)' },
                    to: { opacity: '1', transform: 'scale(1)' },
                },
                expand: {
                    from: { opacity: '0', maxHeight: '0', overflow: 'hidden' },
                    to: { opacity: '1', maxHeight: '2000px', overflow: 'visible' },
                },
            },
            boxShadow: {
                'orange': '0 0 30px rgba(255,107,53,0.25)',
                'green': '0 0 30px rgba(0,208,132,0.25)',
                'blue': '0 0 30px rgba(59,130,246,0.25)',
                'glow': '0 0 60px rgba(255,107,53,0.15)',
                'card': '0 4px 24px rgba(0,0,0,0.6)',
            },
            backgroundImage: {
                'orange-gradient': 'linear-gradient(135deg, #ff6b35, #ff8c42)',
                'green-gradient': 'linear-gradient(135deg, #00d084, #4ade80)',
                'blue-gradient': 'linear-gradient(135deg, #3b82f6, #60a5fa)',
                'multi-gradient': 'linear-gradient(135deg, #ff6b35, #a855f7, #3b82f6)',
                'shimmer-gradient': 'linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent)',
            },
        },
    },
    plugins: [],
}
