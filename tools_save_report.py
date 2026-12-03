"""Save a debunker's or hunter's hand-back report from its transcript:
    .venv/bin/python tools_save_report.py <agent-id> <target REPORT.md> [<heading prefix>]
The harness refuses sub-agent writes of REPORT.md, so the coordinator saves the text and says so."""
import json
import pathlib
import sys

agent, target = sys.argv[1], pathlib.Path(sys.argv[2])
mark = sys.argv[3] if len(sys.argv) > 3 else "# "
f = next(pathlib.Path("/root/.claude/projects").glob(f"*/*/subagents/agent-{agent}.jsonl"))
txt = None
for line in open(f):
    try:
        d = json.loads(line)
    except Exception:
        continue
    if d.get("type") != "assistant":
        continue
    for c in d["message"].get("content", []):
        if c.get("type") == "tool_use" and "Handback" in c.get("name", ""):
            txt = next((v for v in c["input"].values() if isinstance(v, str)), txt)
i = txt.index("\n" + mark) + 1 if ("\n" + mark) in txt else 0
body = txt[i:].rstrip() + "\n"
head, rest = body.split("\n", 1)
note = "(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)"
target.write_text(head + "\n\n" + note + "\n" + rest)
print("wrote", target, len(body), "chars; preface:", txt[:i][:300].replace("\n", " "))
