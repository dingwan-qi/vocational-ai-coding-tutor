/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          50: '#E8EAF0',
          100: '#C5C9D8',
          200: '#9EA5BD',
          300: '#7781A2',
          400: '#5A668E',
          500: '#3D4B7A',
          600: '#2E3A63',
          700: '#1F284D',
          800: '#1A1A2E',
          900: '#0F0F1F',
        },
        gold: {
          50: '#FDF8F0',
          100: '#F8ECD8',
          200: '#F0D9B0',
          300: '#E8C588',
          400: '#E0B160',
          500: '#D4A853',
          600: '#C09640',
          700: '#A07A30',
          800: '#805E20',
          900: '#604210',
        },
        cream: {
          50: '#FEFDFB',
          100: '#FBF9F6',
          200: '#F5F0E8',
          300: '#EDE5D8',
          400: '#E0D5C0',
        },
      },
      fontFamily: {
        display: ['DM Serif Display', 'Georgia', 'serif'],
        body: ['IBM Plex Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      spacing: {
        '18': '4.5rem',
        '88': '22rem',
        '128': '32rem',
      },
      borderRadius: {
        '4xl': '2rem',
      },
    },
  },
  plugins: [],
};
