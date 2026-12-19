"""Alternate two local commands; report raw wall time without declaring a winner."""

import argparse
import hashlib
import json
import shlex
import statistics
import subprocess
import tempfile
import time


def measure(command, timeout, compare_output):
    started = time.perf_counter_ns()
    if not compare_output:
        subprocess.run(command, stdout=subprocess.DEVNULL, check=True, timeout=timeout)
        return (time.perf_counter_ns() - started) / 1e6, None
    with tempfile.TemporaryFile() as output:
        started = time.perf_counter_ns()
        subprocess.run(command, stdout=output, check=True, timeout=timeout)
        elapsed = (time.perf_counter_ns() - started) / 1e6
        output.seek(0)
        digest = hashlib.sha256()
        for block in iter(lambda: output.read(65536), b""):
            digest.update(block)
        return elapsed, digest.digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True, help="Command and args, without a shell")
    parser.add_argument("--after", required=True, help="Command and args, without a shell")
    parser.add_argument("--pairs", type=int, default=7)
    parser.add_argument("--warmups", type=int, default=1, help="Unrecorded pairs")
    parser.add_argument("--timeout", type=float, default=60, help="Seconds per command")
    parser.add_argument("--same-output", action="store_true", help="Require identical stdout across all runs")
    args = parser.parse_args()
    if args.pairs < 2 or args.warmups < 0 or not (0 < args.timeout < float("inf")):
        parser.error("need at least two pairs, nonnegative warmups, and a positive finite timeout")
    try:
        commands = {"before": shlex.split(args.before), "after": shlex.split(args.after)}
        if not all(commands.values()):
            parser.error("both commands must be nonempty")
        rows = []
        expected = None
        for index in range(args.warmups + args.pairs):
            order = ["before", "after"] if index % 2 == 0 else ["after", "before"]
            samples = {}
            for side in order:
                elapsed, digest = measure(commands[side], args.timeout, args.same_output)
                if args.same_output:
                    if expected is not None and expected != digest:
                        parser.exit(1, "stdout differed; refusing a timing comparison\n")
                    expected = digest
                samples[side] = elapsed
            if index >= args.warmups:
                rows.append({"order": order, "before_ms": samples["before"], "after_ms": samples["after"]})
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"benchmark failed: {error}\n")
    print(json.dumps({
        "pairs": rows,
        "warmup_pairs": args.warmups,
        "stdout_checked": args.same_output,
        "before_median_ms": statistics.median(r["before_ms"] for r in rows),
        "after_median_ms": statistics.median(r["after_ms"] for r in rows),
        "paired_median_change_ms": statistics.median(r["after_ms"] - r["before_ms"] for r in rows),
    }, indent=2))


if __name__ == "__main__":
    main()
