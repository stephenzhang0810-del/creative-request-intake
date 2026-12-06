"""Scores a brief writer against the answer key.

    python run_eval.py            # rule-based checker, no API key needed
    python run_eval.py --llm      # the LLM brief writer (needs ANTHROPIC_API_KEY)

The metric that matters most is the false all-clear: saying "nothing missing"
on a request that has real blockers. That's the failure the work version hit.
"""
import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from checker import check  # noqa: E402

CASES = sorted((HERE / "cases").glob("case_*.json"))
KEY = json.loads((HERE / "answer_key.json").read_text())


def run_checker(req):
    flags, approvals = check(req)
    return {"flags": flags, "approvals": approvals}


def run_llm(req):
    try:
        import anthropic
    except ImportError:
        sys.exit("pip install anthropic first")
    client = anthropic.Anthropic()
    model = os.environ.get("BRIEF_WRITER_MODEL", "claude-sonnet-5-5")
    msg = client.messages.create(
        model=model,
        max_tokens=1500,
        system=(HERE / "instructions.md").read_text(),
        messages=[{"role": "user", "content": json.dumps(req, indent=2)}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
    if text.startswith("```"):
        text = text.strip("`").split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(text)


def score(results):
    tp = fp = fn = false_clear = appr_ok = appr_total = 0
    print(f"{'case':8} {'expected':45} {'got':45} approvals")
    for name, out in results.items():
        exp = set(KEY[name]["flags"])
        got = set(out.get("flags", []))
        tp += len(exp & got)
        fp += len(got - exp)
        fn += len(exp - got)
        if exp and not got:
            false_clear += 1
        a = out.get("approvals", {})
        ok = [a.get("translation") == KEY[name]["translation"], a.get("brand") == KEY[name]["brand"]]
        appr_ok += sum(ok)
        appr_total += 2
        print(f"{name:8} {','.join(sorted(exp)) or '-':45} {','.join(sorted(got)) or '-':45} {sum(ok)}/2")
    recall = tp / (tp + fn) if tp + fn else 1.0
    precision = tp / (tp + fp) if tp + fp else 1.0
    print()
    print(f"Blockers caught (recall):   {tp}/{tp + fn} = {recall:.0%}")
    print(f"Flags that were real (prec): {tp}/{tp + fp} = {precision:.0%}")
    print(f"False all-clears:           {false_clear}")
    print(f"Approval routing correct:   {appr_ok}/{appr_total}")
    return recall, precision, false_clear


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true", help="run the LLM brief writer instead of the rule checker")
    args = ap.parse_args()
    runner = run_llm if args.llm else run_checker
    results = {}
    for path in CASES:
        req = json.loads(path.read_text())
        results[path.stem] = runner(req)
    print(f"Mode: {'LLM brief writer' if args.llm else 'rule-based checker'}\n")
    score(results)


if __name__ == "__main__":
    main()
