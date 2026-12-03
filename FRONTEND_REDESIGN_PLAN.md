# FE-R-001: Hallmark-Style Frontend Redesign Plan

## Executive Summary

Transform the MFD Dashboard frontend from a functional but generic-looking AI-generated interface into a **clean, modern, premium, professional mutual-fund dashboard** using the existing sophisticated design system as the foundation, elevated with Hallmark-style premium design principles.

**Current State**: Functional but generic-looking AI-generated interface
**Target State**: Clean, modern, premium, professional mutual-fund dashboard suitable for showing to a mentor

---

## Current Frontend Architecture Analysis

### Technology Stack
- **Framework**: Next.js 16.4.6 (App Router) with React 19.3.1
- **Styling**: Tailwind CSS 3.4.19 with custom design system
- **Language**: TypeScript 5.9.3
- **State Management**: React hooks (useState, useEffect, useCallback, useMemo, useRef)
- **API Integration**: Custom fetch wrapper with FormData support
- **Charts**: Custom SVG-based benchmark graph (no external charting library)
- **Build**: Next.js with TypeScript, PostCSS, Autoprefixer

### Existing Design System (Strong Foundation)
```typescript
// tailwind.config.ts - Already sophisticated!
colors: {
  ink: { 950: "#12100e", 900: "#171411", 850: "#1a1714", 800: "#1e1b17", 750: "#24201c", 700: "#2b2621", 600: "#3a332c" },
  parchment: { 50: "#fbf7f1", 100: "#f1ebe2", 200: "#ded4c6", 300: "#c1b5a5", 400: "#9c8f80", 500: "#7b7065", 600: "#655b51" },
  copper: { 200: "#f0c7a8", 300: "#dfa273", 400: "#cf8452", 500: "#b96a3a", 600: "#9a542c", 700: "#9a542c", 700: "#7a4022" },
  warm: { 100: "#e7dacb", 200: "#cbb9a6", 300: "#a9917c", 400: "#7e6a58", 500: "#5c4c3f", 600: "#443830", 700: "#302720" },
  peach: { 100: "#faf3ec", 200: "#f4e8dc", 300: "#ecdccf", 400: "#dbc4b2" },
  sage: { 300: "#a8b8a9", 400: "#879b8b", 500: "#6b7f70" }
}
```

### Current Pages & Components

| Page | Component | Status |
|------|-----------|--------|
| `/` (Dashboard) | `DashboardClient` | Main upload/preview/confirm flow |
| `/graph` | `BenchmarkGraphClient` | Interactive SVG benchmark graph |
| `/benchmarks` | `BenchmarkClient` | Benchmark data/mappings management |
| `/business-review` | `BusinessReviewClient` | Folio review, data quality, concentration |

**Key Components**: `DashboardClient`, `BenchmarkGraph`, `FolioTable`, `FolioDetailDialog`, `UploadPanel`, `PreviewPanel`, `BusinessReviewTable`, `BenchmarkGraph`, `AppNav`, `Badge`, `Toast`, `ImportProgress`, `SummaryCards`, `ReviewStatusPanel`, `BusinessConcentration`, `DataQualityReview`, `ReviewStatusPanel`, `UploadPanel`, `PreviewPanel`, `FolioTable`, `FolioDetailDialog`, `BusinessReviewTable`, `BusinessReviewClient`, `BenchmarkGraph`, `BenchmarkGraphClient`, `BenchmarkClient`, `BusinessReviewClient`, `DashboardClient`, `BenchmarkGraphInspector`, `BenchmarkGraphClient`, `BenchmarkHealthCards`, `BusinessReviewClient`, `BusinessReviewTable`, `BusinessConcentration`, `ClientSummaryTable`, `DataQualityReview`, `FolioDetailDialog`, `FolioLeaderboard`, `FolioTable`, `ImportProgress`, `IssuesPanel`, `PreviewPanel`, `ReconciliationPanel`, `ReviewStatusPanel`, `SummaryCards`, `Toast`, `UploadPanel`, `UnmatchedPortfolioPanel`, `UploadPanel`, `AppNav`, `Badge`, `BenchmarkClient`, `BenchmarkGraph`, `BenchmarkGraphClient`, `BenchmarkGraphInspector`, `BenchmarkGraphClient`, `BenchmarkHealthCards`, `BusinessConcentration`, `BusinessReviewClient`, `BusinessReviewTable`, `ClientSummaryTable`, `DataQualityReview`, `FolioDetailDialog`, `FolioLeaderboard`, `FolioTable`, `ImportProgress`, `IssuesPanel`, `PreviewPanel`, `ReconciliationPanel`, `ReviewStatusPanel`, `SummaryCards`, `Toast`, `UploadPanel`, `UnmatchedPortfolioPanel`.

