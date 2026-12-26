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


def retry_after(error):
    """429の応答が指定する待ち時間（秒）。読めなければ60秒、長くても300秒。"""
    value = (error.headers.get("Retry-After") or "").strip() if error.headers else ""
    return min(int(value), 300) if value.isdigit() else 60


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
                code = getattr(e, "code", None)
                if code == 404:
                    raise
                if attempt == retries:
                    break
                print(f"  retry {attempt+1} for {path}: {e}", file=sys.stderr)
                time.sleep(retry_after(e) if code == 429 else 1.0 * (attempt + 1))
    raise last_exc


def shikona_short(jp):
    if not jp:
        return ""
    s = jp.split("　")[0].split(" ")[0]
    s = s.split("(")[0].split("（")[0]
    return s.strip()


# Japanese shikona for kinboshi opponents (retired yokozuna) whose
# profile carries no shikonaJp, so the name would otherwise be
# stored in roman (Hakuho Sho, Kakuryu Rikisaburo, ...). Same table
# as tools/fetch_data.py OPP_JP / assets/common.js OPP_JP; keep in
# sync. Keyed by (rikishi id, roman shikona at the time).
OPP_JP = {
    (1, "Sato"): "佐藤", (1, "Takakeisho"): "貴景勝", (18, "Azumaryu"): "東龍",
    (27, "Daiki"): "大輝", (27, "Hokutofuji"): "北勝富士", (32, "Mitoryu"): "水戸龍",
    (45, "Terunofuji"): "照ノ富士", (60, "Iwasaki"): "岩崎", (64, "Daiamami"): "大奄美",
    (67, "Terutsuyoshi"): "照強", (92, "Arauma"): "荒馬", (104, "Hamamachi"): "濱町",
    (105, "Chiyoarashi"): "千代嵐", (106, "Yago"): "矢後", (109, "Akiseyama"): "明瀬山",
    (133, "Tochikamiyama"): "栃神山", (134, "Shiba"): "芝", (189, "Oki"): "王輝",
    (192, "Suguro"): "勝呂", (198, "Asabenkei"): "朝弁慶", (199, "Kotokenryu"): "琴挙龍",
    (295, "Matsuda"): "満津田", (306, "Tatsuosho"): "立王尚", (347, "Murata"): "村田",
    (377, "Kyokutaisei"): "旭大星", (427, "Chiyotaiko"): "千代大光", (560, "Sakurai"): "桜井",
    (571, "Kenho"): "謙豊", (650, "Hokutoo"): "北勝旺", (664, "Hokutokawa"): "北勝川",
    (667, "Ikegawa"): "池川", (669, "Sakigake"): "魁", (672, "Kyokushuho"): "旭秀鵬",
    (674, "Kaisei"): "魁聖", (706, "Fukamiyama"): "深海山", (3077, "Nankairiki"): "南海力",
    (3081, "Hakuho Sho"): "白鵬", (3084, "Nogami"): "野上", (3113, "Kihonoumi"): "希帆ノ海",
    (3140, "Toyohibiki"): "豊響", (3143, "Yutakanami"): "豊浪", (3144, "Hisanotora"): "久之虎",
    (3155, "Tsuyukusa"): "露草", (3158, "Kotoyuki"): "琴勇輝", (3175, "Masunoyama"): "舛ノ山",
    (3177, "Toshonishiki"): "東照錦", (3181, "Kakuryu Rikisaburo"): "鶴竜", (3188, "Kyokuyuko"): "旭勇幸",
    (3192, "Kurahashi"): "倉橋", (3252, "Homarefuji"): "誉富士", (3255, "Takanoiwa"): "貴ノ岩",
    (3257, "Kotourasaki"): "琴浦崎", (3259, "Daishoko"): "大翔虎", (3281, "Tochihiryu"): "栃飛龍",
    (3285, "Kisenosato Yutaka"): "稀勢の里", (3297, "Shingaku"): "神嶽", (3305, "Aokishin"): "碧己真",
    (3363, "Harumafuji Kohei"): "日馬富士", (3365, "Sotairyu"): "双大竜", (3390, "Kotoninsei"): "琴仁成",
    (3724, "Oga"): "皇牙", (3849, "Shiga"): "志賀", (3882, "Kotoyutaka"): "琴禮",
    (3888, "Fujimoto"): "藤本", (3892, "Akiyama"): "秋山", (3904, "Hokutowaka"): "北勝若",
    (3965, "Hagurokuni"): "羽黒國", (4233, "Naoe"): "直江", (4537, "Daishoyu"): "大翔勇",
    (5116, "Hasegawa"): "長谷川", (5224, "Narayama"): "平城山"
}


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
            # 404（データの無い場所）だけは飛ばす。通信エラーで飛ばすと、
            # その場所の優勝・三賞が消えたまま保存される。
            if getattr(e, "code", None) != 404:
                raise
            print(f"  basho {bid}: not found, skipped")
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
    # Japanese names for (mostly retired) yokozuna opponents.
    # The historical table comes first: profiles of yokozuna who
    # retired before the API recorded kanji shikona have no
    # shikonaJp, and the bout record's roman name includes the
    # given name ("Hakuho Sho"), which must not be stored as-is.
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
                "opp": OPP_JP.get((h["oppId"], h["oppEn"]))
                       or name_jp.get(h["oppId"]) or h["oppEn"] or "",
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
