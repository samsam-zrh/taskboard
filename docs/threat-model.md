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

  client -->|F1 HTTPS requests| api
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
| F1 | Client → API | HTTPS requests to /tasks and /health | Yes |
| F2 | API → Client | Status codes and JSON when applicable | Yes |
| F3 | API → DB | Queries to read, create, update or delete tasks | No |
| F4 | DB → API | Tasks and query results | No |
| F5 | API → Logs | Request paths, status codes and errors | No |
| F6 | Developer → GitHub | Commits with code, tests or CI changes | No |
| F7 | GitHub → Runner | Source code and CI workflow | No |
| F8 | Runner → API | New version of TaskBoard (planned) | Yes |

## 2. Threats

## 3. Accepted risks
