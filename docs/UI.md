# UI design and verification

## Shared design system
- CSS custom properties for surfaces, text, borders, accent and semantic colors.
- Day/night switch follows system preference on first use and stores manual selection in localStorage.
- Poster artwork retains a dark backdrop in both themes; expiration pills have independent colors.
- Shared controls, 44px minimum control height, visible focus, reduced motion support.
- Responsive grids, wrapping navigation, stacked mobile card actions, single column below 350px.

## Loading and feedback
- Startup spinner, initial catalog skeleton cards, remote artwork placeholders and fallback graphics.
- Async action buttons disable during work, show spinner and waiting text, restore on completion or failure.
- Related mutation buttons are temporarily disabled; periodic refresh skips busy controls.
- Refresh calls share one in-flight promise; existing cards remain visible during subsequent refreshes.
- Errors use the existing live status region. No backend changes to authorization or retention.

## QA checklist
- [x] Python unit and API smoke tests
- [x] JavaScript syntax validation
- [ ] Browser visual and interaction tests at 320, 390, 768, 1024 and 1440px
- [ ] Test slow network, failed artwork, failed request, login and refresh
- [ ] Check theme persistence, contrast, keyboard focus and screen reader announcements
- [ ] Verify both NFL navigation paths and UFC poster layouts on iOS Safari
- [ ] Verify live Sportarr and Jellyfin on Meho

Chromium launched but navigation to the local demo was blocked by environment policy (ERR_BLOCKED_BY_ADMINISTRATOR). Browser rendering and timing are not verified. External artwork is not bundled.
