import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Beige palette - major content containers
        beige: {
          50: "#FAF7F4",   // Near-white warm tint
          100: "#DDD0C8",  // Page background - #DDD0C8
          200: "#C4B3A8",  // Borders, divider lines - #C4B3A8
          300: "#ABA096",
          400: "#92857A",
          500: "#7A6E62",
          600: "#62584D",
          700: "#4A423A",
          800: "#332D26",
          900: "#1D1813",
        },
        // Dark grey palette - primary text, headers, nav, primary buttons
        darkgrey: {
          50: "#F0F0F0",
          100: "#E0E0E0",
          200: "#C0C0C0",
          300: "#A0A0A0",
          400: "#808080",
          500: "#6B6560",  // Muted text - #6B6560
          600: "#5A5552",  // Secondary text - #5A5552
          700: "#4A4542",
          800: "#3A3633",
          900: "#323232",  // Primary text, header bg, nav bg - #323232
        },
        // Pastel purple - app background, accents, active nav
        "purple-pastel": {
          50: "#F5F0F5",
          100: "#E8DEE8",
          200: "#D1BBD1",
          300: "#BA98BA",
          400: "#C5ADC5",  // Main pastel purple - #C5ADC5
          500: "#B89BB8",
          600: "#A688A6",
          700: "#8F738F",
          800: "#785E78",
          900: "#614A61",
        },
        // Light steel blue - links, highlights, focus rings, secondary buttons
        steelblue: {
          50: "#F0F1F7",
          100: "#E0E2EE",
          200: "#C1C5DC",
          300: "#A0A7CA",
          400: "#B2B5E0",  // Light steel blue - #B2B5E0
          500: "#8A90C8",
          600: "#6B72B0",  // Links - darkened for contrast
          700: "#555A90",
          800: "#434770",
          900: "#353958",
        },
        // Warm off-white for cards
        warmwhite: {
          50: "#FAF7F4",
          100: "#F8F5F2",  // Warm off-white - #F8F5F2 (cards)
          200: "#EBE2D7",
        },
        // White for inputs
        white: {
          DEFAULT: "#FFFFFF",
        },
        // Status colours (tuned for beige/warmwhite backgrounds)
        emerald: {
          50: "#ECFDF5",
          100: "#D1FAE5",
          200: "#A7F3D0",
          300: "#6EE7B7",
          400: "#34D399",
          500: "#10B981",
          600: "#059669",
          700: "#047857",
          800: "#065F46",
          900: "#064E3B",
        },
        amber: {
          50: "#FFFBEB",
          100: "#FEF3C7",
          200: "#FDE68A",
          300: "#FCD34D",
          400: "#FBBF24",
          500: "#F59E0B",
          600: "#D97706",
          700: "#B45309",
          800: "#92400E",
          900: "#78350F",
        },
        rose: {
          50: "#FFF1F2",
          100: "#FFE4E6",
          200: "#FECDD3",
          300: "#FDA4AF",
          400: "#FB7185",
          500: "#F43F5E",
          600: "#E11D48",
          700: "#BE123C",
          800: "#9F1239",
          900: "#881337",
        },
      },
      boxShadow: {
        card: "0 1px 3px rgba(50, 50, 50, 0.06), 0 4px 12px -2px rgba(50, 50, 50, 0.05)",
        elevated: "0 10px 25px -3px rgba(50, 50, 50, 0.08), 0 4px 6px -2px rgba(50, 50, 50, 0.04)",
        modal: "0 25px 50px -12px rgba(50, 50, 50, 0.2), 0 10px 10px -5px rgba(50, 50, 50, 0.03)",
        tooltip: "0 10px 15px -3px rgba(50, 50, 50, 0.08), 0 4px 6px -2px rgba(50, 50, 50, 0.04)",
        dropdown: "0 10px 15px -3px rgba(50, 50, 50, 0.08), 0 4px 6px -2px rgba(50, 50, 50, 0.04)",
      },
      fontFamily: {
        sans: [
          '"Inter"',
          '"Segoe UI Variable"',
          '"Segoe UI"',
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "sans-serif",
        ],
        mono: [
          '"JetBrains Mono"',
          '"Fira Code"',
          "ui-monospace",
          "SFMono-Regular",
          "Menlo",
          "monospace",
        ],
      },
      fontSize: {
        "display-xl": ["3.75rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }],
        "display-lg": ["3rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }],
        "display-md": ["2.25rem", { lineHeight: "1.15", letterSpacing: "-0.01em" }],
        "display-sm": ["1.875rem", { lineHeight: "1.2", letterSpacing: "0" }],
        h1: ["2.25rem", { lineHeight: "1.25", letterSpacing: "-0.01em" }],
        h2: ["1.875rem", { lineHeight: "1.3", letterSpacing: "0" }],
        h3: ["1.5rem", { lineHeight: "1.35", letterSpacing: "0" }],
        h4: ["1.25rem", { lineHeight: "1.4", letterSpacing: "0" }],
        h5: ["1.125rem", { lineHeight: "1.45", letterSpacing: "0" }],
        h6: ["1rem", { lineHeight: "1.5", letterSpacing: "0" }],
        "body-xl": ["1.125rem", { lineHeight: "1.6", letterSpacing: "0" }],
        "body-lg": ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],
        body: ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],
        "body-sm": ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
        caption: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0.01em" }],
        eyebrow: ["0.75rem", { lineHeight: "1.5", letterSpacing: "0.1em" }],
        button: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
        input: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
        label: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0" }],
        tableCell: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
      },
      spacing: {
        0: "0",
        1: "0.25rem",
        2: "0.5rem",
        3: "0.75rem",
        4: "1rem",
        5: "1.25rem",
        6: "1.5rem",
        7: "1.75rem",
        8: "2rem",
        9: "2.25rem",
        10: "2.5rem",
        11: "2.75rem",
        12: "3rem",
        14: "3.5rem",
        16: "4rem",
        20: "5rem",
        24: "6rem",
        28: "7rem",
        32: "8rem",
      },
      borderRadius: {
        none: "0",
        sm: "0.25rem",
        md: "0.375rem",
        lg: "0.5rem",
        xl: "0.75rem",
        "2xl": "1rem",
        "3xl": "1.5rem",
        full: "9999px",
      },
      transitionDuration: {
        instant: "0ms",
        fast: "100ms",
        fast2: "150ms",
        normal: "200ms",
        slow: "300ms",
        slow2: "500ms",
      },
      transitionTimingFunction: {
        linear: "linear",
        easeIn: "cubic-bezier(0.4, 0, 1, 1)",
        easeOut: "cubic-bezier(0, 0, 0.2, 1)",
        easeInOut: "cubic-bezier(0.4, 0, 0.2, 1)",
        spring: "cubic-bezier(0.34, 1.56, 0.64, 1)",
      },
      zIndex: {
        hide: "-1",
        base: "0",
        dropdown: "100",
        sticky: "200",
        fixed: "300",
        modalBackdrop: "400",
        modal: "500",
        popover: "600",
        tooltip: "700",
        toast: "800",
        max: "9999",
      },
      maxWidth: {
        xs: "320px",
        sm: "640px",
        md: "768px",
        lg: "1024px",
        xl: "1280px",
        "2xl": "1400px",
        "3xl": "1600px",
        full: "100%",
      },
      animation: {
        "slide-up": "slide-up 0.3s ease-out forwards",
        "slide-down": "slide-down 0.3s ease-out forwards",
        "fade-in": "fade-in 0.2s ease-out forwards",
        "fade-out": "fade-out 0.2s ease-in forwards",
        "pulse-soft": "pulse-soft 2s ease-in-out infinite",
        spin: "spin 1s linear infinite",
      },
      keyframes: {
        "slide-up": {
          "0%": { opacity: "0", transform: "translateY(8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "slide-down": {
          "0%": { opacity: "0", transform: "translateY(-8px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
        "fade-out": {
          "0%": { opacity: "1" },
          "100%": { opacity: "0" },
        },
        "pulse-soft": {
          "0%, 100%": { opacity: "0.6" },
          "50%": { opacity: "1" },
        },
        spin: {
          "0%": { transform: "rotate(0deg)" },
          "100%": { transform: "rotate(360deg)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;