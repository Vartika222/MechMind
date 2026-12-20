# services/core-api — Spring Boot 3.5 / Java 21

Modules and state machines: ../../docs/ARCHITECTURE.md §2.1. Contracts: ../../docs/API.md.

```bash
./gradlew spotlessApply      # format
./gradlew spotlessCheck test # what CI runs
./gradlew bootRun            # needs Postgres from infra/docker-compose.yml
```

- `GET /v1/ping`, `GET /actuator/health`, OpenAPI at `/v3/api-docs` and `/swagger-ui.html`.
- Flyway migrations live in `src/main/resources/db/migration` and own the `app` schema only.
- `ApplicationIT` boots the app against pgvector Postgres with Testcontainers. It is skipped when Docker isn't available and runs in CI.
- Still to add: Spring Security + Firebase OTP (W1 spike), ArchUnit module rules, tenancy/users/jobs (W2).