---

## Hallmark-Style Design Principles

Based on the skill description, Hallmark-style means:
- **Clean, modern, premium, professional** - not generic AI-generated
- **Visually polished, easy to read, fast, responsive**
- **Suitable for showing to a mentor** - professional credibility
- **Consistent visual hierarchy, clear typography, consistent spacing**
- **Professional colour palette suitable for financial dashboard**
- **No random colours, inconsistent fonts, cluttered cards, generic AI layouts**

### Hallmark Design Principles Applied to Financial Dashboard

| Principle | Application |
|-----------|-------------|
| **Visual Hierarchy** | Clear typographic scale, consistent spacing, purposeful colour |
| **Typography** | Segoe UI Variable / Inter with clear scale (eyebrow, h1-h4, body, caption) |
| **Colour System** | Professional financial palette (emerald/rose/amber/slate/copper) |
| **Spacing System** | Consistent 4px base unit, rhythmic vertical rhythm |
| **Components** | Consistent border radius (rounded-xl/2xl), shadows, hover states |
| **Motion** | Purposeful transitions (150-300ms), no gratuitous animation |
| **Data Density** | High information density without clutter |
| **Accessibility** | WCAG AA contrast, focus states, keyboard navigation |

---

## Redesign Plan - Phase by Phase

### Phase 1: Design System Foundation (Week 1)
**Goal**: Establish rock-solid design system foundation

#### 1.1 Enhanced Design Tokens
- **Typography Scale**: Define complete scale (eyebrow, h1-h4, body-lg, body, body-sm, caption, mono)
- **Spacing Scale**: 4px base unit, consistent vertical rhythm
- **Shadow System**: Layered shadows (card, elevated, modal, toast)
- **Border Radius Scale**: Consistent radius scale (sm, md, lg, xl, 2xl, full)
- **Transition System**: Standardized durations (150ms, 200ms, 300ms) and easings

#### 1.2 Component Library Foundation
- **Button System**: Primary, secondary, ghost, danger, icon-only variants
- **Form Components**: Input, Select, Textarea, Checkbox, Radio, Switch
- **Data Display**: Table, Card, Stat Card, Badge, Avatar, Tooltip
- **Navigation**: Sidebar, Tabs, Breadcrumbs, Pagination
- **Feedback**: Toast, Modal, Alert, Progress, Skeleton, Empty State
- **Data Visualization**: Chart containers, Sparklines, Status Indicators

#### 1.3 CSS Architecture
- Organize globals.css with clear layers
- CSS custom properties for theming (dark/light ready)
- Component-scoped CSS where needed

### Phase 2: Core Layout & Navigation (Week 1-2)
**Goal**: Solid app shell with professional navigation

#### 2.1 App Shell (`layout.tsx` + `globals.css`)
- Consistent page container with max-width
- Proper viewport handling
- Dark mode foundation (already dark-only)
- Proper font loading (Segoe UI Variable already configured)

#### 2.2 Navigation System
- **AppNav** → Enhanced with:
  - Better active states
  - Keyboard navigation
  - Mobile-responsive (collapsible)
  - Breadcrumb support
- **Page Headers**: Consistent pattern across all pages
  - Title + subtitle + actions
  - Breadcrumbs where useful
  - Consistent padding/margins

