#!/usr/bin/env python3
"""data/progress.json 다시 계산: 자료실에 등록된 문서(data/docs.json)의 쪽 중 AI 정리본(o==3) 비율.
쪽 데이터(data/pg)나 문서 목록이 바뀔 때마다 GitHub Actions가 자동 실행한다(.github/workflows/progress.yml)."""
import json, os, datetime, collections
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
docs = {d["id"]: d for d in json.load(open(os.path.join(R, "docs.json"), encoding="utf-8"))}
T, D = collections.Counter(), collections.Counter()
for f in json.load(open(os.path.join(R, "pg", "manifest.json"), encoding="utf-8"))["files"]:
    for e in json.load(open(os.path.join(R, "pg", f), encoding="utf-8")):
        d = docs.get(e["d"])
        if not d:
            continue  # 자료실 목록에 없는 문서는 앱에서 안 보이니 제외
        k = d.get("k") or "매뉴얼"
        T[k] += 1
        if e.get("o") == 3:
            D[k] += 1
order = ["도면", "에러집", "매뉴얼"]
cats = [{"k": k, "d": D[k], "t": T[k]} for k in order + sorted(set(T) - set(order)) if T[k]]
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y.%m.%d %H:%M")
out = {"at": now, "d": sum(D.values()), "t": sum(T.values()), "cats": cats}
p = os.path.join(R, "progress.json")
old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
if {k: v for k, v in old.items() if k != "at"} == {k: v for k, v in out.items() if k != "at"}:
    print("변화 없음", out["d"], "/", out["t"]); raise SystemExit
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("갱신", out)
