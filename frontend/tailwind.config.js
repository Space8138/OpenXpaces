/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["\"Sora\"", "ui-sans-serif", "system-ui"],
        body: ["\"Sora\"", "ui-sans-serif", "system-ui"],
      },
      colors: {
        ink: "#10131a",
        midnight: "#1b2430",
        sand: "#f4efe6",
        clay: "#d76a03",
        moss: "#2f6f62",
        fog: "#e7ecf2",
      },
      boxShadow: {
        soft: "0 20px 50px -30px rgba(16, 19, 26, 0.45)",
      },
    },
  },
  plugins: [],
};
