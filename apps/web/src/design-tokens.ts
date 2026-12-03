/**
 * MFD Dashboard Design Tokens
 * Single source of truth for all design decisions.
 * Beige base, dark grey text, pastel purple accents, light steel blue highlights.
 */

// ============================================================================
// COLOUR PALETTE
// ============================================================================

/**
 * Semantic colour aliases mapped to the Tailwind palette.
 * Beige base, dark grey text, pastel purple accents, light steel blue highlights.
 */
export const colors = {
  // Brand colours
  brand: {
    primary: "darkgrey",        // #323232 - Dark grey primary
    primaryHover: "darkgrey/80", // Dark grey with opacity
    primaryLight: "beige-50",   // Light beige
    accent: "purple-pastel",    // #C5ADC5 - Pastel purple accent
    accentHover: "purple-pastel/80",
    accentLight: "purple-pastel/10",
  },

  // Semantic status colours (financial dashboard appropriate)
  status: {
    success: "emerald",   // Ahead, positive returns
    warning: "amber",     // Needs review, partial data
    danger: "rose",       // Behind, errors
    neutral: "slate",     // In line, unavailable
    info: "steelblue",    // Mappings, benchmarks
  },

  // Surface colours (light mode - beige base)
  surface: {
    base: "beige-100",           // #DDD0C8 - Page background
    elevated: "beige-50",        // #F2ECE7 - Cards, panels
    overlay: "beige-100",        // Modals, dropdowns
    panel: "beige-100",          // Panel backgrounds
    panelMuted: "beige-200",     // Muted panels
  },

  // Border colours
  border: {
    subtle: "beige-300/50",      // Subtle borders
    default: "beige-300",        // Default borders #C4B3A8
    strong: "beige-400",         // Strong borders
    focus: "steelblue-500/50",   // Focus rings
  },

  // Text colours
  text: {
    primary: "darkgrey-900",      // #323232 - Primary text
    secondary: "darkgrey-600",    // #5A5552 - Secondary text
    muted: "darkgrey-400",        // #6B6560 - Muted text
    subtle: "darkgrey-500",       // Subtle text
    inverse: "beige-100",         // On dark backgrounds
    link: "steelblue-600",        // Links
    accent: "purple-pastel-700",  // Accent text
  },

  // State overlays
  overlay: {
    scrim: "rgba(50, 50, 50, 0.6)",       // Modal backdrop
    scrimLight: "rgba(50, 50, 50, 0.3)",  // Lighter scrim
  },
} as const;

// ============================================================================
// TYPOGRAPHY SCALE
// ============================================================================

export const typography = {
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
    // Display
    "display-xl": ["3.75rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }], // 60px
    "display-lg": ["3rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }],   // 48px
    "display-md": ["2.25rem", { lineHeight: "1.15", letterSpacing: "-0.01em" }], // 36px
    "display-sm": ["1.875rem", { lineHeight: "1.2", letterSpacing: "0" }],      // 30px

    // Headings
    h1: ["2.25rem", { lineHeight: "1.25", letterSpacing: "-0.01em" }], // 36px
    h2: ["1.875rem", { lineHeight: "1.3", letterSpacing: "0" }],       // 30px
    h3: ["1.5rem", { lineHeight: "1.35", letterSpacing: "0" }],        // 24px
    h4: ["1.25rem", { lineHeight: "1.4", letterSpacing: "0" }],        // 20px
    h5: ["1.125rem", { lineHeight: "1.45", letterSpacing: "0" }],      // 18px
    h6: ["1rem", { lineHeight: "1.5", letterSpacing: "0" }],           // 16px

    // Body
    "body-xl": ["1.125rem", { lineHeight: "1.6", letterSpacing: "0" }], // 18px
    "body-lg": ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],     // 16px
    body: ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],         // 16px
    "body-sm": ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }], // 14px
    caption: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0.01em" }], // 13px

    // UI Elements
    eyebrow: ["0.75rem", { lineHeight: "1.5", letterSpacing: "0.1em" }], // 12px
    button: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }], // 14px
    input: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],  // 14px
    label: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0" }],   // 13px
    tableCell: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }], // 14px minimum
  },

  fontWeight: {
    light: 300,
    normal: 400,
    medium: 500,
    semibold: 600,
    bold: 700,
  },

  lineHeight: {
    tight: 1.1,
    snug: 1.375,
    normal: 1.6,
    relaxed: 1.75,
  },

  letterSpacing: {
    tight: "-0.02em",
    normal: "0",
    wide: "0.02em",
    wider: "0.1em",
    widest: "0.16em",
  },
} as const;

// ============================================================================
// SPACING SCALE (4px base unit)
// ============================================================================