#### 2.3 Page Layout Patterns
- **Dashboard Pages**: Header + Summary Cards + Content Sections
- **Table Pages**: Header + Filters + Table + Pagination
- **Detail Views**: Header + Status Banner + Grid Layout + Actions
- **Forms**: Consistent field layout, validation, error states

### Phase 3: Dashboard Page Redesign (Week 2)
**Goal**: Premium dashboard that's visually strong and easy to scan

#### 3.1 Header Section
- **Title + Status Badge**: "MFD Portfolio Dashboard" + "Local only" + "Graph available/Upload required"
- **Description**: Clear, concise purpose statement
- **Quick Actions**: Primary (Open Graph), Secondary (Benchmark Data)

#### 3.2 Snapshot Stat Cards (Enhanced)
- **Design**: Glass-panel cards with consistent padding
- **Metrics**: Clients, Folios, Transactions, Mappings Reviewed, Comparisons Ready
- **Visual**: Clear icon + label + value + note
- **Responsive**: 1 col mobile → 2 col tablet → 5 col desktop

#### 3.3 Warning/Alert Section
- **Design**: Amber-border cards with clear icons
- **Content**: Mappings needing review, missing TRI dates, unmatched folios, reconciliation warnings
- **Actions**: Direct links to relevant pages

#### 3.4 Upload Panel (Redesigned)
- **Layout**: 4-column grid (1-col mobile → 2-col tablet → 4-col desktop)
- **File Slots**: Clear labels, hints, file name hints, validation
- **Drag & Drop**: Visual feedback, progress indication
- **Preview Button**: Prominent primary action with clear states

#### 3.5 Danger Zone
- **Design**: Rose-border panel with clear warning
- **Action**: Delete button with confirmation modal

### Phase 4: Benchmark Graph Redesign (Week 2-3)
**Goal**: Premium interactive graph that's clear, readable, and interactive

#### 4.1 Graph Canvas
- **Background**: Subtle radial gradients (already good)
- **Grid**: Subtle major/minor grid lines
- **Clusters**: Nucleus with halo, folio connections
- **Labels**: Smart label placement with collision avoidance

#### 4.2 Cluster Visualization
- **Nucleus**: Filled with gradient, folio count
- **Halo**: Pulsing for matched clusters
- **Labels**: Multi-line with summary stats
- **Status Indicators**: Review state badges

#### 4.3 Folio Nodes
- **Visual Encoding**: Colour by status (ahead/behind/in-line/unmapped/etc.)
- **Connections**: Subtle lines to cluster nucleus
- **Labels**: Smart placement with collision avoidance
- **Interaction**: Hover tooltips, click selection, keyboard navigation

#### 4.4 Tooltips & Inspection
- **Folio Tooltip**: Client, folio, scheme, benchmark, values, returns, status
- **Cluster Tooltip**: Stats breakdown, average difference, review state
- **Keyboard Navigation**: Tab/Enter/Space for accessibility

#### 4.5 Controls & Viewport
- **Zoom/Pan**: Smooth animated transitions
- **Fit All / Fit Selection**: One-click viewport fitting
- **Search/Filter**: Highlight matches, dim others
- **Fullscreen Mode**: Immersive viewing

### Phase 5: Business Review & Tables (Week 3)
**Goal**: Professional data tables and review screens

#### 5.1 Folio Table (`FolioTable.tsx`)
- **Sticky Header**: Frozen column headers
- **Horizontal Scroll**: Smooth with column width optimization
- **Row Hover**: Subtle highlight with transition
- **Status Badges**: Consistent colour coding
- **Detail Button**: Clear affordance, keyboard accessible
- **Responsive**: Horizontal scroll on mobile, full width on desktop

#### 5.2 Folio Detail Dialog
- **Layout**: Grid-based with consistent spacing
- **Status Banner**: Prominent with plain-English explanation
- **Metrics Grid**: 2-col mobile → 3-col desktop
- **Benchmark Comparison**: Clear difference display with explanation
- **Missing Dates Panel**: Clear list with explanation

