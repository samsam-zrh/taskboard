# Image hardening

| Measure | Naive image | Hardened image |
|---|---|---|
| Image size | | |
| User running the API | | |
| Files copied that should not be there | | |
| Secret visible with docker inspect or history | | |
| HIGH + CRITICAL vulnerabilities (Trivy) | | |
| Of which with a fix available | | |
| Hadolint warnings | | |
| Trivy config findings (HIGH, CRITICAL) | | |

## First Dockerfile

`COPY . .` can include Git history (.git), local secrets (.env) and packages built for a different system (.venv).

To check the fake key without starting the container:
```sh
docker inspect taskboard:naive --format '{{json .Config.Env}}'
```

As with the token in Git history in session 4, removing the key later won't change copies people already have.

If the API runs as root, someone who takes control of it could change root-owned system files inside the container.