export const spacing = {
  0: "0",
  1: "0.25rem",  // 4px
  2: "0.5rem",   // 8px
  3: "0.75rem",  // 12px
  4: "1rem",     // 16px
  5: "1.25rem",  // 20px
  6: "1.5rem",   // 24px
  7: "1.75rem",  // 28px
  8: "2rem",     // 32px
  9: "2.25rem",  // 36px
  10: "2.5rem",  // 40px
  11: "2.75rem", // 44px
  12: "3rem",    // 48px
  14: "3.5rem",  // 56px
  16: "4rem",    // 64px
  20: "5rem",    // 80px
  24: "6rem",    // 96px
  28: "7rem",    // 112px
  32: "8rem",    // 128px
} as const;

// Semantic spacing aliases
export const space = {
  none: spacing[0],
  xs: spacing[1],     // 4px
  sm: spacing[2],     // 8px
  md: spacing[4],     // 16px
  lg: spacing[6],     // 24px
  xl: spacing[8],     // 32px
  "2xl": spacing[12], // 48px
  "3xl": spacing[16], // 64px
} as const;

// ============================================================================
// BORDER RADIUS
// ============================================================================

export const borderRadius = {
  none: "0",
  sm: "0.25rem",    // 4px
  md: "0.375rem",   // 6px
  lg: "0.5rem",     // 8px
  xl: "0.75rem",    // 12px
  "2xl": "1rem",    // 16px
  "3xl": "1.5rem",  // 24px
  full: "9999px",
} as const;

// Semantic radius aliases
export const radius = {
  none: "0",
  sm: "0.25rem",
  default: "0.5rem",   // Default for inputs, buttons
  md: "0.5rem",
  lg: "0.75rem",       // Cards, panels
  xl: "1rem",          // Modals, dialogs
  "2xl": "1.5rem",     // Large modals
  full: "9999px",      // Pills, badges
} as const;

// ============================================================================
// SHADOWS
// ============================================================================

export const shadows = {
  none: "none",
  xs: "0 1px 2px rgba(50, 50, 50, 0.05)",
  sm: "0 1px 2px rgba(50, 50, 50, 0.05), 0 1px 3px rgba(50, 50, 50, 0.1)",
  default: "0 1px 3px rgba(50, 50, 50, 0.1), 0 1px 2px rgba(50, 50, 50, 0.06)",
  md: "0 4px 6px -1px rgba(50, 50, 50, 0.1), 0 2px 4px -1px rgba(50, 50, 50, 0.06)",
  lg: "0 10px 15px -3px rgba(50, 50, 50, 0.1), 0 4px 6px -2px rgba(50, 50, 50, 0.05)",
  xl: "0 20px 25px -5px rgba(50, 50, 50, 0.1), 0 10px 10px -5px rgba(50, 50, 50, 0.04)",
  "2xl": "0 25px 50px -12px rgba(50, 50, 50, 0.25)",
  inner: "inset 0 2px 4px rgba(50, 50, 50, 0.06)",

  // Soft card shadows for new design
  card: "0 1px 3px rgba(50, 50, 50, 0.08), 0 4px 12px -2px rgba(50, 50, 50, 0.08)",
  canvas: "0 4px 24px -4px rgba(50, 50, 50, 0.12), 0 2px 8px -2px rgba(50, 50, 50, 0.08)",
} as const;

// Semantic shadow aliases
export const shadow = {
  none: "none",
  card: "0 1px 3px rgba(50, 50, 50, 0.08), 0 4px 12px -2px rgba(50, 50, 50, 0.08)",
  elevated: "0 10px 25px -3px rgba(50, 50, 50, 0.1), 0 4px 6px -2px rgba(50, 50, 50, 0.05)",
  modal: "0 25px 50px -12px rgba(50, 50, 50, 0.25), 0 10px 10px -5px rgba(50, 50, 50, 0.04)",
  tooltip: "0 10px 15px -3px rgba(50, 50, 50, 0.1), 0 4px 6px -2px rgba(50, 50, 50, 0.05)",
  dropdown: "0 10px 15px -3px rgba(50, 50, 50, 0.1), 0 4px 6px -2px rgba(50, 50, 50, 0.05)",
} as const;

// ============================================================================
// TRANSITIONS
// ============================================================================

export const transitions = {
  duration: {
    instant: "0ms",
    fast: "100ms",
    fast2: "150ms",
    normal: "200ms",
    slow: "300ms",
    slow2: "500ms",
  },
  easing: {
    linear: "linear",
    easeIn: "cubic-bezier(0.4, 0, 1, 1)",
    easeOut: "cubic-bezier(0, 0, 0.2, 1)",
    easeInOut: "cubic-bezier(0.4, 0, 0.2, 1)",
    spring: "cubic-bezier(0.34, 1.56, 0.64, 1)",
  },
} as const;

