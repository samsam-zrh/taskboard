# TaskBoard security requirements

## SR-1

- Threat: T1 (risk 9)
- Requirement: All /tasks routes return 401 if X-API-Key is missing or wrong. If TASKBOARD_API_KEY is unset or empty on the server, they return 503.
- ASVS 5.0: V6 Authentication
- Verified by: not yet. See tests/test_auth.py in step 4.
- Abuse story: As an anonymous user, I call GET /tasks to read the list without a key. I get 401 and no tasks.

## SR-2

- Threat: T2 (risk 9)
- Requirement: Set a limit on the number of tasks in memory. At the limit, POST /tasks returns 409 and the list stays unchanged.
- ASVS 5.0: V2 Validation and Business Logic
- Verified by: not yet. Set the limit to 3 in a test and check that the fourth task is refused.
- Abuse story: As a client, I keep adding tasks to fill the server memory. Once the store is full, I get 409 and can still read existing tasks.

## SR-3

- Threat: T3 (risk 6)
- Requirement: Keep .env out of Git and use placeholders in .env.example. Block a push if the secret scanner detects a supported credential.
- ASVS 5.0: V13 Configuration
- Verified by: checked that Git ignores .env. Push protection still needs a check with a dummy test token.
- Abuse story: As a visitor, I search the public repo for a working key. I only find placeholders or fake test keys.

## SR-4

- Threat: T4 (risk 6)
- Requirement: Pin all Python dependencies, including Ruff, and check their hashes with pip --require-hashes in CI. Run pip-audit to flag known vulnerabilities.
- ASVS 5.0: V15 Secure Coding and Architecture
- Verified by: not yet. In the SCA session, change a hash in a test copy and check that pip fails.
- Abuse story: As a package maintainer, I publish a modified package to run my code in CI. If the hash differs, pip refuses to install it.

## SR-5

- Threat: T5 (risk 6)
- Requirement: In production, the hosting platform must only expose the API over HTTPS. Close the HTTP port and use a valid certificate.
- ASVS 5.0: V12 Secure Communication
- Verified by: not yet. In session 5, check that HTTP fails and HTTPS returns 200 on /health.
- Abuse story: As someone on the same Wi-Fi, I try to read the API key from network traffic. The header stays encrypted.
