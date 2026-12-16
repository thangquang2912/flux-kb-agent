# Rule: DevOps — Pipeline Stages & Lifecycle

> Part of: [`../devops.md`](../devops.md)
> Applies to: `docker/**`, `.github/**`, `devops/**`, and CI/CD pipelines

---

## Pipeline stage discipline

Execute delivery pipelines in explicit, ordered stages with unambiguous quality gates:

| Stage | Goal | Actions | Failure policy |
|---|---|---|---|
| **1. Static Validation** | Fast syntax & style verification | Formatting check, linters, type checks | Fail immediately (block) |
| **2. Fast Tests** | Logic verification | Unit tests, mock-based component tests | Fail immediately (block) |
| **3. Security & Audit** | Supply chain & vulnerability defense | SAST, secret detection, dependency scanning | Block on high/critical findings |
| **4. Package & Build** | Immutable artifact creation | Multi-stage Docker build, push with Git SHA tag | Block on build/packaging error |
| **5. Integration / Smoke** | Boundary & runtime verification | Ephemeral container tests (Testcontainers/Compose) | Block promotion on failure |
| **6. Staged Delivery** | Safe environment rollout | Automated staging deploy, approval gate for prod | Block promotion on error |
| **7. Post-Deploy Health** | Verification in target environment | Readiness/liveness checks, smoke synthetic tests | Auto-trigger rollback on failure |

---

## Gate enforcement rules

- **Never bypass failing gates**: Do not silence failing tests or security warnings to achieve a green build.
- **Fail fast**: Place cheap static checks and unit tests before expensive container builds or integration tests.
- **Traceability**: Every artifact, container image, and release must link directly to an immutable Git commit SHA.
- **Environment isolation**: Stages must not depend on external state from previous untracked runs.

---

## Checklist

- [ ] Pipeline runs in explicit, ordered stages from fastest to slowest
- [ ] Static validation and unit tests run before container packaging
- [ ] Security and secret scans are mandatory quality gates
- [ ] Deployments require passing all upstream verification stages
- [ ] Post-deployment health checks verify availability before marking success
