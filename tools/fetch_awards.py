#!/usr/bin/env python3
# SumoScope awards builder (Python standard library only)
# Adds an "awards" block to every wrestler in site/data/rikishi_all.json:
#   yusho    : [{bashoId, division}]   -- from /api/basho/:bashoId (yusho[])
#   sansho   : [{bashoId, prize}]      -- from /api/basho/:bashoId (specialPrizes[])
#   kinboshi : [{bashoId, oppId, opp}] -- derived from /rikishi/:id/matches
#              (a Maegashira beating a Yokozuna in a regular Makuuchi bout,
#               day <= 15, fusen wins excluded)
# Coverage: every basho from 199301 (the earliest debut among the active
# wrestlers is 199303) through 202611. Requests are serial with a short
# interval; up to 4 retries per request (same policy as fetch_data.py).
# The merged result is also kept in awards.json (project root) so that a
# later full run of fetch_data.py can re-merge it (fetch_data.py does so
# automatically when awards.json exists).
import json
import os
import sys
import time
import urllib.request

BASE = "https://www.sumo-api.com/api"
ROOT = os.path.dirname(os.path.abspath(__file__))
# SUMO_OUT_DIR redirects the data directory (GitHub Actions layout:
# data/ at the repository root); the default is unchanged.
OUT = os.environ.get("SUMO_OUT_DIR") or os.path.join(ROOT, "site", "data")
INTERVAL = 0.25
FIRST_BASHO = "199301"
LAST_BASHO = os.environ.get("SUMO_LAST_BASHO") or "202611"
MONTHS = (1, 3, 5, 7, 9, 11)


def get(path, retries=4):
    # Retry policy matches fetch_data.py, including the 120-second
    # pause and final round: this run is even longer, and one stalled
    # request must not kill it (see fetch_data.py's note).
    url = BASE + path
    last_exc = None
    for round_ in range(2):
        if round_:
            print(f"  long pause (120s) before final retry round for {path}",
                  file=sys.stderr)
            time.sleep(120)
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "SumoScope-build/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = json.load(r)
                time.sleep(INTERVAL)
                return data
            except Exception as e:
                last_exc = e
                if attempt == retries:
                    break
                print(f"  retry {attempt+1} for {path}: {e}", file=sys.stderr)
                time.sleep(1.0 * (attempt + 1))
    raise last_exc


def shikona_short(jp):
    if not jp:
        return ""
    s = jp.split("　")[0].split(" ")[0]
    s = s.split("(")[0].split("（")[0]
    return s.strip()


def basho_ids():
    out = []
    y, m = int(FIRST_BASHO[:4]), int(FIRST_BASHO[4:])
    while True:
        bid = f"{y}{m:02d}"
        out.append(bid)
        if bid == LAST_BASHO:
            return out
        m = MONTHS[(MONTHS.index(m) + 1) % len(MONTHS)]
        if m == 1:
            y += 1


def load_docs():
    """All rikishi docs as one {id-string: doc} dict (rikishi_all.json)."""
    with open(os.path.join(OUT, "rikishi_all.json"), encoding="utf-8") as f:
        return json.load(f)


