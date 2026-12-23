---
name: "FreshLedger — Agentic Grocery Assistant"
description: "Clean, airy minimalist SaaS design system with subtle organic warmth for AI-powered grocery shopping and order management."
---

## Overview

FreshLedger is the design system for Agentic Grocery Assistant, an AI-powered grocery shopping and order management platform. The interface pairs a clean, airy minimalist SaaS structure with subtle organic warmth suited for fresh groceries. Crisp white elevated cards sit over a soft off-white canvas, anchored by deep slate-charcoal typography, fresh emerald green for primary actions and active states, and warm amber for ratings and low-stock alerts.

## Colors

The palette centers on fresh emerald green (`#10B981` for brand accents and `#006C49` for high-contrast primary interactive fills) paired with warm amber (`#F59E0B`) for star ratings and low-stock warnings. Light mode is the primary experience, using `#F8FAFC` as the canvas, `#FFFFFF` for elevated cards, `#E2E8F0` for hairline borders, and `#0F172A` for primary text.

- **Primary & Emerald Brand:** `#006C49` provides WCAG AA contrast for white button text, while `#10B981` serves as the signature emerald accent for active states, live status indicators, and icon highlights.
- **Warm Amber:** `#F59E0B` is reserved strictly for star ratings, low-stock badges, and pending states.
- **Slate Neutrals:** `#0F172A` anchors headlines and tabular figures, `#475569` supports secondary metadata, and `#E2E8F0` defines hairline card and table boundaries.

```yaml
colors:
  emerald-brand: "#10B981"
  amber-accent: "#F59E0B"
  amber-container: "#FEF3C7"
  on-amber-container: "#78350F"
  success: "#047857"
  on-success: "#FFFFFF"
  success-container: "#D1FAE5"
  on-success-container: "#064E3B"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  light:
    primary: "#006C49"
    on-primary: "#FFFFFF"
    primary-container: "#10B981"
    on-primary-container: "#003824"
    secondary: "#376850"
    on-secondary: "#FFFFFF"
    secondary-container: "#D1FAE5"
    on-secondary-container: "#064E3B"
    tertiary: "#B45309"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FEF3C7"
    on-tertiary-container: "#78350F"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FEE2E2"
    on-error-container: "#7F1D1D"
    background: "#F8FAFC"
    on-background: "#0F172A"
    surface: "#F8FAFC"
    surface-dim: "#E2E8F0"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F1F5F9"
    surface-container: "#E2E8F0"
    surface-container-high: "#CBD5E1"
    surface-container-highest: "#94A3B8"
    on-surface: "#0F172A"
    surface-variant: "#E2E8F0"
    on-surface-variant: "#475569"
    outline: "#64748B"
    outline-variant: "#E2E8F0"
    inverse-surface: "#0F172A"
    inverse-on-surface: "#F8FAFC"
    inverse-primary: "#4EDEA3"
  dark:
    primary: "#4EDEA3"
    on-primary: "#003824"
    primary-container: "#10B981"
    on-primary-container: "#003824"
    secondary: "#9ED2B5"
    on-secondary: "#013824"
    secondary-container: "#21523C"
    on-secondary-container: "#D1FAE5"
    tertiary: "#FBBF24"
    on-tertiary: "#451A03"
    tertiary-container: "#78350F"
    on-tertiary-container: "#FEF3C7"
    error: "#FCA5A5"
    on-error: "#7F1D1D"
    error-container: "#991B1B"
    on-error-container: "#FEE2E2"
    background: "#0F172A"
    on-background: "#F8FAFC"
    surface: "#0F172A"
    surface-dim: "#020617"
    surface-bright: "#1E293B"
    surface-container-lowest: "#020617"
    surface-container-low: "#1E293B"
    surface-container: "#334155"
    surface-container-high: "#475569"
    surface-container-highest: "#64748B"
    on-surface: "#F8FAFC"
    surface-variant: "#334155"
    on-surface-variant: "#CBD5E1"
    outline: "#94A3B8"
    outline-variant: "#334155"
    inverse-surface: "#F8FAFC"
    inverse-on-surface: "#0F172A"
    inverse-primary: "#006C49"
```

## Typography

**Plus Jakarta Sans** drives page titles, KPI figures, and section headings with geometric clarity, while **Inter** handles body copy, conversational messages, table cells, and form controls. **Spline Sans Mono** is used for order IDs, database status pills, and technical identifiers. All prices, stock counts, timestamps, and KPI metrics use `tabular-nums`.

```yaml
typography:
  display-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.75px
  display-md-mobile:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.4px
  headline-md:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.25px
  title-lg:
    fontFamily: "Plus Jakarta Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.1px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.3px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

The application uses a persistent `240px` left sidebar on desktop (`lg:` and above, collapsing to a drawer toggle on smaller viewports), a `64px` top utility bar with global search, quick filter pills, and user avatar, and a fluid main content area on a 4px/8px spacing rhythm. Split-pane views (AI Assistant) divide 60% for the primary conversational thread and 40% for the live order tracker.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy is established primarily through tonal contrast between the `#F8FAFC` canvas and `#FFFFFF` elevated cards, reinforced by `1px` hairline borders (`#E2E8F0`) and subtle diffused shadows (`0 1px 2px rgba(15, 23, 42, 0.04)`). Avoid heavy drop shadows or glassmorphic blurs.

## Shapes

Cards and split-pane containers use `12px` (`md`) or `16px` (`lg`) corners. Inputs, buttons, and table action controls use `8px` (`DEFAULT`), while status badges, quick-prompt chips, and the composer bar use `9999px` (`full`) pill geometry.

```yaml
rounded:
  sm: 4px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Transitions are crisp and purposeful: hover and focus states settle within `150ms`, while panel or drawer transitions decelerate smoothly over `220ms`. Animate only `transform`, `opacity`, and color properties.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Helpful, concise, and grounded in real grocery inventory and order data. Avoid buzzwords or promotional fluff.
- **Capitalisation:** Sentence case for conversational prompts, status chips, and helper text; Title Case for navigation items, KPI titles, and table headers.
- **Numbers & Currency:** Use Indian Rupee (`₹`) with `tabular-nums` for prices and order totals (e.g., `₹285`), exact unit counts for stock (`14 units left`), and concise timestamps (`Today, 11:42 AM`).
- **Action Labels:** Specific verb-noun phrases (`Place Order`, `Ask AI to Order`, `Add to Order`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
