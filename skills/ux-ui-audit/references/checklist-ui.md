# UI (visual design) checklist
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK.
Check at 375 px, 768 px and 1440 px widths, in light and dark schemes, ideally from screenshots (`scripts/ui_capture.mjs`). Contrast, focus visibility, target size and reflow are accessibility items in frontend-audit (A11Y-02, A11Y-09, A11Y-10, A11Y-11); reference them, do not repeat them.

## Design system and consistency
- UI-SYS-01 A design system or component library is used for buttons, inputs, selects, modals, tables, toasts and badges; one-off look-alike components are listed.
- UI-SYS-02 Colours, spacing, font sizes, radii and shadows come from tokens or a theme, not hard-coded values scattered in components (count hard-coded colours as a lead).
- UI-SYS-03 Each component has consistent states: default, hover, focus, active, disabled, loading, error.
- UI-SYS-04 Icons come from one family, have consistent size and stroke, and icon-only buttons have tooltips.

## Layout and hierarchy
- UI-LAY-01 Visual hierarchy matches importance: one primary button per view, headings sized by level, key numbers prominent.
- UI-LAY-02 Spacing follows a consistent scale; alignment is consistent across a page (no near-miss alignments).
- UI-LAY-03 Content width is readable (long text lines are limited); dense data views use space well on large screens.
- UI-LAY-04 Long pages and forms are grouped into sections with clear headings.

## Typography
- UI-TYP-01 A small, consistent set of type sizes and weights; body text is comfortable to read (about 14 to 16 px for app UI).
- UI-TYP-02 Numbers in tables use tabular figures and are right-aligned; long text truncates with a tooltip or wraps cleanly, never overlaps.
- UI-TYP-03 Text does not break layouts with long words, long names, long emails or translated strings (test with long sample data).

## Colour and status
- UI-COL-01 Colour has consistent meaning (red = danger or error, green = success, amber = warning) across the app, emails and charts.
- UI-COL-02 Status badges and chart series are distinguishable without colour alone (also A11Y-09).
- UI-COL-03 Dark mode, if offered, has no unreadable text, invisible borders, white flashes, or images and logos that disappear.

## Responsive and cross-browser
- UI-RSP-01 Key screens work on phone width: no horizontal page scroll, navigation reachable, tables adapt (scroll inside the table, card view, or column priority), modals fit the screen.
- UI-RSP-02 Tablet and large desktop layouts use space sensibly (no stretched single column, no tiny centred box).
- UI-RSP-03 The app was checked in Chrome, Safari and Firefox (and Edge if customers use it), including Safari on iPhone; date pickers, file inputs and sticky elements behave.
- UI-RSP-04 Touch use works: no hover-only actions or menus, swipe gestures have button alternatives.

## Feedback and states (visual)
- UI-STA-01 Loading uses skeletons or spinners in the right place without layout jumps; very fast loads do not flash spinners.
- UI-STA-02 Empty states have an illustration or icon, a helpful sentence and the next action; zero-result searches suggest what to try.
- UI-STA-03 Toasts, banners and inline messages are used consistently (inline for field errors, banner for page-level issues, toast for short confirmations).
- UI-STA-04 Disabled controls explain why they are disabled (tooltip or helper text).

## Media and brand
- UI-MED-01 Images and avatars have fixed aspect ratios and fallbacks (initials avatar, placeholder) and are sharp on high-density screens.
- UI-MED-02 Favicon, app title, social preview images and email templates match the product's brand; emails render in common email clients and dark mode.
- UI-MED-03 Print or PDF output (invoices, reports) is readable and complete.