def save_docs(docs):
    with open(os.path.join(OUT, "rikishi_all.json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, separators=(",", ":"))


def main():
    # ---- load active wrestlers ----
    docs = load_docs()
    active_ids = {int(k) for k in docs}
    name_jp = {}
    for k, d in docs.items():
        name_jp[int(k)] = shikona_short(d["profile"].get("shikonaJp"))
    print(f"active wrestlers: {len(active_ids)}")

    awards = {rid: {"yusho": [], "sansho": [], "kinboshi": []} for rid in active_ids}

    # ---- yusho + sansho from basho endpoints ----
    fetched = skipped = 0
    for bid in basho_ids():
        try:
            b = get(f"/basho/{bid}")
        except Exception as e:
            print(f"  basho {bid}: fetch failed ({e}), skipped")
            skipped += 1
            continue
        fetched += 1
        for y in b.get("yusho") or []:
            rid = y.get("rikishiId")
            if rid in awards:
                awards[rid]["yusho"].append({"bashoId": bid, "division": y.get("type")})
        for s in b.get("specialPrizes") or []:
            rid = s.get("rikishiId")
            if rid in awards:
                awards[rid]["sansho"].append({"bashoId": bid, "prize": s.get("type")})
        if fetched % 50 == 0:
            print(f"  basho progress: {fetched}")
    print(f"basho fetched: {fetched}, skipped: {skipped}")

    # ---- kinboshi from matches (wrestlers with Makuuchi experience) ----
    cand = [rid for rid in sorted(active_ids)
            if (docs[str(rid)]["stats"].get("bashoByDivision") or {}).get("Makuuchi", 0) > 0]
    print(f"kinboshi candidates (Makuuchi experience): {len(cand)}")
    opp_ids = set()
    raw_kin = {}
    for n, rid in enumerate(cand, 1):
        mdata = get(f"/rikishi/{rid}/matches")
        hits = []
        for m in mdata.get("records") or []:
            if m.get("division") != "Makuuchi" or (m.get("day") or 99) > 15:
                continue
            if m.get("winnerId") != rid or m.get("kimarite") == "fusen":
                continue
            is_east = m.get("eastId") == rid
            my_rank = m.get("eastRank") if is_east else m.get("westRank")
            op_rank = m.get("westRank") if is_east else m.get("eastRank")
            if not my_rank or not op_rank:
                continue
            if my_rank.startswith("Maegashira") and op_rank.startswith("Yokozuna"):
                oid = m.get("westId") if is_east else m.get("eastId")
                hits.append({"bashoId": m.get("bashoId"), "oppId": oid,
                             "oppEn": m.get("westShikona") if is_east else m.get("eastShikona")})
                opp_ids.add(oid)
        if hits:
            raw_kin[rid] = hits
        if n % 50 == 0:
            print(f"  matches progress: {n}/{len(cand)}")
    # Japanese names for (mostly retired) yokozuna opponents
    for oid in sorted(opp_ids):
        if oid not in name_jp:
            prof = get(f"/rikishi/{oid}")
            name_jp[oid] = shikona_short(prof.get("shikonaJp")) or prof.get("shikonaEn") or ""
    for rid, hits in raw_kin.items():
        seen = set()
        for h in sorted(hits, key=lambda x: x["bashoId"]):
            key = (h["bashoId"], h["oppId"])
            if key in seen:
                continue
            seen.add(key)
            awards[rid]["kinboshi"].append({
                "bashoId": h["bashoId"], "oppId": h["oppId"],
                "opp": name_jp.get(h["oppId"]) or h["oppEn"] or "",
            })
    print(f"kinboshi: {sum(len(v['kinboshi']) for v in awards.values())} bouts, "
          f"{sum(1 for v in awards.values() if v['kinboshi'])} wrestlers")

    # ---- cross-checks against the stats endpoint aggregates ----
    mism_y = mism_s = 0
    for rid, a in awards.items():
        st = docs[str(rid)]["stats"]
        by_div = {}
        for y in a["yusho"]:
            by_div[y["division"]] = by_div.get(y["division"], 0) + 1
        if by_div != (st.get("yushoByDivision") or {}):
            mism_y += 1
            if mism_y <= 5:
                print(f"  XCHECK yusho id={rid}: found {by_div} vs stats {st.get('yushoByDivision')}")
        cnt = {}
        for s in a["sansho"]:
            cnt[s["prize"]] = cnt.get(s["prize"], 0) + 1
        exp = {k: v for k, v in (st.get("sansho") or {}).items() if v}
        if cnt != exp:
            mism_s += 1
            if mism_s <= 5:
                print(f"  XCHECK sansho id={rid}: found {cnt} vs stats {exp}")
    print(f"XCHECK yusho mismatches: {mism_y}, sansho mismatches: {mism_s}")

    # ---- save awards.json (for fetch_data.py re-merge) + merge into docs ----
    slim = {str(rid): a for rid, a in awards.items()
            if a["yusho"] or a["sansho"] or a["kinboshi"]}
    with open(os.path.join(ROOT, "awards.json"), "w", encoding="utf-8") as f:
        json.dump(slim, f, ensure_ascii=False, separators=(",", ":"))
    n_with = 0
    for rid_s, d in docs.items():
        a = awards[int(rid_s)]
        if a["yusho"] or a["sansho"] or a["kinboshi"]:
            d["awards"] = a
            n_with += 1
        else:
            d.pop("awards", None)
    save_docs(docs)
    print(f"awards merged: {n_with}/{len(docs)} wrestlers have at least one honour")
    print(f"totals: yusho {sum(len(v['yusho']) for v in awards.values())}, "
          f"sansho {sum(len(v['sansho']) for v in awards.values())}, "
          f"kinboshi {sum(len(v['kinboshi']) for v in awards.values())}")


if __name__ == "__main__":
    main()