#### 5.3 Business Review Page
- **Summary Cards**: 6-column grid with tone-coded values
- **Filter Bar**: Sticky, well-organized, clear active states
- **Table**: Professional with sorting, filtering, pagination
- **Concentration Section**: Visual breakdown by benchmark/client
- **Data Quality Review**: Clear issue categorization

### Phase 6: Admin & Utility Screens (Week 3-4)
**Goal**: Consistent, professional admin screens

#### 6.1 Import/Preview Flow
- **UploadPanel**: Already good, refine validation feedback
- **PreviewPanel**: Enhanced count cards, clearer file reports
- **ImportProgress**: Better progress visualization

#### 6.2 Benchmark Data Screens
- **Benchmark Mappings Table**: Clean table with inline editing
- **Coverage Report**: Clear status cards with missing dates
- **TRI Refresh**: Better progress indication

#### 6.3 Admin Screens
- **Duplicate/Orphan Reports**: Clean tables with resolution actions
- **Archive Viewer**: Clear historical snapshots
- **TRI Job Monitor**: Real-time progress with clear status

### Phase 7: Forms, Feedback & States (Week 4)
**Goal**: Professional form UX and feedback system

#### 7.1 Form Components
- **Inputs**: Consistent styling, validation, error states
- **Selects**: Searchable where appropriate
- **Date Pickers**: Consistent date input
- **File Uploads**: Drag-drop with preview

#### 7.2 Feedback System
- **Toast System**: Already good, refine positioning/animation
- **Modals**: Consistent sizing, focus trapping, ESC handling
- **Confirmations**: Clear action/consequence description
- **Loading States**: Skeletons for content, spinners for actions

#### 7.3 Empty & Error States
- **Empty States**: Illustration + clear message + action
- **Error States**: Non-technical messages, retry actions
- **Loading Skeletons**: Content-shaped placeholders

### Phase 8: Performance & Polish (Week 4-5)
**Goal**: Fast, smooth, responsive experience

#### 8.1 Performance Optimization
- **Code Splitting**: Dynamic imports for heavy components (Graph, Charts)
- **Memoization**: `React.memo`, `useMemo`, `useCallback` where beneficial
- **Virtualization**: Large tables (react-window or similar)
- **Image Optimization**: Next.js Image for any images
- **Bundle Analysis**: Regular bundle size monitoring

#### 8.2 Responsiveness Testing
- **Breakpoints**: 320px, 640px, 768px, 1024px, 1280px, 1536px
- **Touch Targets**: Minimum 44x44px
- **Text Scaling**: Respects system font size
- **Orientation**: Portrait/landscape on mobile

#### 8.3 Accessibility Audit
- **Colour Contrast**: WCAG AA minimum
- **Focus Management**: Visible focus rings, logical tab order
- **Screen Readers**: ARIA labels, live regions
- **Keyboard Navigation**: Full keyboard operability

---

## Design System Deliverables

### 1. Design Token File (`design-tokens.ts`)
```typescript
// Single source of truth for all design decisions
export const tokens = {
  colors: { ... },      // Semantic colour aliases
  spacing: { ... },     // 4px base unit system
  typography: { ... },  // Complete type scale
  shadows: { ... },     // Layered shadow system
  radii: { ... },       // Border radius scale
  transitions: { ... }, // Standardized transitions
  breakpoints: { ... }, // Responsive breakpoints
  zIndex: { ... },      // Layering system
}
```

