"""Turn lesson 2's lesson.js into the kit version, using the picks from rebuild-l02.md (show-all run for lines and packets).

Only the drawing choices change: node kinds, link styles, packet kinds. Text, steps and positions stay.
"""
import re
from pathlib import Path

p = Path(__file__).parent / "l02-kit" / "lesson.js"
s = p.read_text(encoding="utf-8")

KINDS = {  # node id -> kit component (chooser's pick; messages and retries are the nearest stand-ins)
    "program": "service", "agent": "agent", "model": "language-model",
    "roll": "tool", "name": "tool", "messages": "model-trace", "retries": "retry",
}
for node, kind in KINDS.items():
    s, n = re.subn(rf"(\b{node}: \{{ kind: )'[a-z]+'", rf"\1'{kind}'", s)
    assert n == 1, node
# kit drawings have a fixed size: drop the classic size fields of the lane and the tray
s = s.replace(", hx: 2.5, hy: 0.62, label: 'Messages of this run'", ", label: 'Messages of this run'")
s = s.replace(", cols: 1, rows: 1, h: 0.6, label: 'Retries'", ", label: 'Retries: 1'")
s = s.replace("theme: 'player'", "theme: 'kit'")

LINKS = {("program", "agent"): "call-and-reply", ("agent", "model"): "external-call",
         ("agent", "roll"): "call-and-reply", ("agent", "name"): "call-and-reply"}
for (a, b), style in LINKS.items():
    s, n = re.subn(rf"\{{ from: '{a}', to: '{b}'(, style: '[a-z]+')?", f"{{ from: '{a}', to: '{b}', style: '{style}'", s, count=1)
    assert n == 1, (a, b)

# packets by their kit names; the tool description and the model's tool call are requests (chooser's picks)
s = re.sub(r"kind: 'event'", "kind: 'request'", s)
s = re.sub(r"kind: 'req'", "kind: 'request'", s)
s = re.sub(r"kind: 'res'", "kind: 'response'", s)
s = re.sub(r"kind: 'error'", "kind: 'failure'", s)
# counts belong to the classic tray; the kit's retry drawing has none
s = re.sub(r"\n\s*counts: \{[^}]*\},", "", s)
p.write_text(s, encoding="utf-8", newline="\n")
print("lesson.js now uses the kit")
