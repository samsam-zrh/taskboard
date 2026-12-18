# TaskBoard threat model

## 1. Data flow diagram

The diagram shows the planned deployment. For now, tasks stay in memory and CI only runs checks.

```mermaid
flowchart LR
  subgraph internet [Internet, untrusted]
    client[API client]
  end
  subgraph runtime [TaskBoard runtime]
    api([TaskBoard API])
    db[(Tasks DB)]
    logs[(Logs)]
  end
  subgraph delivery [Delivery chain]
    dev[Developer]
    repo[(GitHub repository)]
    ci([GitHub Actions runner])
  end

  client -->|F1 HTTPS requests + X-API-Key| api
  api -->|F2 JSON responses| client
  api -->|F3 Read and write tasks| db
  db -->|F4 Task data| api
  api -->|F5 Log lines| logs
  dev -->|F6 Push commits| repo
  repo -->|F7 Code and workflow| ci
  ci -.->|F8 Planned deployment| api
```

| Flow | From → To | What moves | Crosses a boundary? |
| --- | --- | --- | --- |
| F1 | Client → API | HTTPS requests to /tasks (with X-API-Key) and /health | Yes |
| F2 | API → Client | Status codes and JSON when applicable | Yes |
| F3 | API → DB | Queries to read, create, update or delete tasks | No |
| F4 | DB → API | Tasks and query results | No |
| F5 | API → Logs | Request paths, status codes and errors | No |
| F6 | Developer → GitHub | Commits with code, tests or CI changes | No |
| F7 | GitHub → Runner | Source code and CI workflow | No |
| F8 | Runner → API | New version of TaskBoard (planned) | Yes |

## 2. Threats

L = likelihood, I = impact (1 to 3, scale from the lab), Risk = L × I. Scores are for main as it is today, so they take into account what we already did in sessions 1 and 2. When two threats have the same risk, we put first the ones about secrets and code.

| ID | Element | STRIDE | Threat | L | I | Risk | Response |
|----|---------|--------|--------|---|---|------|----------|
| T1 | F1 Client → API | S | Anyone on the Internet can call every /tasks endpoint, there is no authentication. They can read, edit and delete all the tasks. | 3 | 3 | 9 | Mitigate: API key on /tasks (Step 4) ([SR-1](security-requirements.md#sr-1)) |
| T2 | Tasks DB | D | Title and description are limited, but not the number of tasks. A script that sends POST /tasks in a loop fills the memory until the app crashes (we tested 20 000 tasks, all accepted). | 3 | 3 | 9 | Mitigate: maximum number of tasks in the store ([SR-2](security-requirements.md#sr-2)) |
| T3 | GitHub repository | I | Someone commits a real API key (in .env, a test or the README). The repo is public, so anyone can find it, and it stays in the history even if we delete the file. | 2 | 3 | 6 | Mitigate: .gitignore and .env.example (already there) + secret scanning ([SR-3](security-requirements.md#sr-3)) |
| T4 | GitHub Actions runner | T | requirements.txt has no pinned versions and the lint job installs ruff without a version. A compromised or typosquatted package would run on the runner at the next pipeline, and later in prod. | 2 | 3 | 6 | Mitigate: pin versions with hashes + pip-audit (SCA session) ([SR-4](security-requirements.md#sr-4)) |
| T5 | F1 Client → API | I | If the API is reachable in plain HTTP, someone on the same network (public wifi) can read the API key and the tasks, then reuse the key. | 2 | 3 | 6 | Transfer: TLS handled by the hosting platform (session 5) ([SR-5](security-requirements.md#sr-5)) |
| T6 | TaskBoard API | E | With one shared key, any client can edit or delete the tasks of the others. IDs are sequential so they are easy to guess (OWASP API1, BOLA). | 2 | 3 | 6 | Accept (see section 3) |
| T7 | TaskBoard API | D | The body is read and parsed before any check, even without a key: a 30 MB body takes about 40 times longer to get its answer. With many big requests the API slows down for everyone, and there is no rate limit. | 3 | 2 | 6 | Mitigate: body size limit and rate limit on the reverse proxy (session 5) |
| T8 | Tasks DB | D | Tasks are only in memory. A crash or a redeploy deletes everything and there is no backup. | 2 | 3 | 6 | Accept (see section 3) |
| T14 | TaskBoard API | E | A debug route could pass user input to a shell. | 2 | 3 | 6 | Removed ping (F1 in scan triage) |
| T15 | TaskBoard API | E | A calculator using eval could run Python code from a request. | 2 | 3 | 6 | Removed calc (F2 in scan triage) |
| T9 | Logs | R | When a task is deleted, nothing is logged. We can't know which task was deleted or when. | 2 | 2 | 4 | Mitigate: log each delete with the task id and the time |
| T10 | TaskBoard API | E | If TASKBOARD_API_KEY is missing or empty on the server and the check lets requests through (fail open), the API is open to everyone again. | 1 | 3 | 3 | Mitigate: fail closed, 503 when no key is configured (Step 4) ([SR-1](security-requirements.md#sr-1)) |
| T11 | F6 Developer → GitHub | T | Someone pushes directly on main or merges a red PR. The ruleset already blocks it (PR + 1 approval + 4 required checks), but an admin of the repo can still change the ruleset. | 1 | 3 | 3 | Mitigate: ruleset on main (already in place) |
| T12 | GitHub Actions runner | E | A malicious step uses the GITHUB_TOKEN to push code or tags on the repo. | 1 | 3 | 3 | Mitigate: permissions: contents: read and persist-credentials: false (already in place) |
| T13 | GitHub Actions runner | T | An action tag (like @v6) is moved to malicious code, as with tj-actions/changed-files in March 2025. Our actions are pinned by SHA, but nobody updates the pins. | 1 | 2 | 2 | Mitigate: SHA pins (already in place) + Dependabot for the actions |

## 3. Accepted risks

- T6: only our team uses TaskBoard for now, so one shared key is fine. We will add one key per user and an owner check when we add accounts.
- T8: keeping tasks in memory is the course choice for now and they are only test data. We will look at it again when we add a database, at the latest before deploying in session 5.

## 4. Review

- F1 now shows the key for /tasks. /health stays public. The database and deployment are still planned.
- All six STRIDE categories are covered. The client and developer appear through F1 and F6. The other five elements have their own entries.
- For scores of 6 or more, T1 is mitigated for clients without a key. T2, T3, T4 and T7 still need work. The host will handle HTTPS (T5). We accepted T6 and T8 for this lab.
- The five tests in tests/test_auth.py check SR-1. With the temporary change, the API returned 200 instead of 503 and [CI failed](https://github.com/samsam-zrh/taskboard/actions/runs/50252625794). The tests passed again after the revert.
- We should review the model when we add user accounts or deploy the API.
- Amine pointed out that the runner downloads packages. The first diagram missed this dependency, which matters for T4.
