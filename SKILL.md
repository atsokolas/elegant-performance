---
name: elegant-performance
description: Use when asked to hunt for speedups, optimize memory or resource use, improve startup, latency, throughput or frame pacing, or investigate a performance regression. Also use when changing a known hot path. Do not turn unrelated edits into performance audits.
---

# Elegant Performance

The fastest work is work we don't do. Find the most expensive unnecessary thing the software does repeatedly, remove it, and prove the product is still the same. No particular project, framework, language, device, or companion skill is required. Follow the repository's own conventions and use its existing tools first.

## Run the loop, not a checklist

1. **Pick the path that costs the user.** Start from the reported symptom and repo evidence, not the easiest function to benchmark. For a broad hunt, trace a frequent interaction, an expensive workload, and a repeat-use path where state could accumulate. Choose the first by frequency × cost, tail pain, or hard limits. Keep the others ranked, not edited wholesale.
2. **Freeze the contract and capture before.** Write down the exact workflow, representative and large cases, observable behavior/quality, target device or runtime, and what would make the change worth keeping. Use a clean build of the current baseline and isolate candidate changes without resetting anyone's work. Record warm and cold separately, retain raw samples, and confirm a repeated baseline is stable enough to see the expected gain. If no benchmark exists, make the smallest repeatable fixture. If the target is inaccessible, label the proxy and leave the target claim open.
3. **Explain where the cost comes from.** Count the units of work before tuning: requests, queries, scanned rows, bytes, commits, allocations, draw calls, or model calls per user action. Connect the hottest stage to a trace or a scale test. State a prediction before editing: “At N items we do X extra work; removing it should move Y, and should not move Z.” If the data contradicts the hypothesis, profile again instead of stacking guesses.
4. **Remove work in this order.** Delete duplicate or unnecessary work; bound work to what's needed; fix the algorithm or data access; shorten lifetimes; then consider scheduling, parallelism or caching. Keep one canonical path and source of truth. Caches need a demonstrated repeat workload, an owner, a size bound, invalidation and a tested cold path. Parallelism needs an actual capacity gain, bounded in-flight work and cancellation; pushing a wait downstream isn't a fix.
5. **Change one cause, replay, and decide.** Keep workload, inputs, output contract, device and build mode matched. Interleave runs when practical. Guard against a gain at the expense of tail latency, peak memory, throughput, power, correctness, accessibility or art fidelity; choose the relevant guardrails, not every metric. Keep only changes with a repeatable, worthwhile gain. If timing is noisy, use an independently measured work count as evidence for the mechanism and leave the timing claim open. After a win, re-profile before choosing the next bottleneck. Stop when the target is met, the next gain is too small, or you hit a real blocker. Audit-only means no app edits.

## Choose the right evidence

Read [diagnostic playbooks](references/playbooks.md) for browser/UI, backend/data, game, memory and agent-pipeline cases. Prefer existing project benchmarks. If none exist and the workload is naturally a local command, [paired-run.py](scripts/paired-run.py) records interleaved wall-time samples for two commands; it is not a memory profiler, frame test or substitute for a real workload.

## Leave proof the next agent can rerun

- Pin the contract with existing correctness checks or a new behavior test. Prefer stable regression counters in ordinary CI (for example one database read per page, not 100, or no retained scene-owned objects after teardown). Timing gates need controlled runners and an explicitly chosen budget.
- Report: **what felt slow → measured cause → what work went away → before/after and verification → what would be next.** Include workload/device, sample count, units, where to rerun, and what wasn't proven. Distinguish a measured full-path gain, a measured component-only gain, a diagnostic finding with no patch, and an unverified hypothesis. No speedup claim for a different workload or degraded result.
