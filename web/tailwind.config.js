/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'system-ui', '-apple-system', 'sans-serif'],
      },
      colors: {
        navy: {
          900: '#111C35',
          950: '#0B111E',
        },
        cobalt: {
          50: '#EFF5FF',
          100: '#DBE8FE',
          500: '#3B82F6',
          600: '#1B64F2',
          700: '#1550C7',
        },
        crimson: {
          50: '#FEF2F2',
          100: '#FEE2E2',
          600: '#E11D2E',
          700: '#BE1223',
        },
        medteal: {
          50: '#ECFDF5',
          100: '#D1FAE5',
          700: '#0D7C66',
          800: '#0A6251',
        },
      },
    },
  },
  plugins: [],
};
