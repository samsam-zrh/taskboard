# TaskBoard threat model

## 1. Data flow diagram

```mermaid
flowchart LR
  subgraph internet [Internet, untrusted]
    client[API client]
  end
  subgraph runtime [TaskBoard runtime]
    api([TaskBoard API])
  end

  client -->|F1 HTTPS JSON| api
```

## 2. Threats

## 3. Accepted risks
