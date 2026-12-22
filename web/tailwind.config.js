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
        crimson: {
          50: '#FDF2F2',
          100: '#FDE2E4',
          600: '#C82333',
          700: '#A71D2A',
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
