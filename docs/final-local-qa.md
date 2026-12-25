# Final local acceptance - 2026-12-25

Issue #22: final no-deployment acceptance and responsive design. The application uses four synthetic records. No production environment was touched.

## Verified

| Check | Result |
| --- | --- |
| Python unit/integration tests | 22/22 |
| Node safe formatting assertions | 4/4 |
| Original offline evaluation | 30/30 |
| Demo chat evaluation | 5/5 |
| User-run live Claude Haiku 5.5 evaluation on unchanged agent code | 5/5; see `evals/live-2026-12-25.json` |
| Chromium desktop (1440x900), mobile (390x844), narrow mobile (320x720) | All passed |
| Local Git history check for likely Anthropic key patterns | No matching paths; not a comprehensive security audit |

Browser acceptance: the three proposed questions used actual demo endpoints; response contents matched expected facts. Reload restored the conversation. New chat reset the visible history. A mocked response confirmed paired bold and literal HTML text without executing markup. No horizontal overflow or JS page errors were detected at the tested sizes. Desktop and mobile screenshots were visually inspected, and a mobile metric icon was hidden to remove crowding. The final automated browser checks passed after that adjustment.

## Reproduce

From the project root, with Playwright and Chromium already available:

```powershell
python -m tests.browser_check
```

If the installed Chromium is in a custom location, set `BROWSER_EXECUTABLE` to its executable path. The test uses an isolated temporary SQLite database, binds only to loopback and never invokes the live API. The standard Python/Node CI remains independent of browser dependencies. A restrictive content security policy remains intact; browser checks use locator assertions rather than eval-based polling.

## Design and limits

- Navy and teal workspace, responsive RTL layout, clearly labeled source data and demo/live mode, functional question cards, readable chat and mobile composer.
- Only user interface and documentation changed after the successful live evaluation; no changes to the Claude adapter, prompt, database or tool logic.
- Live evaluation is a limited synthetic sample, not a production readiness guarantee. No deployment, no public endpoint, no real CRM writes, no additional paid calls for this final acceptance.
- Project board exists; individual GitHub issues and PR state can be verified through the repository. Board-specific columns require separate UI verification.
