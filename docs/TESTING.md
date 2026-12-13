# Validation report

## Executed in the generation environment

- `python -m unittest discover -s tests -v`: 4 tests passed. Includes expiration boundaries, partial/missing media, timezone validation, and a real local HTTP demo workflow (login, role authorization, origin protection, catalog read, duplicate rejection, approval, expiry clearing, logout).
- `node --check web/app.js`: passed JavaScript syntax validation.
- Browser automation attempted, but Chromium refused local navigation with `ERR_BLOCKED_BY_ADMINISTRATOR`; rendered layout and browser interaction were not verified. Use the manual checks below.
- Docker executable not available in the generation environment; image build and compose startup not executed.
- No connection to Meho, no real Jellyfin credentials, and no Sportarr API key; live integrations not tested.

## Manual UI acceptance

1. Run local demo; open http://localhost:8788. Sign in as `demo / demo`.
2. Confirm eight event cards, search UFC 309, request it, view Requests. Duplicate request should be disabled.
3. Sign out, sign in as `admin / demo`, open Manage, approve request. Confirm status submitted, not available.
4. Return to Discover, open UFC 300 Details, set removal date five days ahead. Confirm amber pill, exact date in Details and Leaving soon filter. Change to six hours ahead, then clear it.
5. Test narrow mobile viewport and desktop, keyboard navigation and dialogs; confirm no layout overflow.
6. Restart server; verify request and date persisted. Sign-in required again.

Live checks are in CHECKLIST.md and DEPLOYMENT.md. No real media mutations were executed.
