# Validation and optional hooks

Run from the skills package root:

```sh
node scripts/validate-skills.cjs --budget
node --test scripts/*.test.cjs react/scripts/wrap-pages.test.cjs
git diff --check
```

The budget report uses characters / 4, rounded up, not an actual tokenizer.
It counts each local file once for the representative tasks in
`scripts/reading-scenarios.json`. There is no size threshold or budget failure.
Missing files and external skill names are reported separately. Runtime/system
instructions, external skill contents, source code, tool output, and additional
task-specific references are excluded. These examples are not an exhaustive
dependency graph or a replacement for INDEX routing.

The validator checks standard ATX heading anchors (`#` headings), including
repeated-heading suffixes, and registered entry metadata. It preserves the
package's flat scalar frontmatter convention; it is not a general YAML or
Markdown parser. Templates and rule references are not registered skill entries.
`scripts/read-file.test.cjs` exercises the locator against temporary files;
permission failures are injected so results do not depend on the test user's
operating-system privileges. The test suite does not read the personal fallback
directory or change consuming-project configuration.

Routing tests verify that the sample paths still point to their framework
skills, supporting documents remain reachable, and approval/review boundaries
and verification commands remain present. They do not simulate AI decisions.
The [cleanup review](../governance/reading-cleanup-review.md) records the
before/after comparison and policy ownership.

## Optional pre-commit hook

The hook requires Node.js, Git, and a POSIX shell. It validates skills in the
working tree, then checks whitespace in the staged diff. It does not format,
stage, commit, or change configuration. It does not validate an isolated staged
snapshot: when partially staging skill changes, inspect the staged diff as well.
CI continues to validate the actual checked-out revision and run fixture tests.

To try it without installing it, run from the package root:

```sh
sh scripts/hooks/pre-commit
```

Installation is optional and is not performed by this cleanup. First inspect
your current hooks configuration and pre-commit hook:

```sh
git config --get core.hooksPath
git rev-parse --git-path hooks/pre-commit
```

An unset configuration key normally exits with status 1. If you already use
hooks, add a call to this script to your existing pre-commit workflow instead
of replacing its configuration. From a consuming repository root, that call is:

```sh
sh .agent-skills/scripts/hooks/pre-commit
```

For a standalone checkout of this package without an existing hooks setup,
enable it explicitly from the package root:

```sh
chmod +x scripts/hooks/pre-commit
git config --local core.hooksPath scripts/hooks
```

For a consuming repository, use `.agent-skills/scripts/hooks` as the hooks
directory and make its `pre-commit` file executable instead. To disable a
configuration you enabled this way, restore the previous `core.hooksPath`
value; if it was unset, use `git config --local --unset core.hooksPath`.

Git hooks can be bypassed and do not enforce the conversational approval gates.
The gates remain defined by [INDEX.md](../INDEX.md#change-control-workflow).
