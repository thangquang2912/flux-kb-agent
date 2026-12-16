# Rule: AI Quality Evaluation

> Part of: [`ai-service.md`](../ai-service.md)
> Applies to: `ai-services/app/**`, `ai-services/tests/ai/**`, prompts, and model configuration

---

## When evaluation is required

Run or extend the AI evaluation set whenever a change touches:

- a system, developer, or user prompt, or a prompt template file;
- the model, model version or alias, temperature, top-p, or token limits;
- chunking, embedding, retrieval, re-ranking, or context assembly;
- an output schema, structured-output contract, or tool definition;
- an agent loop, tool-selection policy, or retry behavior;
- the documents, index, or evaluation dataset that ground the answer.

A successful HTTP response is not evidence of answer quality. Unit tests prove
wiring and parsing; they do not prove that the model now answers correctly.

## Tool gate

Use the evaluation harness the service already configures. promptfoo, DeepEval,
Ragas, or a hosted evaluation service are candidates, not requirements. Adding
one requires approval under
[shared conventions](../../shared/conventions.md#dependency-additions).

When no harness exists, start with the tools already present: `pytest`, a JSONL
dataset, and recorded baseline scores. This fallback needs no new dependency and
still catches regressions.

## Dataset layout

Keep evaluation data separate from unit fixtures:

```
tests/ai/
├── datasets/
│   ├── basic.jsonl          <- representative user requests
│   ├── edge_cases.jsonl     <- empty, ambiguous, multilingual, long input
│   ├── retrieval.jsonl      <- queries with known relevant documents
│   ├── tool_use.jsonl       <- expected tool and arguments
│   └── safety.jsonl         <- injection, jailbreak, PII, abuse
├── evaluations/
│   ├── correctness/
│   ├── faithfulness/
│   ├── retrieval/
│   ├── tool_use/
│   ├── structured_output/
│   └── safety/
└── baselines/
    └── <model>__<prompt-version>.json
```

Each case records a stable `id`, the input, optional context or documents, the
expected behavior or scoring rubric, and tags. Keep cases small enough to review
in a diff. Do not commit secrets, private customer data, or full production
transcripts.

## Metrics by feature

| Feature | Evaluate |
|---|---|
| RAG answer | Faithfulness to retrieved context, answer relevance, citation presence, retrieval recall@k |
| Extraction / CSV mapping | Field-level accuracy, schema validity, row-drop rate, handling of malformed input |
| Classification | Precision, recall, and confusion on a labeled set; abstention behavior |
| Summarization | Rubric coverage, unsupported-claim rate, length limits |
| Agent | Tool selected, argument correctness, unnecessary tool calls, recovery after a tool error |
| Structured output | Schema validity rate, required fields, enum conformance, retry rate |
| Safety | Refusal correctness, prompt-injection resistance, PII leakage, tool abuse |

Do not assert exact prose. Assert schema validity, required facts, citations,
refusal behavior, and rubric outcomes.

## Evaluation rules

1. **Deterministic checks first.** Validate JSON schema, required fields, enum
   values, citation references, and refusal markers before any model-graded
   score. These are cheap and stable.
2. **Isolate the unit boundary.** Mock the LLM client in unit tests and replay
   recorded fixtures. Live model calls belong in evaluation runs, not in the
   normal unit suite.
3. **Pin what you compare.** Record model id, prompt version, dataset version,
   temperature, and judge identity with every baseline. An unpinned provider
   alias can change behavior without a code diff.
4. **Repeat nondeterministic checks.** Run each case more than once when the
   path samples, then report pass rate per case and per metric. A single passing
   sample is not a baseline.
5. **State thresholds explicitly.** Choose a threshold and minimum dataset size
   per metric, record the rationale, and fail the check when the aggregate drops
   below it. Do not silently lower a threshold to make a run pass.
6. **Compare against the baseline.** Report the previous score, the new score,
   the delta, and the number of cases that changed verdict. A quality regression
   beyond the recorded tolerance blocks delivery.
7. **Bound cost and latency.** Record token usage, cost, and latency per case
   when the provider reports them. Run a representative subset on each change
   and the full set on a scheduled or pre-release run.
8. **Separate failure classes.** Distinguish a quality regression from
   nondeterminism, provider drift, a retrieval-data change, a rate limit, and a
   harness bug. Re-run before declaring a regression when the cause is unclear.

## Judge guidance

When a model grades another model's output:

- use a pinned judge model and record it in the baseline metadata;
- use a written rubric with pass/fail criteria, not a vague "rate 1-10";
- calibrate the judge on a small human-labeled subset before trusting it;
- prefer deterministic scoring for anything that can be checked exactly;
- treat judge disagreement across repeats as uncertainty, not as a pass.

## Safety evaluation

Include adversarial cases for prompt injection through retrieved documents or
user input, attempts to reveal the system prompt or secrets, tool abuse, and
personal data leakage. A refusal is correct only when it is expected for that
case; blanket refusal is also a quality failure.

## Failure triage

| Symptom | Check first |
|---|---|
| Many cases regress together | Prompt, model, or dataset version changed; provider alias drift |
| Retrieval-dependent answers regress | Index, chunking, embedding model, or document set changed |
| Scores move between identical runs | Nondeterminism; increase repeats and compare distributions |
| Schema validity drops | Output contract, parser strictness, or model instruction changed |
| Tool calls regress | Tool descriptions, argument schema, or planner prompt changed |
| Only new cases fail | Dataset quality or an underspecified rubric |

## Delivery commands

Inspect the project configuration before running anything. When the service uses
the established Python tooling, a typical evaluation run is:

```bash
uv run pytest tests/ai -v
```

If the project uses a dedicated harness, run its documented command and report
the dataset, model, and baseline version. Never report an evaluation score
without saying which dataset and baseline produced it.

## Checklist

- [ ] The change triggers an evaluation run or an explicit reason why it cannot
- [ ] Cases come from a versioned dataset with stable ids and reviewable diffs
- [ ] Deterministic checks run before model-graded scoring
- [ ] Model, prompt, dataset, and judge versions are recorded with the baseline
- [ ] Thresholds and minimum dataset sizes are explicit and unchanged
- [ ] Nondeterministic paths report pass rate across repeats
- [ ] Cost and latency are recorded when the provider exposes them
- [ ] Safety cases cover injection, secret disclosure, and tool abuse where relevant
- [ ] The report states the delta against the previous baseline and any unrun checks

## Official references

- [Ragas documentation](https://docs.ragas.io/)
- [promptfoo documentation](https://www.promptfoo.dev/docs/)
- [DeepEval documentation](https://docs.confident-ai.com/)