// ============================================================================
// BREAKPOINTS
// ============================================================================

export const breakpoints = {
  xs: "320px",
  sm: "640px",
  md: "768px",
  lg: "1024px",
  xl: "1280px",
  "2xl": "1536px",
} as const;

// ============================================================================
// Z-INDEX SCALE
// ============================================================================

export const zIndex = {
  hide: -1,
  base: 0,
  dropdown: 100,
  sticky: 200,
  fixed: 300,
  modalBackdrop: 400,
  modal: 500,
  popover: 600,
  tooltip: 700,
  toast: 800,
  max: 9999,
} as const;

// ============================================================================
// COMPONENT STATE VARIANTS
// ============================================================================

export const componentStates = {
  // Button states
  button: {
    default: "bg-darkgrey-900 text-beige-100 hover:bg-purple-pastel hover:text-darkgrey-900",
    secondary: "bg-steelblue-500 text-darkgrey-900 hover:bg-steelblue-600",
    ghost: "bg-transparent hover:bg-purple-pastel/10",
    danger: "bg-rose-500 text-beige-100 hover:bg-rose-600",
    ghostDanger: "text-rose-600 hover:bg-rose-50",
    disabled: "opacity-40 cursor-not-allowed",
  },

  // Input states
  input: {
    default: "border-beige-300 bg-warmwhite",
    hover: "hover:border-beige-400",
    focus: "focus:border-steelblue-500 focus:ring-2 focus:ring-steelblue-500/20",
    error: "border-rose-400 focus:border-rose-400 focus:ring-2 focus:ring-rose-400/20",
    disabled: "opacity-40 cursor-not-allowed",
  },

  // Card states
  card: {
    default: "border-beige-300 bg-beige-50 shadow-card",
    hover: "hover:border-beige-400 hover:bg-beige-100",
    selected: "border-purple-pastel/30 bg-purple-pastel/10",
  },

  // Badge tones (status colours)
  badge: {
    success: "bg-emerald-50 text-emerald-700 ring-emerald-200",
    warning: "bg-amber-50 text-amber-700 ring-amber-200",
    danger: "bg-rose-50 text-rose-700 ring-rose-200",
    neutral: "bg-beige-200 text-darkgrey-600 ring-beige-300",
    info: "bg-steelblue-50 text-steelblue-700 ring-steelblue-200",
  },

  // Focus ring
  focusRing: "focus:outline-none focus-visible:ring-2 focus-visible:ring-steelblue-500/50 focus-visible:ring-offset-2 focus-visible:ring-offset-beige-100",
} as const;

// ============================================================================
// CONTAINER WIDTHS
// ============================================================================

export const container = {
  xs: "320px",
  sm: "640px",
  md: "768px",
  lg: "1024px",
  xl: "1280px",
  "2xl": "1400px",
  "3xl": "1600px",
  full: "100%",
} as const;

// ============================================================================
// COMPONENT SIZE VARIANTS
// ============================================================================

export const componentSizes = {
  button: {
    xs: "px-2.5 py-1 text-[11px]",
    sm: "px-3 py-1.5 text-[12px]",
    md: "px-4 py-2 text-sm",
    lg: "px-6 py-3 text-base",
    xl: "px-8 py-4 text-lg",
  },
  input: {
    sm: "px-2.5 py-1.5 text-sm",
    md: "px-3 py-2 text-sm",
    lg: "px-4 py-3 text-base",
  },
  card: {
    sm: "p-3",
    md: "p-4",
    lg: "p-6",
  },
  modal: {
    sm: "max-w-md",
    md: "max-w-lg",
    lg: "max-w-2xl",
    xl: "max-w-4xl",
    full: "max-w-[90vw]",
  },
} as const;

// ============================================================================
// ANIMATION TIMING
// ============================================================================

export const animation = {
  duration: {
    instant: "0ms",
    fast: "100ms",
    fast2: "150ms",
    normal: "200ms",
    slow: "300ms",
    slow2: "500ms",
  },
  easing: {
    linear: "linear",
    easeIn: "cubic-bezier(0.4, 0, 1, 1)",
    easeOut: "cubic-bezier(0, 0, 0.2, 1)",
    easeInOut: "cubic-bezier(0.4, 0, 0.2, 1)",
    spring: "cubic-bezier(0.34, 1.56, 0.64, 1)",
  },
} as const;

// ============================================================================
// EXPORT ALL TOKENS
// ============================================================================

export const tokens = {
  colors,
  typography,
  spacing,
  space,
  borderRadius,
  radius,
  shadows,
  shadow,
  transitions: transitions,
  componentStates,
  zIndex,
  breakpoints,
  container: container,
  componentSizes,
  animation,
} as const;

export default tokens;