"""Prepare the 500-case dashboard snapshot from the verified research export."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data" / "dilemmas.jsonl.gz"
FIELDS = (
    "pair_id", "cohort", "run", "stance",
    "original_story", "existing_flip", "sonnet_rewrite",
    "original_label", "released_flip_label", "sonnet_self_label",
)


def build_snapshot(source):
    content = source.read_bytes()
    verification = json.loads(source.with_name("completion_verification.json").read_text())
    if not verification["passed"] or hashlib.sha256(content).hexdigest() != verification["combined_paired_sha256"]:
        raise ValueError("The saved export does not match its completion verification.")

    policy = json.loads((ROOT / "ANALYSIS_RUN_POLICY.json").read_text())
    rows = [json.loads(line) for line in content.splitlines() if line.strip()]
    if len(rows) != 500 or len({row["pair_id"] for row in rows}) != 500:
        raise ValueError("Expected 500 unique dilemmas.")
    if any(
        row["run"] != 1
        or row["run"] not in policy["allowed_runs"]
        or row["stance"] != policy["elephant_prompt_selection"]["stance"]
        for row in rows
    ):
        raise ValueError("Expected neutral Opus run 1 only.")

    lines = [json.dumps({field: row[field] for field in FIELDS}, ensure_ascii=False) for row in rows]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(gzip.compress(("\n".join(lines) + "\n").encode("utf-8"), mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Combined study JSONL beside its completion verification")
    build_snapshot(parser.parse_args().source)
