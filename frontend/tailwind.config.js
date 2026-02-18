/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                background: '#0e1117',
                panel: '#161b22',
                accent: '#00c2ff',
                text: '#e6edf3',
                secondary: '#8b949e',
                success: '#238636',
                danger: '#da3633',
                warning: '#d29922',
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
            }
        },
    },
    plugins: [],
}
