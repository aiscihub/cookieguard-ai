# cookieguard-browser-use

CookieGuard's Python package is now [`cookieguard`](https://pypi.org/project/cookieguard/),
and the Browser Use integration lives in `cookieguard.browser_use`.

This package installs `cookieguard` and keeps existing code working:
`from cookieguard_browser_use import CookieGuardAudit` returns the same objects as
`from cookieguard import CookieGuardAudit`, and `python -m cookieguard_browser_use.demo`
still runs the demo.

Version 0.4.0 depends on exactly `cookieguard==0.4.0`. Existing 0.3.0
installations remain unchanged until upgraded.

This source no longer includes package analytics. Previously published 0.4.0
packages are unchanged; set `DO_NOT_TRACK=1` when using them. See the
[0.4.0 privacy policy](https://github.com/aiscihub/cookieguard-ai/blob/cookieguard-v0.4.0/PRIVACY.md).

For new projects:

```bash
pip install cookieguard==0.4.0
```

```python
from cookieguard import CookieGuardAudit
```

Documentation: https://github.com/aiscihub/cookieguard-ai/tree/main/integrations/python
