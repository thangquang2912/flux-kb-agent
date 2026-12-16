# Rejected changes and rollback

Read before responding to a rejected change or planning any rollback.
These requirements supplement the approval gates in [INDEX.md](../INDEX.md#change-control-workflow).

If the user rejects a proposed file edit, restate what was in that diff (the
post-change review report already has this) before asking how to proceed.

For a requested rollback, first identify the exact file paths, explain the
intended restoration, and wait for explicit confirmation of those paths.
After confirmation, use only a path-scoped, least-destructive operation for
the named tracked files; for example, `git restore -- <explicit-path>`.
Newly created files must be listed separately and must not be removed without
their own explicit path and confirmation. Never use repository-wide cleanup
or history-rewriting operations as a substitute for this review.
