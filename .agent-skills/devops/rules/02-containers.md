# Rule: DevOps — Container Standards & Docker Compose

> Part of: [`../devops.md`](../devops.md)
> Applies to: `Dockerfile*`, `docker-compose*.yml`, `docker/**`

---

## Multi-stage container builds

Keep final runtime images minimal, secure, and devoid of build tools, source code, and intermediate caches:

```dockerfile
# ✅ Stage 1: Build & Package
FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /build
COPY pom.xml mvnw ./
COPY .mvn .mvn
RUN ./mvnw dependency:go-offline
COPY src src
RUN ./mvnw clean package -DskipTests

# ✅ Stage 2: Minimal, Unprivileged Runtime
FROM eclipse-temurin:21-jre-alpine AS runner
WORKDIR /app
RUN addgroup -S appgroup && adduser -S appuser -G appgroup
USER appuser
COPY --from=builder --chown=appuser:appgroup /build/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

---

## Container standards

- **Run as non-root**: Never run container processes as `root`. Create and switch to a dedicated low-privilege user.
- **Pin base image versions**: Use explicit tags or image digests (e.g. `alpine:3.20` or `@sha256:...`); avoid `:latest`.
- **Maintain a strict `.dockerignore`**: Always exclude `.git`, `.env*`, `node_modules`, IDE configs, and build target folders.
- **Order layers for caching**: Place dependencies and lockfiles before source code so frequent code edits reuse cached dependencies.
- **Zero secrets in images**: Never pass secrets via `ARG` or `ENV` into Docker layers. Inject secrets at container startup.

---

## Docker Compose conventions

- Always specify healthchecks on stateful services (databases, caches, message brokers).
- Map ports explicitly only when required by developers; use internal Docker networks for service-to-service communication.
- Externalize environment variables using `.env.example` templates; never commit sensitive production values.

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-appdb}
      POSTGRES_USER: ${POSTGRES_USER:-postgres}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-postgres} -d ${POSTGRES_DB:-appdb}"]
      interval: 5s
      timeout: 5s
      retries: 5
```

---

## Checklist

- [ ] Multi-stage build separates SDK/compilers from runtime container
- [ ] Container runs under a designated non-root user
- [ ] Base images are pinned to specific versions (no `:latest`)
- [ ] `.dockerignore` excludes secrets, `.git`, and build outputs
- [ ] Dependent services in Compose define healthchecks and depend on healthy status
