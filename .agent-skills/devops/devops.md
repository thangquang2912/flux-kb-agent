---
name: devops
description: Use this skill when creating or modifying CI/CD pipelines, Docker or container configuration, infrastructure automation, deployment workflows, environment configuration, observability, or rollback procedures.
---

# Skill: DevOps / CI/CD

> Applies to: `docker/**`, `.github/**`, `devops/**`, CI/CD configuration, container files, and deployment manifests

## Role

Defines repeatable build, container, deployment, observability, security, and
rollback operations. It evaluates infrastructure choices against project
reliability and operational capacity; it does not define business boundaries.

## Version baseline

Prefer modern container and CI/CD standards: Docker Compose v2 specification,
multi-stage container builds with minimal Linux or Distroless base images,
GitHub Actions runners with pinned action SHAs, and OpenID Connect (OIDC)
federation for cloud providers.

## Consuming project profile

Read the repository's `PROJECT_PROFILE.md` when present and verify its
operations claims against the consuming project before relying on them. Treat
only `Confirmed` claims as facts. If the profile is absent or `Unverified`,
inspect Compose files, container manifests, and workflow directories before
assuming an existing deployment setup or CI configuration. Validate changes
against the files that actually exist; introduce CI only when its scope and
required checks are clear.

## Rule files

Read only the rules relevant to the task:

| Concern | Rule file |
|---|---|
| Pipeline stages and quality gates | [`rules/01-structure.md`](./rules/01-structure.md) |
| Container standards and Docker Compose | [`rules/02-containers.md`](./rules/02-containers.md) |
| Secrets, identity, and security scanning | [`rules/04-security-secrets.md`](./rules/04-security-secrets.md) |
| Zero-downtime deployments and rollbacks | [`rules/05-deployments-rollbacks.md`](./rules/05-deployments-rollbacks.md) |
| Observability, telemetry, and operations | [`rules/06-observability.md`](./rules/06-observability.md) |

## Task dispatch

Load the narrowest rule file that matches the change, and combine it with
the relevant cross-cutting skill when the work crosses that boundary:

| Task | Required focus |
|---|---|
| Pipeline or workflow | `rules/01-structure.md` |
| Container or Compose change | `rules/02-containers.md` |
| Secrets, permissions, or scanners | `rules/04-security-secrets.md` |
| Deployment or rollback | `rules/05-deployments-rollbacks.md` |
| Logs, metrics, traces, health, or alerts | `rules/06-observability.md` |

If a change spans multiple rows, load each applicable rule and preserve the
strongest requirement. For independently deployable services, also load
`microservices` and the service framework's microservice rule.

## Shared expectations

- Never commit secrets, credentials, or private keys; inject them at runtime.
- Build an immutable container artifact once and promote it across environments.
- Run container processes as non-root users with pinned base images.
- Enforce automated quality, security, and test gates before deployment.
- Ensure all deployments are idempotent and include automated health checks and a tested rollback plan.

## Verification before delivery

- Confirm the affected workflow, container, deployment, or manifest is the
  actual file used by the project.
- Run the repository's configured formatter, linter, tests, security checks,
  and build/package checks; do not invent commands that the project does not
  define.
- For deployment changes, verify readiness/liveness checks, immutable artifact
  traceability, staged promotion, and rollback behavior.
- For observability changes, verify correlation, sensitive-data redaction, and
  actionable health or alert signals.

See the selected rule file's checklist for the required evidence and failure
gates.

## Official references

- [Docker documentation & best practices](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [GitHub Actions documentation](https://docs.github.com/en/actions)
- [OpenSSF Best Practices](https://bestpractices.coreinfrastructure.org/)
- [The Twelve-Factor App](https://12factor.net/)
- [DORA DevOps capabilities](https://dora.dev/research/)
