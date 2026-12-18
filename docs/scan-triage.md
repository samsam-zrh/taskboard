# Scan triage

## Bandit (SAST)

First scan with `bandit -r app tests`: 5 findings in `app/routers/debug.py` and 20 B101 in `tests/`.

B101 (assert): in the app code, asserts are removed when Python runs with `-O`, so a check written with assert can disappear in prod. In pytest, assert is just how a test checks a result, and tests never run with `-O`.

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|----|------|------|----------|-----------------------|----------|--------|----------|
| F1 | Bandit | B602 | app/routers/debug.py:21 | High / High | Fix (removed) | `host` goes straight into a shell, so `host=example.com;cat /etc/passwd` also runs the second command on the server. We could pass a list of arguments without shell, but a public API has no reason to run commands on its server, so we removed /debug/ping (eliminate). | PR #10 |
| F2 | Bandit | B307 | app/routers/debug.py:28 | Medium / High | Fix (removed) | `eval` runs any Python code sent in `expression`, for example `__import__('os').system('id')`. A calculator is not a TaskBoard feature, so we removed /debug/calc. | PR #10 |
| F3 | Bandit | B324 | app/routers/debug.py:34 | High / High | False positive | md5 is only used as a cache key (etag), not for a password or a signature. We said it in the code with `usedforsecurity=False` instead of a `# nosec`. | PR #10 |
| F4 | Bandit | B105 | app/routers/debug.py:15 | Low / Medium | Fix (removed) | The token should come from the environment like `TASKBOARD_API_KEY`, not from the code. Also a public endpoint that tells if a token is the admin one helps to guess it, so we removed /debug/admin and the token. It is still in the Git history (see step 4). | PR #10 |
| F5 | Bandit | B404 | app/routers/debug.py:7 | Low / High | Fix (removed) | Only a warning about importing subprocess. It goes away with F1 since we don't use subprocess anymore. | PR #10 |

B105 and the `-ll` gate: no, B105 is Low so `bandit -r app -ll -ii` would have let the hardcoded token pass. gitleaks (step 4) is better placed for that, and it also looks at the Git history.

## pip-audit (SCA)

| ID | Tool | Package | Findings | Decision | Reason | Fixed in |
|----|------|---------|----------|----------|--------|----------|
| F6 | pip-audit | Jinja2 3.1.2 | PYSEC-2026-1471, PYSEC-2026-1472, PYSEC-2026-1473, PYSEC-2026-1474, PYSEC-2026-1475 | Removed | We checked app/ and found no use of Jinja2. | PR #10 |

[PYSEC-2026-1473](https://osv.dev/vulnerability/PYSEC-2026-1473) lets a user inject HTML attributes and run JavaScript if they control the keys passed to the xmlattr filter. TaskBoard doesn't render HTML with Jinja2, so this doesn't affect our current routes.

After removing Jinja2, pip-audit found no known vulnerabilities and all 30 tests passed.
