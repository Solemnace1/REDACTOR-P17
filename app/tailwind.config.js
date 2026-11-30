/** Redactor P17 — interfaz sobria para cualquier persona del juzgado.
 *  Un solo acento (verde tinta), mucho blanco, letra Atkinson Hyperlegible (hecha para leerse fácil).
 *  Lo único "vistoso" es la hoja: el acuerdo se ve como saldrá en Word. */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        fondo: "#F4F5F7",
        hoja: "#FFFFFF",
        tinta: { DEFAULT: "#1A1D21", suave: "#3B424B" },
        mudo: "#5E6773",
        linea: "#DFE3E8",
        acento: { DEFAULT: "#0E5E57", hondo: "#0A4741", claro: "#E3F0EE" },
        error: { DEFAULT: "#B42318", claro: "#FDECEA" },
        aviso: { DEFAULT: "#8A5300", claro: "#FDF3DC" },
        bien: { DEFAULT: "#17703A", claro: "#E6F4EA" },
      },
      fontFamily: {
        sans: ['"Atkinson Hyperlegible"', "system-ui", "sans-serif"],
      },
      fontSize: { base: ["16px", "1.55"], sm: ["14px", "1.5"], xs: ["13px", "1.45"], lg: ["18px", "1.45"], xl: ["22px", "1.3"], "2xl": ["28px", "1.2"] },
      borderRadius: { DEFAULT: "6px", md: "8px", lg: "10px" },
      boxShadow: { hoja: "0 1px 2px rgba(26,29,33,.06), 0 12px 32px -18px rgba(26,29,33,.28)" },
    },
  },
  plugins: [],
};
