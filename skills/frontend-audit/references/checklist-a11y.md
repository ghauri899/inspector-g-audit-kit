# Frontend checklist: accessibility (WCAG 2.2 AA)
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Items marked (moved ...) are owned by another skill: do not mark them here.
Sources: OWASP Next.js Security Cheat Sheet, Next.js Data Security guide, OWASP XSS and DOM-based XSS cheat sheets, OWASP ASVS 5.0 (V3), WCAG 2.2, EN 301 549 v4.1.1, web.dev Core Web Vitals, MDN. The audit-retro skill checks these for newer versions.

## Accessibility (WCAG 2.2 Level AA)
- A11Y-01 Pages have a `lang` attribute, unique and meaningful `<title>`, one main landmark, and a logical heading order.
- A11Y-02 Everything works by keyboard: no traps, visible focus everywhere (no `outline: none` without a replacement), logical tab order, a skip link on pages with repeated navigation.
- A11Y-03 Focus is not hidden behind sticky headers, cookie banners or chat widgets (2.4.11 Focus Not Obscured).
- A11Y-04 Single-page navigation moves focus to the new page's heading or main region and announces the change.
- A11Y-05 Modals, drawers, menus and popovers: focus moves in, is trapped while open, returns to the trigger on close, Escape closes them, background is inert.
- A11Y-06 Custom controls use native elements where possible (`button`, `a`, `select`, `input`). Clickable `div`s and `span`s are replaced or given role, name, keyboard handling and state.
- A11Y-07 Every form field has a visible label linked to it. Required fields and formats are stated up front. Errors are text, linked to the field and announced.
- A11Y-08 Images have meaningful `alt` text, decorative images have `alt=""`, icon-only buttons have an accessible name.
- A11Y-09 Text contrast is at least 4.5:1 (3:1 for large text), UI component and focus indicator contrast at least 3:1, and meaning is never shown by colour alone (status chips, chart series, validation).
- A11Y-10 Content works at 200% zoom and reflows at 320 CSS px wide without horizontal scrolling (except data tables and maps). Text spacing can be increased without breaking.
- A11Y-11 Target size of at least 24 by 24 CSS px for pointer targets, or enough spacing (2.5.8).
- A11Y-12 Any drag action (reorder, sliders, kanban, file drop) has a single-pointer or keyboard alternative (2.5.7 Dragging Movements).
- A11Y-13 Login and verification do not rely on a cognitive test (remembering, transcribing, puzzles). Paste and password managers work; there is an alternative to CAPTCHA (3.3.8 Accessible Authentication).
- A11Y-14 Information already entered in a process is not asked for again, or is pre-filled (3.3.7 Redundant Entry). Help links or contact options appear in the same place across pages (3.2.6 Consistent Help).
- A11Y-15 Status messages (saved, errors, search results counts, toasts) are announced with live regions without moving focus. Toasts stay long enough to read or can be paused.
- A11Y-16 ARIA is used correctly: valid roles, required properties, `aria-expanded`/`aria-selected` kept in sync, no `aria-hidden` on focusable elements.
- A11Y-17 Motion and animation respect `prefers-reduced-motion`. Nothing flashes more than 3 times per second. Auto-playing or moving content can be paused.
- A11Y-18 Time limits (session timeouts) warn the user and let them extend, without losing data.
- A11Y-19 Data tables use proper headers; charts have a text or table alternative.
- A11Y-20 Automated checks (axe, jsx-a11y lint) run in CI, AND a manual keyboard and screen-reader pass was done on key flows. Automated tools find only part of the problems.
- A11Y-21 Legal context recorded: if the product is sold to consumers in the EU, the European Accessibility Act applies (enforced since 28 June 2025, standard EN 301 549); US public-facing products face ADA claims; public-sector buyers ask for a VPAT/ACR. Note whether an accessibility statement exists.
