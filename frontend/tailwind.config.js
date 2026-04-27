/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        midnight: '#07111f',
        steel: '#10253d',
        aurora: '#38bdf8',
        signal: '#7dd3fc',
        success: '#22c55e',
        warning: '#facc15',
        danger: '#ef4444',
        caution: '#fb923c',
      },
      fontFamily: {
        display: ['Space Grotesk', 'ui-sans-serif', 'system-ui'],
        body: ['IBM Plex Sans', 'ui-sans-serif', 'system-ui'],
      },
      boxShadow: {
        glow: '0 0 0 1px rgba(56, 189, 248, 0.18), 0 18px 45px rgba(8, 47, 73, 0.35)',
        status: '0 0 35px rgba(56, 189, 248, 0.15)',
      },
      backgroundImage: {
        grid: 'radial-gradient(circle at center, rgba(56, 189, 248, 0.1) 1px, transparent 1px)',
      },
    },
  },
  plugins: [],
}

