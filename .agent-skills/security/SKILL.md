---
name: security
description: Apply this cross-cutting skill when a service handles authentication, authorization, untrusted input, secrets, uploads, outbound HTTP, browser security, rate limits, or dependency and supply-chain risk. It complements the active framework skill; it does not replace it.
---

# Skill: Cross-Cutting Security

> Applies to every service and framework when a security-relevant boundary is in scope.

## Role and scope

This skill identifies security decisions and delivery controls across services.
Use it together with the active framework skill, its local security rule, and
`shared/conventions.md`; those rules define framework implementation details
and repository-wide constraints.

It applies to authentication, authorization, user-supplied input, file uploads,
secrets, sessions, third-party integrations, outbound HTTP, browser-facing
security controls, rate limits, SQL/injection risk, and dependency hygiene.
It does not replace an architecture decision, choose an identity provider, or
authorize a new dependency.

The core rules apply to all services. Browser header, CORS, and CSRF sections
apply only to browser-facing endpoints. Mobile secure storage remains governed
by [`flutter/flutter.md`](../flutter/flutter.md); certificate pinning is
intentionally deferred because it requires a product, network, and certificate
rotation decision.

## Start with a trust-boundary review

Before implementing a security-relevant change, identify:

1. the caller or producer and what data is untrusted;
2. assets at risk: accounts, permissions, credentials, personal data, money,
   availability, and internal services;
3. affected operations and abuse cases, including impersonation, unauthorized
   access, injection, data disclosure, replay, and resource exhaustion;
4. existing auth, proxy, secret, dependency, logging, and operational controls.

Do not invent a new auth flow, identity provider, token format, CORS policy,
file-upload capability, elevated role, external integration, or rate-limit
policy. Inspect current evidence and ask the user when the decision is absent
or changing it would affect clients or security posture.

## Authentication and sessions

- Enforce authentication on the backend for every protected operation; client
  visibility checks are never an access-control boundary.
- Reuse the established identity/session mechanism. For a new mechanism,
  compare server-managed sessions, opaque tokens, and signed JWTs against the
  deployment topology, revocation needs, browser/mobile clients, and operations
  before proposing one.
- Verify token signature using a configured trusted key and algorithm; never
  select the verification algorithm from an untrusted token header.
- Validate expiry and the issuer/audience/not-before claims required by the
  selected protocol and issuer. The token consumer must reject a token that is
  invalid for its configured issuer, audience, or time window. See OWASP's
  [REST security guidance](https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html).
- Short-lived access credentials reduce exposure, but their lifetime is a
  project policy. Do not hardcode a universal duration into a reusable rule.
- If refresh tokens are used and revocation matters, use rotation and durable,
  server-controlled revocation/session state or an equivalent documented
  strategy. Store server-side token references safely, not plaintext secrets.
- Prefer asymmetric verification when independently deployed services must
  verify tokens without sharing one signing secret. A single-service symmetric
  design can be valid when key custody and rotation are defined.
- Passwords use a purpose-built adaptive password hash; never store or log
  plaintext passwords.

## Authorization

- Apply deny-by-default and least privilege to endpoints, service accounts, and
  data access.
- Middleware may establish identity, but the service operation verifies roles,
  tenant scope, ownership, and relationship-based access for the specific
  resource. A guessed identifier must not bypass object-level authorization.
- Decide with the product/security owner whether a denied request returns 403
  or a privacy-preserving 404 when resource existence is sensitive. Apply that
  policy consistently and avoid detailed denial messages.
- Log authorization failures with safe identifiers and an operation name; do
  not log credentials or sensitive payloads.

See OWASP's [authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
for least-privilege and object-level checks.

## Input, output, uploads, and outbound HTTP

- Validate every external value at its boundary: HTTP route/query/header/body,
  message, webhook, file, environment value, CLI argument, or third-party
  response. Check type, length, format, range, and allowed values.
- Prefer allowlists over blocklists. Parameterize SQL and use framework-safe
  escaping/encoding for HTML, templates, shells, file paths, and logs.
- Never pass user input directly to SQL, shell commands, file-system paths,
  template engines, deserializers, or dynamic evaluators.
- Bound body size, upload size, pagination size, query depth, concurrency, and
  timeouts before costly work begins.
- For file uploads, check declared type and content signature (magic bytes),
  limit size, generate server-side names, isolate storage, and scan or
  quarantine content when the threat model requires it. File extensions alone
  are not validation.
- Treat user-influenced URLs as an SSRF boundary. Allowlist schemes and hosts,
  reject private/reserved targets and unsafe redirects, set timeouts, and do
  not proxy arbitrary URLs into the internal network.

