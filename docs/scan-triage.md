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

## gitleaks (secrets)

Our first scan with gitleaks 8.28 found nothing, in the files and in the history. But the token is still in the history (`git log -S` finds it in c84d83d). The default `generic-api-key` rule ignores values that contain some common words, and "admin" is one of them. We checked: the same token written `tb_adm1n_...` is found. So we added a rule for our own token format in `.gitleaks.toml` (`tb_<word>_<20+ chars>`), on top of the default rules.

With this rule, `gitleaks dir` finds nothing (the token was removed in step 2) but `gitleaks git` finds it twice: in c84d83d (line 9) and in f00fa7a (line 15). The second commit moved the line, so gitleaks sees it as added again. That's why `.gitleaksignore` has two fingerprints instead of one.

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|----|------|------|----------|-----------------------|----------|--------|----------|
| F7 | gitleaks | taskboard-token | app/routers/debug.py:9 (c84d83d) and :15 (f00fa7a) | n/a | Accept | Fake token from the lab, never valid. A real one would have been revoked and replaced first. Removed from the code in d99f4e4, both fingerprints are in `.gitleaksignore`. | PR #10 |

The fake key used by the tests since session 3 (`test-key-not-a-secret`) is not reported.

Why does the history scan find the token and not the files scan? The files scan only looks at the files as they are now, and we removed the token in step 2. The history scan reads every commit, and the commits that added the token are still there.

Who can read that commit today? The repo is public, so anyone on the Internet, plus every clone and fork made since the push.

If the token were real, why is deleting the line or rewriting the history not enough? Copies already exist (clones, forks, caches, people who saw it), so the token must be treated as leaked: revoke it, create a new one, keep it in an environment variable, then clean the history if we want.

Would GitHub secret scanning recognise `tb_admin_...`? No, it only knows the formats of known providers (AWS, Stripe, GitHub tokens...). Here even the default gitleaks rules missed it. One tool with its default config is not enough: we need more than one tool, and rules for our own formats.

## Limits

- Gitleaks caught our example of T3 with the custom rule. pip-audit found known issues in a dependency, related to T4. It cannot tell if a new package is malicious.
- For T6 we need a test with two users. The scanners don't know who owns each task.
- Bandit flagged two risks we missed (T14 and T15). The original sample was isolated for scanning, so the unsafe calls were not reachable over HTTP.
- We counted one false positive in the app (F3). Too many would make people ignore real alerts.
- If we missed a real issue rated Low like a hardcoded password, we would lower the severity threshold for app code.