### 2. Component Library (`/components/ui/`)
```
components/ui/
├── Button.tsx          # Primary, secondary, ghost, danger, icon
├── Input.tsx           # Text, number, email, password
├── Select.tsx          # Single, multi, searchable
├── Textarea.tsx        # Auto-resize, character count
├── Checkbox.tsx        # Single, indeterminate
├── RadioGroup.tsx      # Radio buttons
├── Switch.tsx          # Toggle switch
├── Label.tsx           # Consistent label styling
├── Card.tsx            # Card, CardHeader, CardContent, CardFooter
├── Badge.tsx           # Status, count, category
├── Avatar.tsx          # Initials, image, fallback
├── Tooltip.tsx         # Hover, focus, delay
├── Dropdown.tsx        # Menu, combobox, select
├── Tabs.tsx            # Horizontal, vertical
├── Accordion.tsx       # Collapsible sections
├── Modal.tsx           # Dialog, alert, confirm
├── Toast.tsx           # Success, error, warning, info
├── Alert.tsx           # Inline, dismissible
├── Progress.tsx        # Linear, circular, indeterminate
├── Skeleton.tsx        # Content, card, table, chart
├── EmptyState.tsx      # Illustration, message, action
├── Pagination.tsx      # Page, cursor, infinite
├── Table.tsx           # Sortable, filterable, virtualized
├── DataGrid.tsx        # Advanced grid features
├── ChartContainer.tsx  # Responsive chart wrapper
├── StatusIndicator.tsx # Dot, pulse, badge
├── StatusBadge.tsx     # Status with tooltip
├── Avatar.tsx          # User, entity, fallback
├── Breadcrumb.tsx      # Navigation trail
├── Pagination.tsx      # Page numbers, cursor
├── SearchInput.tsx     # With clear, suggestions
├── FileUpload.tsx      # Drag-drop, preview, progress
├── DatePicker.tsx      # Single, range, presets
└── ColorPicker.tsx     # Swatches, input, copy
```

### 3. Page Templates (`/templates/`)
```
templates/
├── dashboard-page.tsx      # Header + stats + content sections
├── table-page.tsx          # Header + filters + table + pagination
├── detail-page.tsx         # Header + status + grid + actions
├── form-page.tsx           # Header + form sections + actions
├── list-page.tsx           # Header + filters + list + pagination
├── detail-page.tsx         # Header + status + sections + actions
├── settings-page.tsx       # Sidebar nav + form sections
└── auth-page.tsx           # Centered card, branded
```

---

## Implementation Roadmap

### Sprint 1 (Week 1): Design System + Core Layout
- [ ] Design tokens file
- [ ] Enhanced globals.css with design tokens
- [ ] Core UI components (Button, Input, Select, Card, Badge, Modal, Toast, Tooltip)
- [ ] Layout components (PageHeader, PageContainer, Section, Card)
- [ ] Navigation (AppNav, Breadcrumbs, PageHeader)
- [ ] Updated `layout.tsx` and `globals.css`
- [ ] Updated `DashboardClient` with new components

### Sprint 2 (Week 2): Dashboard + Graph
- [ ] Redesigned Dashboard page with new components
- [ ] Enhanced BenchmarkGraph with better tooltips, labels, controls
- [ ] Improved cluster/folio rendering
- [ ] Better tooltips and cluster labels
- [ ] Responsive graph controls

### Sprint 3 (Week 3): Tables + Business Review
- [ ] Redesigned FolioTable with new Table component
- [ ] Redesigned FolioDetailDialog
- [ ] BusinessReview page with new components
- [ ] BusinessReviewTable redesign
- [ ] DataQualityReview, BusinessConcentration, ReviewStatusPanel

### Sprint 4 (Week 4): Admin Screens + Forms + States
- [ ] UploadPanel, PreviewPanel redesign
- [ ] Admin screens (BenchmarkClient, BenchmarkGraphClient)
- [ ] Form components (Input, Select, Textarea, FileUpload, DatePicker)
- [ ] Loading skeletons, empty states, error states
- [ ] Loading skeletons for tables, charts, cards

### Sprint 5 (Week 5): Polish + Performance + Testing
- [ ] Performance optimization (memoization, virtualization)
- [ ] Responsive testing (320px - 1920px)
- [ ] Accessibility audit (contrast, focus, keyboard, ARIA)
- [ ] Build verification
- [ ] Lint + typecheck
- [ ] Backend test suite (509 tests)

---

## Dependencies to Add (Minimal)

