# Rule: DevOps — Zero-Downtime Deployments & Rollbacks

> Part of: [`../devops.md`](../devops.md)
> Applies to: Deployment manifests, Kubernetes, Docker Compose, and rollout automation

---

## Deployment strategies

Choose a deployment strategy that minimizes downtime and risk:

| Strategy | Mechanism | Rollback ease | Best when... |
|---|---|---|---|
| **Blue-Green** | Duplicate environment; instant router cutover | Instant (switch router back) | Sufficient infrastructure capacity exists |
| **Canary** | Route 2–5% of traffic to new revision; promote if healthy | Fast (revert canary route) | High-traffic services require real-user verification |
| **Rolling** | Incrementally replace instances with readiness probes | Moderate (roll out prior revision) | Resource-constrained or standard container services |

---

## Health probes & lifecycle

- **Startup probe**: Guards slow-starting applications before readiness/liveness probes begin.
- **Readiness probe**: Directs traffic to the instance **only** when it is fully warmed and ready to accept requests.
- **Liveness probe**: Detects deadlocks and restarts unresponsive containers. Do not tie liveness to external dependencies (e.g. database down should not cause application restart loops).
- **Graceful shutdown**: Handle `SIGTERM` signals properly. Allow a grace period (e.g. 15–30s) to finish in-flight requests and drain connection pools before terminating.

---

## Decoupled database migrations (Expand-Contract)

Never run breaking schema migrations during application deployment:

1. **Expand**: Add new nullable columns or tables. Old code and new code both function.
2. **Deploy**: Deploy the new application version that writes to the new schema.
3. **Contract**: In a subsequent release, remove deprecated columns and constraints.

---

## Checklist

- [ ] Deployments are zero-downtime and idempotent
- [ ] Readiness probes ensure traffic only hits warmed containers
- [ ] Liveness probes avoid failing due to transient downstream outages
- [ ] Applications handle `SIGTERM` gracefully with connection draining
- [ ] Database migrations follow backward-compatible expand-contract cycles
- [ ] Documented, fast rollback mechanism exists for every deployment
