# Legacy extension regression fixtures

These synthetic snapshots are still used by
[`tests/extension.test.js`](../tests/extension.test.js) to verify that the
standalone browser engine and Node package produce matching features and
classification results:

- `sample-before-login.json` and `sample-after-login.json`
- `sample-insecure.json` and `sample-secure.json`

Keep these fixtures when cleaning up the legacy project. Current automated tests
live in [`tests/`](../tests), and development instructions are in
[CONTRIBUTING.md](../CONTRIBUTING.md).

The optional `cookie-tester.html` and `backend_tester.py` are original manual
test tools, not part of current CI. Their historical documentation is preserved
in the [original guide](https://github.com/aiscihub/cookieguard-ai/blob/989c3c33f97f9fe731672a34fae75002b11979b1/test/README.md).
