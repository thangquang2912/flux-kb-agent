# Rule: DevOps — Observability, Health Signals & Operations

> Part of: [`../devops.md`](../devops.md)
> Applies to: Logging configuration, metrics, tracing, health endpoints, and alerts

---

## Telemetry standards

Implement the three pillars of observability across all services:

| Pillar | Format / Protocol | Key requirements |
|---|---|---|
| **Logs** | Structured JSON | Include `timestamp`, `level`, `service`, `trace_id`, `message` |
| **Metrics** | Prometheus / OpenTelemetry | Follow RED method: **R**ate (req/s), **E**rrors, **D**uration (latency) |
| **Traces** | W3C Trace Context (`traceparent`) | Propagate trace headers across microservice HTTP/message hops |

---

## Log sanitization & safety

- **Never log sensitive data**: Mask or omit authorization tokens, passwords, API keys, card numbers, and PII.
- **Avoid log flooding**: Use appropriate levels (`DEBUG` restricted to local/development; `INFO`/`WARN`/`ERROR` in production).
- **Correlate requests**: Always attach an incoming `X-Correlation-ID` or OpenTelemetry trace ID to log messages.

---

## Alerting principles

- **Alert on symptoms, not noise**: Alert when users experience problems (error rates exceeding SLO, latency p95/p99 breaches), rather than transient CPU/memory spikes.
- **Include runbook links**: Every critical alert notification should provide an actionable runbook link, dashboard link, and recommended triage procedure.

---

## Checklist

- [ ] Production logs use structured JSON with trace correlation IDs
- [ ] Logs never contain tokens, secrets, or sensitive personal data
- [ ] Services expose standardized health endpoints (`/health/live`, `/health/ready`)
- [ ] RED metrics are collected for HTTP APIs and background workers
- [ ] Alerts trigger on customer-impacting SLO breaches with actionable runbooks
