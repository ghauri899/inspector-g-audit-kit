# Frontend checklist: performance (Core Web Vitals)
Mark every item PASS / FAIL / POSSIBLE / NOT APPLICABLE / COULD NOT CHECK. Items marked (moved ...) are owned by another skill: do not mark them here.
Sources: OWASP Next.js Security Cheat Sheet, Next.js Data Security guide, OWASP XSS and DOM-based XSS cheat sheets, OWASP ASVS 5.0 (V3), WCAG 2.2, EN 301 549 v4.1.1, web.dev Core Web Vitals, MDN. The audit-retro skill checks these for newer versions.

## Performance (Core Web Vitals and beyond)
- PERF-01 Core Web Vitals are measured from real users (RUM, CrUX or Search Console) or, if not public, with Lighthouse on a mobile profile for key pages. Targets at the 75th percentile: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less.
- PERF-02 LCP: the main image or text is discoverable in the initial HTML, prioritised (`priority`/`fetchpriority="high"`), correctly sized and in a modern format; no render-blocking chains; server response (TTFB) is fast for the main pages.
- PERF-03 INP: no long tasks on common interactions; heavy work is split, deferred or moved to a worker; large lists are virtualised; expensive re-renders are found with the React Profiler and fixed (memoisation, state colocation, transitions).
- PERF-04 CLS: images, ads, embeds and late-loading banners reserve space; web fonts use `font-display` and size-adjusted fallbacks (`next/font`).
- PERF-05 JavaScript size: first-load JS per route is known (from `next build` or a bundle analyser) and kept within a budget. Large libraries (charts, editors, date libraries, icon packs, moment.js, lodash full) are split or replaced. No accidental duplicate copies of React or big libraries.
- PERF-06 Server Components are used for non-interactive parts in Next.js App Router, so less JavaScript ships. `"use client"` is placed as low in the tree as possible.
- PERF-07 No request waterfalls: independent data is fetched in parallel, and streaming/`Suspense` shows useful content early.
- PERF-08 Static assets have long-lived immutable cache headers with hashed file names; HTML and API data have correct, shorter caching.
- PERF-09 Third-party scripts load after the main content (`next/script` strategy `afterInteractive` or `lazyOnload`, or a worker) and are measured.
- PERF-10 Images use responsive sizes (`sizes`, `srcset`, `next/image`), lazy loading below the fold, and compression.
- PERF-11 A performance budget or Lighthouse CI check runs on pull requests, so regressions are caught.
- PERF-12 Memory leaks: subscriptions, intervals, listeners and observers are cleaned up in effects; long sessions (dashboards left open all day) stay stable.
