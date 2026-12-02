"""Add proposed answers and a tune/held split to cases-blind.json and cases-lessons.json.

Answers are my proposal from reading the catalogue; a person checks them (answers-for-review.md).
Split: alternate cases go to the held-out group, which is not looked at while tuning.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
A = {  # id: (answer, also, note)
    "b01": (["user"], [], ""), "b02": (["language-model"], [], ""),
    "b03": (["agent"], ["retry-loop"], "an agent loop; no separate 'agent loop' component"),
    "b04": (["vector-store"], ["knowledge-base"], ""), "b05": (["embedding-model"], [], ""),
    "b06": (["reranker"], [], ""), "b07": (["context-window"], [], "tricky"),
    "b08": (["model-provider", "service"], ["language-model"], "self-hosted model server; no 'model server' component"),
    "b09": (["question-set"], ["dataset"], ""), "b10": (["evaluator"], [], ""),
    "b11": (["service"], ["api-endpoint"], ""), "b12": (["relational-database"], [], ""),
    "b13": (["key-value-cache"], [], "tricky"), "b14": (["object-storage"], [], ""),
    "b15": (["stream"], ["topic"], "a Kafka topic is a kept ordered log, which this catalogue calls stream"),
    "b16": (["background-worker"], [], ""), "b17": (["dead-letter-queue"], [], ""),
    "b18": (["browser"], ["web-app"], ""), "b19": (["cdn"], [], ""), "b20": (["load-balancer"], [], ""),
    "b21": (["pod"], [], ""), "b22": (["trace"], [], ""), "b23": (["image-registry"], [], ""),
    "b24": (["runner"], [], ""), "b25": (["approval", "environment"], ["human-approval-step"], "a deploy waiting for a person; human-approval-step is the agent version"),
    "b26": (["secret-store"], [], ""), "b27": (["token"], [], ""), "b28": (["identity-provider"], [], ""),
    "b29": (["user-identity"], [], "tricky"), "b30": (["dashboard"], [], ""), "b31": (["alert"], [], ""),
    "b32": (["on-call-person"], [], ""), "b33": (["circuit-breaker"], [], ""), "b34": (["backup"], [], ""),
    "b35": (["audit-log"], [], ""),
    "b36": (["external-call", "call-and-reply"], [], ""), "b37": (["one-way-message"], [], ""),
    "b38": (["stream-flow"], [], ""), "b39": (["external-call"], [], ""),
    "b40": ([], [], "GAP: no 'depends on' connection in the catalogue"),
    "b41": (["one-way-message"], ["stream-flow"], "GAP-ish: no 'copy / replicate' connection"),
    "b42": (["call-and-reply"], [], ""), "b43": (["stream-flow"], ["one-way-message"], ""),
    "b44": (["stream-flow"], [], "tricky; GAP-ish: no 'replication' connection"),
    "b45": (["one-way-message"], [], ""),
    "b46": (["request"], [], ""), "b47": (["response"], [], ""), "b48": (["event"], [], ""),
    "b49": (["failure"], [], ""), "b50": (["request"], [], "tricky; no 'retried request' packet, retry is a component"),
}

for name in ("cases-blind.json", "cases-lessons.json"):
    p = HERE / name
    cs = json.loads(p.read_text(encoding="utf-8"))
    for n, c in enumerate(cs):
        if c["id"] in A:
            c["answer"], c["also"], c["note"] = A[c["id"]]
        c["split"] = "tune" if n % 2 == 0 else "held"
    p.write_text(json.dumps(cs, indent=1) + "\n", encoding="utf-8")
print("labelled")
