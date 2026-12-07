# cookieguard-browser-use

CookieGuard's Python package is now [`cookieguard`](https://pypi.org/project/cookieguard/),
and the Browser Use integration lives in `cookieguard.browser_use`.

This package installs `cookieguard` and keeps existing code working:
`from cookieguard_browser_use import CookieGuardAudit` returns the same objects as
`from cookieguard import CookieGuardAudit`, and `python -m cookieguard_browser_use.demo`
still runs the demo.

Version 0.5.0 depends on exactly `cookieguard==0.5.0`. Existing
installations remain unchanged until upgraded.

Version 0.5.0 contains no package analytics. See the
[privacy policy](https://github.com/aiscihub/cookieguard-ai/blob/cookieguard-v0.5.0/PRIVACY.md)
for historical releases and third-party telemetry settings.

For new projects:

```bash
pip install cookieguard==0.5.0
```

```python
from cookieguard import CookieGuardAudit
```

Documentation: https://github.com/aiscihub/cookieguard-ai/tree/main/integrations/python