## Secrets and sensitive data

- Never commit passwords, API keys, signing keys, certificates, connection
  strings, or real environment-specific endpoints.
- Inject secrets through the established environment or managed secret store.
  Document required names in `.env.example` using safe placeholders only.
- Define a secret owner, rotation process, and incident procedure. Rotate a
  secret immediately on suspected disclosure; deleting it from source history
  alone is not remediation.
- Redact secrets, tokens, credentials, full request bodies, and unnecessary
  personal data from logs, traces, errors, analytics, and API responses.
- Collect personal data only for a defined purpose and retain it according to
  the product's documented policy; do not infer legal/compliance requirements.

## Transport, proxies, and browser controls

Require TLS for production client-to-service and service-to-service traffic.
Determine whether TLS and security headers are terminated at the application,
gateway, CDN, or ingress before adding controls. Do not trust
`X-Forwarded-For`, `Forwarded`, or similar headers unless a known proxy
sanitizes and supplies them.

For browser-facing responses, configure controls appropriate to the response
type and deployment:

| Control | Guidance |
|---|---|
| `X-Content-Type-Options` | Set `nosniff` for browser-served content. |
| Clickjacking defense | Use a reviewed CSP `frame-ancestors` policy; use `X-Frame-Options: DENY` where compatible with the intended embedding policy. |
| Content Security Policy | Define a restrictive, application-specific policy for HTML documents. Do not copy a permissive policy blindly. |
| `Referrer-Policy` | Use a privacy-preserving value such as `strict-origin-when-cross-origin` when compatible with product needs. |
| `Permissions-Policy` | Disable browser features the application does not use. |
| HSTS | Enable at the TLS-serving boundary after confirming all relevant hosts support HTTPS and the rollback implications are understood. |

CORS is a browser access policy, not authentication or authorization. For
credentialed browser requests, allowlist exact origins, methods, and headers;
do not use `Access-Control-Allow-Origin: *`. Explicit-origin responses should
vary on `Origin`. [MDN's CORS guidance](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
documents this browser requirement.

When cookie-based authentication permits state-changing browser requests,
design CSRF protection in addition to cookie attributes. `HttpOnly`, `Secure`,
and an appropriate `SameSite` value are important but are not universally a
complete CSRF defence. Use the established CSRF mechanism, origin checks, and
safe HTTP-method policy; see the [OWASP CSRF cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html).

## Abuse controls and availability

- Apply rate limits at the gateway or application boundary according to the
  service's abuse model, usually per authenticated subject and/or source IP.
- Authentication, password reset, upload, search, and costly integration
  endpoints commonly need stricter limits. A multi-instance deployment needs a
  shared or edge-enforced counter; per-process memory is not a global limit.
- Return 429 with a meaningful `Retry-After` value when a client is limited.
- Bound retries, backoff, queues, worker concurrency, request lifetimes, and
  outbound connection resources. Retries must be safe for the operation.

## Dependency and supply-chain hygiene

- Inspect the project manifest, lock/integrity artifacts, CI, and package
  manager before adding or updating a dependency. For Go, review `go.mod` and
  `go.sum`; do not demand a lockfile format Go does not use.
- New dependencies require explicit approval and a review of maintenance,
  license, provenance, transitive impact, and why existing capabilities are
  insufficient.
- Use the detected ecosystem's vulnerability scanner when it is configured or
  available (for example, `govulncheck` for Go). Triage advisories by reachability,
  runtime exposure, severity, and upgrade risk.
- Never apply forced audit remediation or dependency upgrades automatically.
  Review the resulting dependency diff and run relevant tests.

## Delivery checklist

- [ ] Trust boundaries, assets, abuse cases, and existing controls were reviewed
- [ ] Protected operations authenticate callers and authorize role, tenant, and resource ownership
- [ ] External input is validated and safely parameterized or encoded at every affected boundary
- [ ] Upload, URL-fetch, request-size, pagination, timeout, and retry limits are appropriate where those capabilities exist
- [ ] Secrets and sensitive data are absent from source, logs, errors, and responses
- [ ] TLS/proxy ownership is understood; browser headers, CORS, and CSRF controls are configured where applicable
- [ ] Rate limits and 429 behavior match the deployment's scaling model where abuse controls are needed
- [ ] Dependency changes were approved and vulnerability findings were triaged
- [ ] Security-relevant success, denial, malformed-input, and failure paths have tests or documented verification

## Related skill files

- [`shared/conventions.md`](../shared/conventions.md) — repository-wide secrets, storage, dependency, and delivery rules
- [`flutter/flutter.md`](../flutter/flutter.md) — mobile storage guidance
