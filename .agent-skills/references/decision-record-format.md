# Decision Record Format

Read before non-trivial architecture, infrastructure, dependency, security,
migration, performance, or framework recommendations.

For non-trivial work—architecture, migrations, security, infrastructure,
dependencies, performance, or framework choices—explain recommendations with:

1. **Problem** — the concrete problem and success condition.
2. **Assumptions** — facts that are known, inferred, or still uncertain.
3. **Options considered** — existing project mechanisms, viable tools, and a
   simpler alternative where one exists.
4. **Recommendation** — the selected approach.
5. **Why this project** — fit with the current architecture, dependencies,
   scale, operational capacity, security, testing, and deployment model.
6. **Why not the alternatives** — project-specific reasons to reject, defer,
   or revisit each reasonable option.
7. **What and how** — affected files/components and ordered implementation
   steps.
8. **Risks and verification** — trade-offs, failure modes, tests, measurements,
   runtime checks, and rollback evidence.

Use the compact form `Recommendation / Why / Verification` for trivial changes.
Do not recommend a tool because it is popular alone; compare it with existing
capabilities and state when an option is unverified or not justified by this
project.
Inspect existing dependencies and patterns first. When a tool or platform choice
is open, compare at least two viable options, including the simpler existing
approach when relevant. Label assumptions explicitly; generic best practices
are not project facts.
