# Rule: DevOps — Secrets, Identity & Supply Chain Security

> Part of: [`../devops.md`](../devops.md)
> Applies to: CI/CD configuration, secrets setup, security scanners, and cloud permissions

---

## Secret management & identity

- **Zero secrets in Git or container images**: Never commit secrets, passwords, or production keys. Reject commits containing API tokens.
- **Inject secrets at runtime**: Read config and credentials from the environment or a managed secret store (Vault, AWS Secrets Manager, GCP Secret Manager).
- **Use OpenID Connect (OIDC)**: Prefer OIDC federation to authenticate GitHub Actions to cloud providers. Never generate or store long-lived static cloud access keys.
- **Least-privilege CI tokens**: Explicitly scope `GITHUB_TOKEN` permissions in workflows to read-only by default:
  ```yaml
  permissions:
    contents: read
    id-token: write  # only when requesting OIDC tokens
  ```

---

## Security scans as quality gates

Run automated security scanners in early pipeline stages:

| Scan type | Purpose | Recommended tools |
|---|---|---|
| **Secret detection** | Prevent leaked credentials | Gitleaks, detect-secrets |
| **SAST** | Static code vulnerability analysis | CodeQL, SonarQube |
| **SCA (Dependencies)** | Known vulnerability detection in packages | Dependabot, Trivy, Snyk |
| **Container scanning** | OS and package vulnerabilities in images | Trivy, Grype |

---

## Checklist

- [ ] Zero static cloud access keys stored in repository secrets (OIDC preferred)
- [ ] Workflow default permissions follow the principle of least privilege
- [ ] Automated secret detection runs on all pull requests
- [ ] Dependency and container scanning block high/critical CVEs before production
- [ ] Secrets and tokens are masked and excluded from CI build logs
