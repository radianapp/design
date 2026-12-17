---
name: Radian Design Studio
version: '1.0'
colors:
  light:
    primary: '#086AD8'
    on_primary: '#FFFFFF'
    secondary: '#4E5969'
    on_secondary: '#FFFFFF'
    surface: '#FAFCFF'
    on_surface: '#0C121A'
    surface_variant: '#E8EFF9'
    on_surface_variant: '#333E4D'
    background: '#F3F7FE'
    on_background: '#0C121A'
    border: '#C3CBD8'
    error: '#DC2626'
    on_error: '#FFFFFF'
    success: '#15803D'
    warning: '#B45309'
    info: '#0369A1'
  dark:
    primary: '#71ACFF'
    on_primary: '#0F172A'
    secondary: '#939FB1'
    on_secondary: '#0F172A'
    surface: '#0C121A'
    on_surface: '#EEF2F9'
    surface_variant: '#192029'
    on_surface_variant: '#BEC5CE'
    background: '#050911'
    on_background: '#EEF2F9'
    border: '#313842'
    error: '#F87171'
    on_error: '#0F172A'
    success: '#4ADE80'
    warning: '#FBBF24'
    info: '#38BDF8'
typography:
  font_sans: Inter, system-ui, sans-serif
  font_mono: JetBrains Mono, ui-monospace, monospace
  font_display: Plus Jakarta Sans, Inter, sans-serif
  base_size_px: 16
  scale_ratio: 1.25
  line_height_body: 1.5
  line_height_heading: 1.2
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
radius:
  sm: 4px
  md: 8px
  lg: 16px
  full: 9999px
elevation:
  sm: 0 1px 2px 0 rgb(15 23 42 / 0.06)
  md: 0 4px 12px -2px rgb(15 23 42 / 0.10)
  lg: 0 12px 24px -4px rgb(15 23 42 / 0.14)
---

# Radian Design Studio

## Atmosphere
High-craft, local-first developer studio with crisp light surfaces, OKLCH precision, and accessible WCAG AA+ contrast.

## Color Palette
| Role | Light | Dark |
| --- | --- | --- |
| `primary` | `#086AD8` | `#71ACFF` |
| `on_primary` | `#FFFFFF` | `#0F172A` |
| `secondary` | `#4E5969` | `#939FB1` |
| `on_secondary` | `#FFFFFF` | `#0F172A` |
| `surface` | `#FAFCFF` | `#0C121A` |
| `on_surface` | `#0C121A` | `#EEF2F9` |
| `surface_variant` | `#E8EFF9` | `#192029` |
| `on_surface_variant` | `#333E4D` | `#BEC5CE` |
| `background` | `#F3F7FE` | `#050911` |
| `on_background` | `#0C121A` | `#EEF2F9` |
| `border` | `#C3CBD8` | `#313842` |
| `error` | `#DC2626` | `#F87171` |
| `on_error` | `#FFFFFF` | `#0F172A` |
| `success` | `#15803D` | `#4ADE80` |
| `warning` | `#B45309` | `#FBBF24` |
| `info` | `#0369A1` | `#38BDF8` |

## Typography
- **Sans:** `Inter, system-ui, sans-serif`
- **Mono:** `JetBrains Mono, ui-monospace, monospace`
- **Base Size:** `16px` (ratio `1.25`)

## Components
- **Button** (primary, secondary, ghost): Primary CTA uses solid primary fill; secondary uses surface-variant.
- **Card** (default, elevated): Surface container with 1px border and md radius.

## Do's & Don'ts
### Do
- Maintain >= 4.5:1 contrast for body copy.

### Don't
- Avoid raw hex literals outside semantic tokens.
