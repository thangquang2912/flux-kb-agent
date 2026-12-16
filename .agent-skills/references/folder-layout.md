# Package structure reference

Read when locating files or maintaining this package; not required for ordinary task routing.
Paths in the tree are relative to the package root.

## Folder layout

```
agent-skills/
├── INDEX.md                               <- canonical skill/workflow guide
├── README.md                               <- concise installation and usage overview
├── PLAN.md                                <- tracked plan for the current larger change
├── CHANGELOG.md                            <- unreleased and released governance changes
├── PROJECT_PROFILE.md                      <- status-labeled consuming-project facts
├── AGENTS.md                              <- agent discovery adapter
├── CLAUDE.md                              <- Claude discovery adapter
├── GEMINI.md                              <- Gemini discovery adapter
├── governance/
│   ├── GOVERNANCE_REVIEW.md                <- checklist for governance-rule changes
│   ├── RELEASING.md                         <- SemVer, release verification, and rollback policy
│   ├── reading-cleanup-review.md            <- cleanup evidence and policy comparison
│   └── skills-improvement-review.md         <- four-stage change evidence
├── .github/
│   ├── copilot-instructions.md             <- Copilot discovery adapter
│   └── workflows/
│       └── skills-validation.yml           <- pinned governance validation CI
├── spring-boot/
│   ├── README.md                          <- generic backend fallback
│   ├── spring-boot.md                      <- Spring Boot entry skill
│   └── rules/
│       ├── 01-mapping.md                   <- converter / entity↔DTO rules
│       ├── 02-constants.md                 <- constants class conventions
│       ├── 03-exceptions.md                <- exception hierarchy + GlobalExceptionHandler
│       ├── 04-structure.md                 <- layer discipline, method sizing, injection
│       ├── 05-database.md                  <- transactions, schema, and queries
│       ├── 06-logging.md                   <- logging conventions
│       ├── 07-config.md                    <- profiles and secrets
│       ├── 08-testing.md                   <- backend test conventions
│       ├── 09-api-response.md              <- REST response contracts
│       ├── 10-specifications.md            <- JPA Specifications
│       ├── 11-microservices.md             <- service boundaries and Spring integration
│       └── 12-event-driven.md              <- producers, consumers, outbox, and recovery
├── golang/
│   ├── golang.md                           <- Go backend entry skill
│   └── rules/
│       ├── 01-structure.md                 <- package layout and layer boundaries
│       ├── 02-errors.md                    <- error wrapping and transport mapping
│       ├── 03-http.md                      <- handlers, middleware, and request boundaries
│       ├── 04-config.md                    <- environment-backed configuration
│       ├── 05-database.md                  <- persistence, transactions, and migrations
│       ├── 06-logging.md                   <- structured logging
│       ├── 07-testing.md                   <- unit, handler, and integration tests
│       ├── 08-api-response.md              <- JSON response and error contracts
│       ├── 09-microservices.md             <- Go service wiring and shutdown
│       └── 10-event-driven.md              <- workers, consumers, and recovery
├── react/
│   ├── react.md                            <- React web entry skill
│   ├── rules/
│       ├── 01-splitting-pages.md           <- page decomposition
│       ├── 02-constants.md                 <- constants file conventions
│       ├── 03-types.md                     <- TypeScript types/interfaces
│       ├── 04-services.md                  <- API call layer
│       ├── 05-utils.md                     <- pure helper functions
│       ├── 06-folder-scope.md              <- global vs. page-level placement
│       ├── 07-components-and-hooks.md      <- reusable components and hooks
│       ├── 08-state-management.md          <- React Query and global state
│       ├── 09-conventions.md               <- environment, TypeScript, aliases
│       └── 10-testing.md                   <- unit, component, hook, and E2E tests
│   └── scripts/
│       ├── wrap-pages.cjs                  <- optional page-structure migration helper
│       └── wrap-pages.test.cjs             <- migration-helper fixture tests
├── flutter/
│   ├── flutter.md                          <- Flutter entry skill
│   └── rules/
│       ├── 01-widgets.md                  <- widget decomposition
│       ├── 02-state.md                    <- Riverpod conventions
│       ├── 03-data.md                     <- clean architecture data layer
│       ├── 04-constants-models.md         <- constants, enums, entities
│       └── 05-testing.md                  <- unit, widget, and integration tests
├── express/
│   ├── express.md                           <- Express API conventions
│   └── rules/
│       ├── 01-structure.md                  <- feature structure and module responsibilities
│       ├── 02-http-boundaries.md            <- route handlers, middleware, contracts
│       ├── 03-errors-validation.md          <- validation and centralized error handling
│       ├── 04-security-performance.md       <- security headers, cookies, event-loop safety
│       ├── 05-testing-tooling.md            <- route tests, integration tests, package scripts
│       ├── 06-microservices.md              <- service boundaries and Node integration
│       └── 07-event-driven.md               <- producers, consumers, workers, and recovery
├── kotlin/
│   ├── kotlin.md                            <- Kotlin/JVM conventions
│   └── rules/
│       ├── 01-structure.md                  <- feature packages and project structure
│       ├── 02-types-null-safety.md          <- immutability, data classes, null safety
│       ├── 03-coroutines.md                 <- structured concurrency, dispatcher boundaries
│       ├── 04-errors-boundaries.md          <- typed errors, boundary isolation
│       ├── 05-testing-tooling.md            <- deterministic coroutine tests, build checks
│       ├── 06-microservices.md              <- service boundaries and JVM integration
│       └── 07-event-driven.md               <- coroutine consumers and delivery safety
├── asp-net/
│   ├── asp-net.md                           <- ASP.NET Core conventions
│   └── rules/
│       ├── 01-structure.md                  <- project layers, inward dependency rule
│       ├── 02-api-boundaries.md             <- thin endpoints, MapGroup, public DTOs
│       ├── 03-validation-errors.md          <- FluentValidation, RFC 7807 ProblemDetails
│       ├── 04-data-access.md                <- EF Core, AsNoTracking, migrations
│       ├── 05-security.md                   <- auth policies, secure headers, secrets
│       ├── 06-testing.md                    <- unit, API, integration, analyzers
│       ├── 07-microservices.md              <- service boundaries and .NET integration
│       └── 08-event-driven.md               <- producers, consumers, outbox, and recovery
├── winui/
│   ├── winui.md                              <- WinUI 3 / Windows App SDK entry skill
│   └── rules/
│       ├── 01-platform-project.md           <- APIs, solution boundaries, project setup
│       ├── 02-ui-mvvm.md                    <- UI, MVVM, binding, validation, accessibility
│       └── 03-async-errors-testing.md       <- lifetime, exceptions, testing
├── devops/
│   ├── devops.md                            <- CI/CD and operations conventions
│   └── rules/
│       ├── 01-structure.md                  <- pipeline stages and quality gates
│       ├── 02-containers.md                 <- multi-stage builds, non-root, Docker Compose
│       ├── 03-ci-automation.md              <- workflows, artifact promotion, monorepo caching
│       ├── 04-security-secrets.md           <- runtime secret injection, OIDC, CVE scanning
│       ├── 05-deployments-rollbacks.md      <- zero-downtime rollouts, health probes, rollbacks
│       ├── 06-observability.md              <- structured JSON logs, RED metrics, SLO alerts
│       └── 07-messaging-platforms.md        <- broker topology, health, security, and operations
├── ai-services/
│   ├── ai-service.md                      <- AI services entry skill
│   └── rules/
│       ├── 00-python-tooling.md           <- Python project setup and verification tooling
│       ├── 01-rag.md                      <- RAG pipeline conventions
│       ├── 02-mcp.md                      <- MCP server conventions
│       ├── 03-csv.md                      <- CSV import/export conventions
│       ├── 04-structure.md                <- FastAPI module structure
│       ├── 05-cv.md                       <- Computer Vision module conventions
│       ├── 06-microservices.md             <- service boundaries and FastAPI integration
│       ├── 07-event-driven.md              <- async workers, events, and recovery
│       └── 08-evaluation.md                <- dataset, baseline, and judge-based AI quality checks
├── project-architect/
│   ├── SKILL.md                            <- project planning and architecture
│   └── references/                         <- templates and design principles
│       ├── backlog-template.md             <- backlog output template
│       ├── blueprint-template.md           <- architecture output template
│       ├── oop-design-principles.md        <- object-oriented design guidance
│       ├── review-checklist.md             <- architecture review checklist
│       ├── roadmap-template.md             <- roadmap output template
│       └── system-design-principles.md     <- system-design guidance
├── code-task-planner/
│   └── SKILL.md                            <- evidence-based planning before coding
├── problem-analysis/
│   └── SKILL.md                            <- goal, problem, and solution analysis before planning
├── documentation/
│   └── SKILL.md                            <- product, API, and contributor documentation
├── microservices/
│   ├── SKILL.md                            <- backend microservice architecture
│   └── references/                         <- boundaries, communication, data, operations
├── event-driven/
│   ├── SKILL.md                            <- backend event-driven architecture
│   └── references/                         <- contracts, delivery, schemas, recovery
├── verify-before-answer/
│   └── SKILL.md                            <- freshness-sensitive answer verification
├── research-review/
│   └── SKILL.md                            <- main-agent research and diff review
├── latest-image/
│   └── SKILL.md                            <- newest screenshot retrieval
├── read-file/
│   ├── SKILL.md                            <- repository-first named-file lookup
│   └── scripts/
│       └── lookup.cjs                      <- dependency-free read-only locator
├── humanizer/
│   └── SKILL.md                            <- rewrite existing drafts in a natural voice
├── skill-router/
│   └── SKILL.md                            <- task-to-skill routing
├── security/
│   └── SKILL.md                            <- cross-cutting application security guidance
├── testing/
│   └── SKILL.md                            <- change-driven test-level and tool selection
├── shared/
│   └── conventions.md                     <- repo-wide rules (commits, env, testing, errors, dependencies)
├── scripts/
│   ├── validate-skills.cjs                 <- dependency-free governance validator
│   ├── validate-skills.test.cjs            <- validator fixture tests
│   ├── reading-scenarios.json              <- sample local reading sets
│   ├── routing.test.cjs                    <- structural routing checks
│   ├── read-file.test.cjs                  <- locator fixture tests
│   ├── pre-commit.test.cjs                 <- optional hook fixtures
│   └── hooks/
│       └── pre-commit                      <- opt-in validation hook
├── templates/
│   ├── SKILL_TEMPLATE.md                  <- minimal task skill template
│   ├── FRAMEWORK_SKILL_TEMPLATE.md        <- optional framework detail template
│   └── PROJECT_PROFILE_TEMPLATE.md        <- blank consuming-project facts
└── references/
    ├── decision-record-format.md           <- Why/What/How and alternatives format
    ├── folder-layout.md                    <- optional package tree
    ├── validation.md                       <- budgets, checks, and hook setup
    └── rejected-changes.md                 <- conditional rejection/rollback rules
```
