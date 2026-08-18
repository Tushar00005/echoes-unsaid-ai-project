/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#14121a",
        paper: "#f7f5f1",
        signal: {
          hesitation: "#c9a24a",
          avoidance: "#b6553c",
          withdrawal: "#5c6b73",
          contradiction: "#8e4b6b",
          unanswered: "#4a7c8c",
          incomplete: "#7a6a53",
        },
        accent: "#6b4ce6",
      },
      fontFamily: {
        serif: ["Georgia", "Cambria", "Times New Roman", "serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
