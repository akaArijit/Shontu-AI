/**
 * MFD Dashboard Design Tokens - Dark Theme
 * Single source of truth for all design decisions.
 * Dark ink background, parchment text, copper accents, sage highlights.
 */

// ============================================================================
// COLOUR PALETTE
// ============================================================================

/**
 * Semantic colour aliases mapped to the Tailwind palette.
 * Dark ink background, parchment text, copper accents, sage highlights.
 */
export const colors = {
  // Brand colours
  brand: {
    primary: "copper",        // Copper primary
    primaryHover: "copper/80",
    primaryLight: "peach-100",
    accent: "copper",         // Copper accent
    accentHover: "copper/80",
    accentLight: "peach-100",
  },

  // Semantic status colours
  status: {
    success: "sage",          // Ahead, positive returns
    warning: "amber",         // Needs review, partial data
    danger: "rose",           // Behind, errors
    neutral: "warm",          // In line, unavailable
    info: "copper",           // Mappings, benchmarks
  },

  // Surface colours (dark mode - ink base)
  surface: {
    base: "ink-950",          // #12100e - Page background
    elevated: "ink-900",      // #171411 - Cards, panels
    overlay: "ink-900",       // Modals, dropdowns
    panel: "ink-800",         // Panel backgrounds
    panelMuted: "ink-850",    // Muted panels
  },

  // Border colours
  border: {
    subtle: "warm-100/10",    // Subtle borders
    default: "warm-100/15",   // Default borders
    strong: "warm-200",       // Strong borders
    focus: "copper-400/55",   // Focus rings
  },

  // Text colours
  text: {
    primary: "parchment-100",   // #f1ebe2 - Primary text
    secondary: "parchment-300", // #c1b5a5 - Secondary text
    muted: "parchment-400",     // #9c8f80 - Muted text
    subtle: "parchment-500",    // #7b7065 - Subtle text
    inverse: "ink-950",         // On light backgrounds
    link: "copper-300",         // Links
    accent: "copper-300",       // Accent text
  },

  // State overlays
  overlay: {
    scrim: "rgba(0, 0, 0, 0.6)",
    scrimLight: "rgba(0, 0, 0, 0.3)",
  },
} as const;

// ============================================================================
// TYPOGRAPHY SCALE - Minimum 16px body, 14px table text
// ============================================================================

export const typography = {
  fontFamily: {
    sans: [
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
    "display-xl": ["3.75rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }],
    "display-lg": ["3rem", { lineHeight: "1.1", letterSpacing: "-0.02em" }],
    "display-md": ["2.25rem", { lineHeight: "1.15", letterSpacing: "-0.01em" }],
    "display-sm": ["1.875rem", { lineHeight: "1.2", letterSpacing: "0" }],

    // Headings
    h1: ["2.25rem", { lineHeight: "1.25", letterSpacing: "-0.01em" }],
    h2: ["1.875rem", { lineHeight: "1.3", letterSpacing: "0" }],
    h3: ["1.5rem", { lineHeight: "1.35", letterSpacing: "0" }],
    h4: ["1.25rem", { lineHeight: "1.4", letterSpacing: "0" }],
    h5: ["1.125rem", { lineHeight: "1.45", letterSpacing: "0" }],
    h6: ["1rem", { lineHeight: "1.5", letterSpacing: "0" }],

    // Body - minimum 16px
    "body-xl": ["1.125rem", { lineHeight: "1.6", letterSpacing: "0" }],
    "body-lg": ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],
    body: ["1rem", { lineHeight: "1.6", letterSpacing: "0" }],
    "body-sm": ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
    caption: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0.01em" }],

    // UI Elements - minimum 14px for table text
    eyebrow: ["0.75rem", { lineHeight: "1.5", letterSpacing: "0.1em" }],
    button: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
    input: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
    label: ["0.8125rem", { lineHeight: "1.5", letterSpacing: "0" }],
    tableCell: ["0.875rem", { lineHeight: "1.5", letterSpacing: "0" }],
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
} as const;

export const space = {
  none: spacing[0],
  xs: spacing[1],
  sm: spacing[2],
  md: spacing[4],
  lg: spacing[6],
  xl: spacing[8],
  "2xl": spacing[12],
  "3xl": spacing[16],
} as const;

// ============================================================================
// BORDER RADIUS
// ============================================================================

export const borderRadius = {
  none: "0",
  sm: "0.25rem",
  md: "0.375rem",
  lg: "0.5rem",
  xl: "0.75rem",
  "2xl": "1rem",
  "3xl": "1.5rem",
  full: "9999px",
} as const;

export const radius = {
  none: "0",
  sm: "0.25rem",
  default: "0.5rem",
  md: "0.5rem",
  lg: "0.75rem",
  xl: "1rem",
  "2xl": "1.5rem",
  full: "9999px",
} as const;

// ============================================================================
// SHADOWS
// ============================================================================

export const shadows = {
  none: "none",
  xs: "0 1px 2px rgba(8, 6, 5, 0.05)",
  sm: "0 1px 2px rgba(8, 6, 5, 0.05), 0 1px 3px rgba(8, 6, 5, 0.1)",
  default: "0 1px 3px rgba(8, 6, 5, 0.1), 0 1px 2px rgba(8, 6, 5, 0.06)",
  md: "0 4px 6px -1px rgba(8, 6, 5, 0.1), 0 2px 4px -1px rgba(8, 6, 5, 0.06)",
  lg: "0 10px 15px -3px rgba(8, 6, 5, 0.1), 0 4px 6px -2px rgba(8, 6, 5, 0.05)",
  xl: "0 20px 25px -5px rgba(8, 6, 5, 0.1), 0 10px 10px -5px rgba(8, 6, 5, 0.04)",
  "2xl": "0 25px 50px -12px rgba(8, 6, 5, 0.25)",
  inner: "inset 0 2px 4px rgba(8, 6, 5, 0.06)",

  card: "inset 0 1px 0 rgba(255, 244, 231, 0.045), 0 16px 38px rgba(8, 6, 5, 0.28)",
  canvas: "inset 0 1px 0 rgba(255, 250, 244, 0.5), 0 18px 40px rgba(8, 6, 5, 0.26)",
} as const;

export const shadow = {
  none: "none",
  card: "inset 0 1px 0 rgba(255, 244, 231, 0.045), 0 16px 38px rgba(8, 6, 5, 0.28)",
  elevated: "0 10px 25px -3px rgba(8, 6, 5, 0.1), 0 4px 6px -2px rgba(8, 6, 5, 0.05)",
  modal: "0 25px 50px -12px rgba(8, 6, 5, 0.25), 0 10px 10px -5px rgba(8, 6, 5, 0.04)",
  tooltip: "0 10px 15px -3px rgba(8, 6, 5, 0.1), 0 4px 6px -2px rgba(8, 6, 5, 0.05)",
  dropdown: "0 10px 15px -3px rgba(8, 6, 5, 0.1), 0 4px 6px -2px rgba(8, 6, 5, 0.05)",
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
  zIndex,
  breakpoints,
  container: container,
  componentSizes,
  animation,
} as const;

export default tokens;