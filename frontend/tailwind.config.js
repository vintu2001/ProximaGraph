/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#6366F1',
        secondary: '#0EA5E9',
        surface: '#1E293B',
        border: '#334155',
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
  ],
}
