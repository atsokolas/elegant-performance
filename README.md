# Elegant Performance

An agent skill for finding and fixing performance problems without making the code harder to maintain.

The loop: **measure a real workload, identify the limiting step, remove unnecessary work, then replay the same workload.** Keep changes only when the improvement is repeatable and the result still meets its correctness and quality requirements.

## Install for Codex

Clone this repository into your skills directory:

```sh
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
git clone https://github.com/atsokolas/elegant-performance.git "$skills_dir/elegant-performance"
```

Then invoke it as `$elegant-performance`. For example:

> Use $elegant-performance to investigate why a job's memory grows after repeated runs. Show the cause, the smallest fix, and how to reproduce the before-and-after measurements.

- [Skill instructions](SKILL.md)
- [Diagnostic playbooks](references/playbooks.md) for UI, backend, games, memory, and agent workloads
- [Optional paired benchmark runner](scripts/paired-run.py) for local commands (Python 3, standard library only)