| Package | Purpose | Justification |
|---------|---------|---------------|
| `@radix-ui/react-dialog` | Accessible modal primitives | Accessible modals |
| `@radix-ui/react-dropdown-menu` | Dropdown menus | Accessible dropdowns |
| `@radix-ui/react-tooltip` | Tooltips | Accessible tooltips |
| `@radix-ui/react-dropdown-menu` | Dropdown menus | Accessible dropdowns |
| `@radix-ui/react-select` | Select component | Accessible select |
| `@radix-ui/react-tabs` | Tabs | Accessible tabs |
| `@radix-ui/react-accordion` | Accordion | Accessible accordion |
| `@radix-ui/react-dropdown-menu` | Dropdown menus | Accessible dropdowns |
| `react-virtualized` or `@tanstack/react-virtual` | Table virtualization | Large table performance |
| `recharts` or `visx` | Charting (if needed) | Better charts than custom SVG |
| `clsx` or `tailwind-merge` | Class merging | Utility for conditional classes |

**Note**: Keep dependencies minimal. Prefer Radix UI primitives over heavy component libraries.

---

## Performance Targets

| Metric | Target |
|--------|--------|
| Initial Load (LCP) | < 2.5s |
| Interaction (FID) | < 100ms |
| Visual Stability (CLS) | < 0.1 |
| Time to Interactive | < 3.5s |
| Bundle Size (JS) | < 200KB gzipped |
| Table Render (1000 rows) | < 100ms |
| Graph Render (500 nodes) | < 500ms |

---

## Accessibility Checklist

- [ ] WCAG AA contrast ratios (4.5:1 normal, 3:1 large)
- [ ] Focus visible on all interactive elements
- [ ] Keyboard navigation for all interactive elements
- [ ] ARIA labels on all icon-only buttons
- [ ] Live regions for dynamic content (toasts, loading)
- [ ] Focus trapping in modals
- [ ] Skip to main content link
- [ ] Heading hierarchy (h1 → h2 → h3)
- [ ] Colour not sole indicator (icons + text)
- [ ] Reduced motion support

---

## Testing Strategy

### Unit Tests
- Component rendering with various props
- Utility functions (formatters, validators)
- Hook logic (custom hooks)

### Integration Tests
- Page rendering with mocked API
- Form submission flows
- Navigation flows

### E2E Tests (Playwright)
- Dashboard load → upload → preview → confirm
- Graph interactions (pan, zoom, select, tooltip)
- Table sorting, filtering, pagination
- Form validation and submission
- Responsive breakpoints

### Visual Regression (Chromatic/Percy)
- Component library stories
- Page snapshots at key breakpoints
- Theme variations (if light mode added)

---

## Build & Quality Gates

```json
// package.json scripts
{
  "dev": "next dev",
  "build": "next build",
  "start": "next start",
  "lint": "next lint",
  "typecheck": "tsc --noEmit",
  "test": "node --test tests/**/*.test.ts",
  "test:watch": "node --test --watch tests/**/*.test.ts",
  "test:coverage": "node --test --experimental-test-coverage tests/**/*.test.ts",
  "typecheck": "tsc --noEmit",
  "format": "prettier --write .",
  "check:format": "prettier --check ."
}
```

### CI Pipeline
```yaml
# .github/workflows/ci.yml
jobs:
  lint:
    runs: npm run lint
  typecheck:
    runs: npm run typecheck
  test:
    runs: npm run test
  build:
    runs: npm run build
    needs: [lint, typecheck, test]
```

---

## Rollout Plan

### Week 1: Design System + Layout
- Design tokens, core components, layout
- Update Dashboard page
- Verify build + tests

### Week 2: Dashboard + Graph
- Redesigned Dashboard page
- Enhanced BenchmarkGraph
- Verify build + tests

### Week 3: Tables + Business Review
- FolioTable, FolioDetailDialog
- BusinessReviewClient, BusinessReviewTable
- DataQualityReview, BusinessConcentration

