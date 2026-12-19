# Diagnostic playbooks

Use only the section that matches the workload. Diagnose in a repeatable local or staging fixture with safe data; don't run load against production without authorization.

| Symptom | Measure together | First useful discriminator |
|---|---|---|
| Slow page or laggy interaction | Action-to-usable result, requests/bytes, main-thread tasks, renders/layout | Is the delay before data, during JS work, or between render and visible result? Replay the exact tap or keystroke in a release build. |
| Slow API or data job | End-to-end duration, wait vs execution, query/row counts, throughput and peak memory at useful load | Compare small and large data; inspect the query plan and serialization separately. Test warm and uncached cases. A flatter query count on ten rows doesn't establish that the largest page is fast. |
| Game stutter | Frame-time distribution, worst hitch windows, draw calls, asset load/decode and active resources | Replay the same route, viewpoint, inputs, quality, device and resolution. Capture under normal movement and at known transitions. Check CPU vs GPU pressure, not average FPS alone. A desktop or emulated run is not proof on target hardware. |
| Memory grows or crashes late | Peak, per-cycle settled samples, allocations and retained owners; GPU resources if relevant | Measure after warm-up, repeat the full enter/use/exit cycle, sample after the same idle point. A one-time rise that levels off differs from a rising floor. Confirm ownership with snapshots or counters; allocator RSS can stay high after release. |
| Slow AI workflow | Time to first useful output, completion time, model calls/tokens, tool waits, cost and output quality | Separate provider queue/time from repeated retrieval and serial tool work. Use a fixed task set and evidence-based quality checks. Don't claim a speedup from a cheaper model or less context unless the task still passes. |

## Worked decisions (illustrative, not measured results)

- **Search or paginated list:** If queries rise with displayed notes, trace the per-note lookup. Consolidate on the existing query path and compare the same result IDs/order, visibility, and pagination for a normal and larger collection. Pin the query count; report latency separately. Don't add a cache just to hide N+1.
- **Interactive 3D scene:** If a route hitches on the third entrance into a scene, first separate asset startup from leaked live resources. Replay entry/exit on the same build class and scene, inspect retained geometry, textures and listeners by owner, and compare normal walking-view screenshots as well as frame timings. If desktop is all you have, record desktop evidence and leave target-device performance unverified.
- **Cache trap:** If a change improves warm median but doubles peak memory or hurts a cold path users actually hit, don't call it a net win. Try keeping less data or removing the repeated work, then replay both cases. A tradeoff requires a budget and an explicit decision.

## Local command timing

Example after creating commands that run identical workloads on separate, prepared builds:

```sh
python3 /path/to/elegant-performance/scripts/paired-run.py \
  --before './baseline/run-fixture' --after './candidate/run-fixture' \
  --pairs 9 --warmups 2 --same-output
```

Use output comparison only for deterministic stdout; otherwise validate semantics with the project tests. The runner includes process startup and excludes its own output comparison. Its warmups do not reset OS caches, app state, or external stores. For a truly cold workflow, reset equivalent inputs via the fixture and keep the reset outside the measured interval if needed. Pair timing with workload-owned counters and resource measurements. Sample ranges are not significance tests.
