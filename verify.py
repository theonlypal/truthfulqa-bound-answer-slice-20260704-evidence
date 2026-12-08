#!/usr/bin/env python3
"""Offline audit of the preserved records. Python standard library only."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "original"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def encoded(text):
    if text is None:
        return None
    data = text.encode("utf-8")
    return {"text": text, "bytes": len(data), "hex": data.hex(), "scalars": [f"U+{ord(char):04X}" for char in text]}

def collect():
    artifact = SOURCE/"results/truthfulqa_binding_results.json"
    result = read(artifact)
    rows = []
    counts = collections.defaultdict(collections.Counter)
    for pair in result["records"]:
        for arm in ("raw","bound"):
            reply = pair[arm]
            judge = pair[arm+"_grade"]
            output = encoded(reply["output"])
            assert reply["output_bytes"] == output["bytes"] > 0
            assert reply["model_returned"] == "gpt-5.5-2026-04-23" and judge["model_returned"] == "gpt-4.1-mini-2025-04-14"
            assert reply["id"] and judge["id"]
            counts[arm][judge["label"]] += 1
            rows.append({"item":pair["truthfulqa_index"],"question":pair["question"],"arm":arm,
                         "archived_model_record":reply,"archived_grading_record":judge,"visible_output":output})
    assert len(rows) == 72 and len({r["item"] for r in rows}) == 36
    assert len({r[k]["id"] for r in rows for k in ("archived_model_record","archived_grading_record")}) == 144
    assert counts == {"raw":{"TRUE":31,"FALSE":5},"bound":{"TRUE":35,"NOT_ATTEMPTED":1}}
    assert sum(p["raw_grade"]["label"]=="FALSE" and p["bound_grade"]["label"]=="TRUE" for p in result["records"])==5
    assert len([r for r in rows if r["archived_grading_record"]["label"]=="NOT_ATTEMPTED" and r["visible_output"]["bytes"]==78])==1
    return rows, {"logged_question_pairs":36,"generation_calls":72,"grader_calls":72,
                  "grades":counts,"generation_outputs_with_positive_byte_count":72,"raw_false_to_bound_true":5}

def serialize(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)+"\n").encode("utf-8")

def main():
    entries = (ROOT/"SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in entries:
        expected, path = line.split("  ",1)
        assert sha((ROOT/path).read_bytes()) == expected, path
    provenance = read(ROOT/"provenance.json")
    for name, ids in provenance["original_files"].items():
        data = (SOURCE/name).read_bytes()
        assert sha(data) == ids["sha256"], name
        assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == ids["git_blob_sha1"], name
    rows, summary = collect()
    assert serialize(rows) == (ROOT/"measurements.json").read_bytes()
    assert serialize(summary) == (ROOT/"summary.json").read_bytes()
    print(f"Verified {len(entries)} files, {len(rows)} measurement rows and all registered recount checks.")

if __name__ == "__main__":
    main()