### Week 4: Admin + Forms + States
- UploadPanel, PreviewPanel, Admin screens
- Form components, loading states, empty/error states
- Performance optimization

### Week 5: Polish + Testing
- Responsive testing
- Accessibility audit
- Performance profiling
- Visual regression
- Full test suite (509 tests)

---

## Risk Mitigation

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Breaking API integration | Low | High | Keep API layer unchanged, only UI changes |
| Breaking existing tests | Medium | Medium | Run tests after each sprint |
| Performance regression | Medium | High | Profile after each sprint |
| Design inconsistency | Medium | Medium | Design tokens + component library |
| Accessibility gaps | Low | High | Audit each sprint |
| Build breakage | Low | High | CI pipeline with quality gates |

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Visual polish | Mentor-ready appearance |
| Lighthouse Performance | > 90 |
| Lighthouse Accessibility | 100 |
| Lighthouse Best Practices | 100 |
| Lighthouse SEO | 100 |
| Bundle size | < 200KB gzipped |
| All 509 tests pass | ✅ |
| Zero console errors | ✅ |
| Zero console warnings | ✅ |

---

## Approval Gates

| Gate | Criteria | Decision Maker |
|------|----------|----------------|
| Design System Complete | Tokens + 10 core components + Storybook | Lead |
| Sprint 1 Review | Layout + Dashboard + Graph | Lead |
| Sprint 2 Review | Tables + Business Review | Lead |
| Sprint 3 Review | Admin + Forms + States | Lead |
| Sprint 4 Review | Performance + Accessibility | Lead |
| Final Approval | All criteria met + 509 tests pass | Lead |

---

## Files to Create/Modify

### New Files
```
apps/web/src/design-tokens.ts           # Design tokens
apps/web/src/components/ui/             # 25+ new UI components
apps/web/src/templates/                 # Page templates
apps/web/src/components/ui/index.ts     # Barrel exports
apps/web/src/lib/design-system.ts       # Design system utilities
apps/web/src/hooks/                     # Custom hooks
```

### Files to Modify
```
apps/web/tailwind.config.ts          # Extended design tokens
apps/web/src/app/globals.css         # Enhanced base styles
apps/web/src/app/layout.tsx          # Updated layout
apps/web/src/app/page.tsx            # Updated Dashboard
apps/web/src/app/graph/page.tsx      # Updated Graph page
apps/web/src/app/benchmarks/page.tsx # Updated Benchmarks
apps/web/src/app/business-review/page.tsx # Updated Business Review
apps/web/src/components/DashboardClient.tsx
apps/web/src/components/BenchmarkGraph.tsx
apps/web/src/components/FolioTable.tsx
apps/web/src/components/FolioDetailDialog.tsx
apps/web/src/components/BusinessReviewClient.tsx
apps/web/src/components/BusinessReviewTable.tsx
apps/web/src/components/UploadPanel.tsx
apps/web/src/components/PreviewPanel.tsx
apps/web/src/components/AppNav.tsx
apps/web/src/components/Badge.tsx
apps/web/src/components/Toast.tsx
apps/web/src/components/Toast.tsx
apps/web/src/app/globals.css
apps/web/tailwind.config.ts
apps/web/package.json                # New dependencies
```

---

## Validation Checklist

### Pre-Launch Verification
- [ ] `npm run build` succeeds
- [ ] `npm run lint` passes
- [ ] `npm run typecheck` passes
- [ ] `npm run test` passes (509 tests)
- [ ] `npm run build` succeeds
- [ ] Lighthouse scores > 90
- [ ] Manual testing on 320px, 768px, 1024px, 1440px, 1920px
- [ ] Keyboard navigation works everywhere
- [ ] Screen reader testing (NVDA/VoiceOver)
- [ ] Colour contrast audit
- [ ] No console errors/warnings
- [ ] All 509 backend tests still pass

---

## Sign-Off

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Frontend Lead | | | |
| Backend Lead | | | |
| Product Owner | | | |
| Design Review | | | |

---

*This plan is a living document. Update as implementation progresses.*