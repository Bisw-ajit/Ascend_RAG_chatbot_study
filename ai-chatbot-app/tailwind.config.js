/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: [
    './app/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        navy: '#1a1f3a',
        'light-navy': '#2a2f4a',
        'soft-grey': '#f5f5f7',
        'glass-white': 'rgba(255, 255, 255, 0.6)',
      },
      backdropBlur: {
        'glass': '12px',
      },
      borderRadius: {
        'glass': '32px',
        'bubble': '20px',
        'pill': '32px',
      },
      boxShadow: {
        'glass': '0 8px 32px rgba(0, 0, 0, 0.1)',
        'card': '0 8px 24px rgba(0, 0, 0, 0.12)',
        'inner-shadow': 'inset 0 1px 2px rgba(255, 255, 255, 0.5)',
      },
      animation: {
        'float': 'float 3s ease-in-out infinite',
        'fadeIn': 'fadeIn 0.3s ease-out',
        'slideUp': 'slideUp 0.3s ease-out',
        'waveform': 'waveform 0.6s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-20px)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        waveform: {
          '0%, 100%': { height: '4px' },
          '50%': { height: '12px' },
        },
      },
    },
  },
  plugins: [],
}
