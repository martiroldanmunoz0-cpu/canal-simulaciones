"""Actualiza el estado de este vídeo y sus Shorts en data/videos.json.
    python3 panel.py <id|all> <estado> "<paso_actual>" [paso=true ...]
"""
import json, os, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, "data", "videos.json")
v = json.load(open(F)); now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
ids = [x["id"] for x in v if x["id"].startswith("04-401k-match")] if sys.argv[1] == "all" else [sys.argv[1]]
for x in v:
    if x["id"] in ids:
        x["estado"] = sys.argv[2]; x["paso_actual"] = sys.argv[3]; x["actualizado"] = now
        for kv in sys.argv[4:]:
            k, val = kv.split("="); x["pasos"][k] = val == "true"
json.dump(v, open(F, "w"), indent=1, ensure_ascii=False); open(F, "a").write("\n")
print("ok", ids)
