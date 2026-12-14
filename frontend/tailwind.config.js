/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],

  theme: {
    extend: {
      fontFamily: {
        sans: [
          '"Plus Jakarta Sans"',
          'Inter',
          '-apple-system',
          'BlinkMacSystemFont',
          'sans-serif'
        ],
        heading: ['Outfit', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },

      colors: {
        /* =========================================
           BHOOMIDRISHTI BRAND
           ========================================= */
        brand: {
          50: '#E8F5F6',
          100: '#D1EAED',
          200: '#A8D5D9',
          300: '#78BEC5',
          400: '#4AA6AF',
          500: '#238B98',
          600: '#1F7883',
          700: '#17606A',
          800: '#104951',
          900: '#0B343A',
          950: '#06191D',
        },

        /* =========================================
           DARK SURFACES
           ========================================= */
        surface: {
          base: '#06191D',
          subtle: '#082126',
          card: '#0B2429',
          elevated: '#0E2D33',

          border: 'rgba(54, 166, 175, 0.14)',
          'border-hover': 'rgba(54, 166, 175, 0.35)',
        },

        /* =========================================
           GOVERNANCE / TEAL
           ========================================= */
        gov: {
          50: '#E8F5F6',
          100: '#D1EAED',
          200: '#A8D5D9',
          500: '#238B98',
          700: '#17606A',
          900: '#06191D',
        },

        /* =========================================
           RISK COLORS
           ========================================= */
        risk: {
          low: '#3DA77A',
          medium: '#D99A32',
          high: '#D9534F',
          critical: '#B83D46',
        },

        /* =========================================
           SUPPORTING COLORS
           ========================================= */
        info: {
          DEFAULT: '#4B9FE1',
          dim: 'rgba(75, 159, 225, 0.10)',
        },

        teal: {
          DEFAULT: '#36A6AF',
          dim: 'rgba(54, 166, 175, 0.10)',
          glow: 'rgba(54, 166, 175, 0.25)',
        },
      },

      boxShadow: {
        'glow-brand':
          '0 0 25px -5px rgba(54, 166, 175, 0.22)',

        'glow-danger':
          '0 0 25px -5px rgba(217, 83, 79, 0.28)',

        'glow-success':
          '0 0 25px -5px rgba(61, 167, 122, 0.22)',

        'card-elevated':
          '0 10px 30px -10px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(54, 166, 175, 0.07)',
      }
    }
  },

  plugins: [],
}