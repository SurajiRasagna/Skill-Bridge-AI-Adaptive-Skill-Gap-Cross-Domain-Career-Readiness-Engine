/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        canvas: '#0B1120',
        surface: {
          DEFAULT: '#111827',
          raised: '#1E293B',
        },
        ink: {
          DEFAULT: '#F8FAFC',
          muted: '#94A3B8',
        },
        brand: {
          indigo: '#4F46E5',
          cyan: '#06B6D4',
          emerald: '#10B981',
          teal: '#059669',
          rose: '#F43F5E',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        card: '0 24px 60px -36px rgba(2, 6, 23, 0.95)',
        'glow-indigo':
          '0 0 0 1px rgba(79, 70, 229, 0.28), 0 18px 50px -20px rgba(79, 70, 229, 0.65)',
        'glow-cyan':
          '0 0 0 1px rgba(6, 182, 212, 0.28), 0 18px 50px -20px rgba(6, 182, 212, 0.55)',
        'glow-emerald':
          '0 0 0 1px rgba(16, 185, 129, 0.28), 0 18px 50px -20px rgba(16, 185, 129, 0.5)',
      },
      backgroundImage: {
        'brand-gradient': 'linear-gradient(135deg, #4F46E5 0%, #06B6D4 100%)',
        'brand-gradient-soft':
          'linear-gradient(135deg, rgba(79, 70, 229, 0.22) 0%, rgba(6, 182, 212, 0.14) 100%)',
        'emerald-gradient': 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
      },
      keyframes: {
        'fade-up': {
          '0%': { opacity: '0', transform: 'translateY(14px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        'pulse-glow': {
          '0%, 100%': { opacity: '0.45' },
          '50%': { opacity: '1' },
        },
        shimmer: {
          '100%': { transform: 'translateX(100%)' },
        },
        'spin-slow': {
          to: { transform: 'rotate(360deg)' },
        },
      },
      animation: {
        'fade-up': 'fade-up 0.6s cubic-bezier(0.16, 1, 0.3, 1) both',
        float: 'float 6s ease-in-out infinite',
        'pulse-glow': 'pulse-glow 4s ease-in-out infinite',
        shimmer: 'shimmer 1.8s infinite',
        'spin-slow': 'spin-slow 12s linear infinite',
      },
    },
  },
  plugins: [],
}
