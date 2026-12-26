#!/usr/bin/env python3
# SumoScope data fetcher (Python standard library only)
# Fetches real data from Sumo-API and writes JSON under site/data/.
# Requests are serial with a short interval; up to 4 retries per request.
#
# Coverage:
# - banzuke (current + previous basho, all 6 divisions)
# - hoshitori for ALL 6 divisions, pooled from every division's torikumi
#   feed (cross-division bouts are filed under one feed). Makuuchi/Juryo
#   wrestle every day, so a day without a bout is an absence ("a").
#   Lower divisions wrestle only 7 bouts in 15 days, so a day without a
#   bout is an empty cell ("n"); a wrestler with no bouts at all whose
#   banzuke record is entirely "absent" is absent all basho ("a").
#   Every division is cross-checked against the banzuke record[] arrays.
# - rikishi pages for EVERY wrestler on the banzuke (all divisions):
#   profile + career stats + matches (rank history / per-basho / kimarite).
# --light (mid-basho, every 10 minutes from the morning bouts, 09:10
# JST, through 18:10): today's torikumi + tomorrow's torikumi (once
# filed) + current banzuke only (~22 requests), reusing the
# hoshitori on disk for earlier days; rikishi pages are untouched.
# If an earlier day is missing from the hoshitori on disk (the last
# update of the previous day never landed), the light run falls back
# to the hoshitori-only rebuild instead of marking those bouts as
# absences. And day 15 only becomes "finished" once the yusho and
# special prizes are in the basho meta, so the top page never shows
# an empty results card while the awards lag behind the last bout.
import datetime
import json
import os
import re
import sys
import time
import urllib.request
import urllib.error

BASE = "https://www.sumo-api.com/api"
BASHO = "202611"
PREV_BASHO = "202609"
# Output directory. Default is unchanged (site/data next to this
# script); SUMO_OUT_DIR redirects it, which the GitHub Actions layout
# (data/ at the repository root, scripts under tools/) relies on.
OUT = os.environ.get("SUMO_OUT_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "site", "data")

# --- target basho selection -------------------------------------------------
# The constants above stay the default. Two opt-in overrides exist for
# unattended runs (GitHub Actions); with neither set, behaviour is
# exactly what it has always been:
#   SUMO_BASHO / SUMO_PREV_BASHO : pin the target basho explicitly
#                                  (PREV defaults to the basho before
#                                  the pinned one).
#   SUMO_AUTO_BASHO=1            : probe the API for the newest basho
#                                  whose banzuke is already published
#                                  and target that one.
BASHO_MONTHS = (1, 3, 5, 7, 9, 11)


def _basho_step(year, month, delta):
    idx = year * len(BASHO_MONTHS) + BASHO_MONTHS.index(month) + delta
    return idx // len(BASHO_MONTHS), BASHO_MONTHS[idx % len(BASHO_MONTHS)]


def _basho_prev_id(bid):
    y, m = _basho_step(int(bid[:4]), int(bid[4:]), -1)
    return f"{y}{m:02d}"


def _probe_banzuke(bid):
    """True when the API already serves a non-empty banzuke for bid.

    A basho whose banzuke is not out yet still returns HTTP 200, with
    east/west = null (verified against the real API for 202701/202703
    on 2026-12-07), so presence must be judged by content, not status.
    """
    # 通信エラーや429は「未発表」と区別する。握りつぶすと1つ古い場所を
    # 対象にしてしまうので、再試行しても駄目なら更新を失敗させる。
    try:
        data = get(f"/basho/{bid}/banzuke/makuuchi")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    return bool(data.get("east") or data.get("west"))


def detect_latest_basho(today=None):
    """Newest basho id whose banzuke is already published.

    The banzuke for the next basho appears weeks before that basho
    starts (the 202701 banzuke is announced on 2026-12-21), so the
    scan starts one basho ahead of the calendar and walks back.
    """
    today = today or datetime.date.today()
    future = [m for m in BASHO_MONTHS if m >= today.month]
    if future:
        cy, cm = today.year, future[0]
    else:
        cy, cm = today.year + 1, BASHO_MONTHS[0]
    y, m = _basho_step(cy, cm, +1)
    for _ in range(14):
        bid = f"{y}{m:02d}"
        if _probe_banzuke(bid):
            return bid
        y, m = _basho_step(y, m, -1)
    raise RuntimeError("no basho with a published banzuke found")


def detect_prev_basho(bid):
    """The basho right before bid that also has a published banzuke."""
    y, m = int(bid[:4]), int(bid[4:])
    for _ in range(6):
        y, m = _basho_step(y, m, -1)
        cand = f"{y}{m:02d}"
        if _probe_banzuke(cand):
            return cand
    raise RuntimeError(f"no previous basho found before {bid}")


def resolve_targets():
    """Apply the opt-in basho overrides above to the module globals.

    Called at the top of main() / hoshitori_only(). With no relevant
    environment variables set, the constants are used untouched.
    """
    global BASHO, PREV_BASHO
    pinned = os.environ.get("SUMO_BASHO")
    if pinned:
        BASHO = pinned
        PREV_BASHO = os.environ.get("SUMO_PREV_BASHO") or _basho_prev_id(pinned)
    elif os.environ.get("SUMO_AUTO_BASHO"):
        BASHO = detect_latest_basho()
        PREV_BASHO = detect_prev_basho(BASHO)
        current = str((_load_json("basho.json") or {}).get("date") or "")
        if re.fullmatch(r"\d{6}", current) and BASHO < current:
            raise RuntimeError(
                f"detected basho {BASHO} is older than the data on disk "
                f"({current}); keeping the existing data")
        print(f"auto-detected basho: {BASHO} (previous: {PREV_BASHO})")
DIVISIONS = ["makuuchi", "juryo", "makushita", "sandanme", "jonidan", "jonokuchi"]
DAILY_DIVISIONS = ("makuuchi", "juryo")  # wrestle all 15 days
INTERVAL = 0.25

def retry_after(error):
    """429の応答が指定する待ち時間（秒）。読めなければ60秒、長くても300秒。"""
    value = (error.headers.get("Retry-After") or "").strip() if error.headers else ""
    return min(int(value), 300) if value.isdigit() else 60


def get(path, retries=4):
    # Retry policy, hardened for unattended (GitHub Actions) runs.
    # A full run makes ~1,900 requests, and local mock runs on
    # 2026-12-07 twice died ~30 minutes in when ONE request hit a
    # multi-minute stall: run 1 lost a /stats request on all 3
    # attempts, run 2 lost /rikishi/9087 on all 5 attempts (the
    # endpoint answered in 1.2s when probed afterwards, so the stall
    # is transient and sits somewhere on the API/network path after
    # sustained requesting). So: one round of retries with growing
    # backoff, then -- if the round is exhausted -- a 120-second pause
    # and one final round, so a stall of several minutes still does
    # not kill the run. Success-path behaviour (interval, payload) is
    # unchanged; a genuinely dead endpoint still raises after both
    # rounds, which fails the run without committing anything.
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


def save(name, obj):
    p = os.path.join(OUT, name)
    # 一時ファイルに書いてから置き換える（途中で止まっても壊れない）
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(p + ".tmp", p)
    print("saved", name)


def build_dataset_js():
    """Bundle every saved JSON into data/dataset.js (window.SUMO_DATA).

    Mirrors MLBScopeJAPAN's two-tier loading: pages normally fetch the
    .json files, but when opened via file:// (unzipped preview) fetch
    fails and common.js falls back to this single script file, which
    must carry exactly the same data.
    """
    def load(name):
        with open(os.path.join(OUT, name), encoding="utf-8") as f:
            return json.load(f)

    rikishi = load("rikishi_all.json")
    torikumi = None
    if os.path.exists(os.path.join(OUT, "torikumi.json")):
        torikumi = load("torikumi.json")
    data = {
        "basho": load("basho.json"),
        "banzuke": load("banzuke.json"),
        "race": load("race.json"),
        "hoshitori": load("hoshitori.json"),
        "rikishi": rikishi,
        "torikumi": torikumi,
    }
    p = os.path.join(OUT, "dataset.js")
    with open(p, "w", encoding="utf-8") as f:
        f.write("window.SUMO_DATA = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"saved dataset.js ({len(rikishi)} rikishi)")


SITE_BASE = "https://daigorou-addon.github.io/sumo-scope"


def build_sitemap():
    """Write site/sitemap.xml (site root, next to the HTML pages).

    The 4 static pages plus one rikishi.html?id=<id> URL per wrestler
    in data/rikishi_all.json, in numeric id order. Regenerated on every
    fetch run so the listed lineup always matches the current banzuke
    (wrestlers join/retire between basho; a hand-made sitemap would go
    stale). Format matches the sitemap first shipped with the site:
    XML declaration + urlset, one <url><loc> line per URL, loc only.
    """
    with open(os.path.join(OUT, "rikishi_all.json"), encoding="utf-8") as f:
        ids = sorted(int(k) for k in json.load(f))
    urls = [
        SITE_BASE + "/",
        SITE_BASE + "/banzuke.html",
        SITE_BASE + "/terms.html",
        SITE_BASE + "/privacy.html",
    ]
    urls += [f"{SITE_BASE}/rikishi.html?id={rid}" for rid in ids]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    lines += [f"  <url><loc>{u}</loc></url>" for u in urls]
    lines.append("</urlset>")
    p = os.path.join(os.path.dirname(OUT), "sitemap.xml")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"saved sitemap.xml ({len(urls)} urls)")


def fetch_torikumi_day(day):
    """One day's bouts in ALL 6 divisions from the API, converted to
    the slim torikumi.json shape: {eastId, westId, winnerId, kimarite}.

    The URL path takes the lowercase division key (makuuchi, juryo,
    makushita, sandanme, jonidan, jonokuchi -- the same keys used in
    the saved JSON); the response's own "division" field is the
    capitalised form ("Makuuchi" etc.). Verified against the real API
    for all 6 divisions (202611 day 8: 21/13/30/39/47/7 bouts).
    All divisions are fetched, not just makuuchi+juryo, because the
    banzuke page pre-fills the upcoming opponent into the unified
    table for every division.

    Verified against the real API (202611 day 8): each match carries
    id / bashoId / division / day / matchNo / eastId / eastShikona /
    eastRank / westId / westShikona / westRank / kimarite (romaji key,
    e.g. "oshidashi") / winnerId / winnerEn / winnerJp. The API order
    (matchNo ascending) is the actual bout order -- lowest ranks first,
    the musubi (final bout) last -- so it is kept as the display order.
    A day whose bouts are not filed yet returns an empty list.
    winnerId is an int for decided bouts and null while undecided;
    kimarite is the winner's technique key ("" while undecided). The
    UI translates the key to Japanese via its KIMARITE_JP dictionary,
    so the key is passed through unchanged.
    """
    divisions = {}
    for div in DIVISIONS:
        t = get(f"/basho/{BASHO}/torikumi/{div}/{day}")
        matches = t.get("torikumi") or []
        out = []
        for m in sorted(matches, key=lambda x: x.get("matchNo") or 0):
            wid = m.get("winnerId")
            out.append({
                "eastId": m.get("eastId"),
                "westId": m.get("westId"),
                "winnerId": wid if wid else None,
                "kimarite": m.get("kimarite") or None,
            })
        divisions[div] = out
    return divisions


def torikumi_payload(day, divisions, next_day=None, next_divisions=None,
                     prev_day=None, prev_divisions=None):
    """torikumi.json shape: the primary day (today while live, or the
    last completed day after the full evening run), the next day's
    bouts when the API already has them filed (so the top page can
    show tomorrow's matchups and the banzuke page can pre-fill
    tomorrow's opponent), and the previous day's bouts with results
    (the top page's yesterday/today/tomorrow switch). nextDay and
    prevDay are null when that day does not exist or is not filed
    yet (day 1 has no yesterday; after day 15 there is no tomorrow)."""
    has_next = bool(next_day and next_divisions
                    and any(next_divisions.values()))
    has_prev = bool(prev_day and prev_divisions
                    and any(prev_divisions.values()))
    return {"bashoId": BASHO, "day": day, "divisions": divisions,
            "nextDay": next_day if has_next else None,
            "nextDivisions": next_divisions if has_next else None,
            "prevDay": prev_day if has_prev else None,
            "prevDivisions": prev_divisions if has_prev else None}


def build_torikumi():
    """Write data/torikumi.json: the primary day plus the next day.

    The primary day follows the basho state saved in basho.json (the
    same status / daysCompleted the rest of the site uses):
    - live: the last completed day (today's results after the 18:37
      full run, yesterday's after the 11:07 run), with the following
      day as nextDay -- tomorrow's matchups in the evening, today's
      in the morning. Before day 1 is decided the primary day is 1.
      If neither day has bouts on the API yet, the primary day is
      written empty and the UI hides the section.
    - upcoming: day 1 (empty until filed; the top page shows the
      bout section only once day 1 / day 2 are filed, two days
      before the basho starts), day 2 as nextDay once filed.
    - finished: day 15, no next day. The top page only reads
      torikumi.json while live, and on the banzuke page every day-15
      cell already has a result record, so the opponent pre-fill
      changes nothing there; generating it keeps the file (and the
      dataset.js copy) complete for the finished basho.
    Costs 12 extra requests (the next and previous days, all
    divisions) over the old single-day file; the next day is skipped
    after day 15 and the previous day before day 2.
    """
    with open(os.path.join(OUT, "basho.json"), encoding="utf-8") as f:
        basho = json.load(f)
    status = basho.get("status") or "finished"
    days_done = basho.get("daysCompleted") or 0
    if status == "live":
        day = max(1, min(days_done, 15))
    elif status == "upcoming":
        day = 1
    else:
        day = 15
    divisions = fetch_torikumi_day(day)
    next_day = day + 1 if day < 15 else None
    next_divisions = fetch_torikumi_day(next_day) if next_day else None
    prev_day = day - 1 if day > 1 else None
    prev_divisions = fetch_torikumi_day(prev_day) if prev_day else None
    payload = torikumi_payload(day, divisions, next_day, next_divisions,
                               prev_day, prev_divisions)
    save("torikumi.json", payload)
    counts = {d: len(v) for d, v in divisions.items()}
    print(f"torikumi day {day}: {counts}, nextDay {payload['nextDay']}, "
          f"prevDay {payload['prevDay']}")


_awards_cache = {}
_awards_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "awards.json")
if os.path.exists(_awards_path):
    with open(_awards_path, encoding="utf-8") as _f:
        _awards_cache = json.load(_f)

# Previous run's highestRank per wrestler, from the rikishi_all.json
# already on disk in OUT. A career highest is monotonic (once reached
# it can never be un-reached), so the fetcher takes the better of the
# freshly computed value and the stored one. This also preserves the
# 2026-12-08 banzuke-scan backfill, whose banzuke-based derivation can
# see fully-absent basho that a matches-based derivation cannot.
_prev_highest = {}
_prev_path = os.path.join(OUT, "rikishi_all.json")
if os.path.exists(_prev_path):
    try:
        with open(_prev_path, encoding="utf-8") as _f:
            for _k, _v in json.load(_f).items():
                if _v.get("highestRank"):
                    _prev_highest[str(_k)] = _v["highestRank"]
    except Exception:
        _prev_highest = {}


def shikona_short(jp):
    """'大の里　泰輝' -> '大の里'; '栃武蔵(とちむさし)' -> '栃武蔵'"""
    if not jp:
        return ""
    s = jp.split("　")[0].split(" ")[0]
    s = s.split("(")[0].split("（")[0]
    return s.strip()


# Japanese shikona for playoff / kinboshi opponents whom the API
# cannot name in Japanese: the opponent has retired (so he is not on
# the current banzuke that name_jp is built from) and his profile
# carries no shikonaJp either (true of most wrestlers who retired
# before the API started recording kanji shikona). Without this the
# stored opponent name fell back to roman (Asanoyama's playoff
# opponents Daiamami / Toyohibiki, 2026-12-22). Keyed by
# (rikishi id, roman shikona at the time) because wrestlers who
# renamed must show the name they fought under in that basho
# (Sato -> Takakeisho, Murata -> Asashiyu, ...). Verified against
# NSK profiles / rikishi directories / rename histories.
# assets/common.js OPP_JP carries the same table for data already
# published; keep the two in sync.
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
_opp_profile_jp = {}


def opp_jp(opp_id, opp_en, name_jp=None, fetch_profile=False):
    """Japanese shikona for an opponent, never roman when avoidable.

    Order: the historical table above (name at the time), then the
    current banzuke name, then -- full runs only, never the light
    run -- the opponent's own profile, which covers wrestlers who
    retire from now on (their shikonaJp stays on the profile).
    """
    if opp_id is None:
        return opp_en or ""
    hit = OPP_JP.get((opp_id, opp_en or ""))
    if hit:
        return hit
    if name_jp and name_jp.get(opp_id):
        return name_jp[opp_id]
    if fetch_profile:
        if opp_id not in _opp_profile_jp:
            try:
                prof = get(f"/rikishi/{opp_id}")
            except Exception as e:
                print(f"  WARN opp profile id={opp_id}: {e}", file=sys.stderr)
                prof = {}
            _opp_profile_jp[opp_id] = shikona_short(prof.get("shikonaJp"))
        if _opp_profile_jp[opp_id]:
            return _opp_profile_jp[opp_id]
    return opp_en or ""


def _awards_fixed(aw, name_jp):
    """Copy of a cached awards block with kinboshi opponents in
    Japanese (see opp_jp). Other keys pass through untouched."""
    kin = aw.get("kinboshi") or []
    if not kin:
        return aw
    return {**aw, "kinboshi": [
        {**k, "opp": opp_jp(k.get("oppId"), k.get("opp"), name_jp,
                            fetch_profile=True)}
        for k in kin]}


# rank string -> rankValue, formula fallback matching the banzuke rankValue system
RANK_BASE = {
    "Yokozuna": 100, "Ozeki": 200, "Sekiwake": 300, "Komusubi": 400,
    "Maegashira": 500, "Juryo": 600, "Makushita": 700, "Sandanme": 800,
    "Jonidan": 900, "Jonokuchi": 1000,
}


def rank_to_value(rank_str):
    if not rank_str:
        return None
    m = re.match(r"^([A-Za-z]+)\s+(\d+)", rank_str.strip())
    if not m or m.group(1) not in RANK_BASE:
        return None
    return RANK_BASE[m.group(1)] + int(m.group(2))


RANK_DIVISION = {
    "Yokozuna": "Makuuchi", "Ozeki": "Makuuchi", "Sekiwake": "Makuuchi",
    "Komusubi": "Makuuchi", "Maegashira": "Makuuchi", "Juryo": "Juryo",
    "Makushita": "Makushita", "Sandanme": "Sandanme", "Jonidan": "Jonidan",
    "Jonokuchi": "Jonokuchi",
}


def rank_to_division(rank_str):
    """The wrestler's OWN division for a basho, derived from his rank.

    Never take the division from a match record: a bout's "division"
    is the feed it was filed under, and cross-division bouts are filed
    under the higher division -- a Makushita 1 wrestler who fought a
    Juryo opponent was otherwise labelled "Juryo" for the whole basho
    (482 basho entries across the 593 current wrestlers were wrong
    this way, found 2026-12-08). The rank in a match record is the
    wrestler's own and is constant within a basho, so it is the
    authoritative source for his division.
    """
    if not rank_str:
        return None
    return RANK_DIVISION.get(rank_str.strip().split(" ")[0])


def build_hoshitori(banzuke, name_jp, raw_records, seed=None,
                    live_day=None, prefetched=None, seed_race=None):
    """Build hoshitori for all divisions from the torikumi feeds.

    Returns (hoshitori, race, torikumi_counts). Cells are pooled across
    ALL division feeds: a cross-division bout is filed under one feed
    only (usually the higher division's). Cross-checked per division
    against the banzuke record[] arrays (bout sequence + absence count).

    Light (mid-basho) mode: with seed = the hoshitori.json already on
    disk and live_day = today's day number, cells for earlier days are
    taken from the seed and only today's torikumi is fetched (plus the
    day-16 playoff feed on day 15). prefetched may carry today's raw
    matches as {(division, day): [match, ...]} so the caller can reuse
    the same response for torikumi.json. On the live day, a wrestler
    with no decided bout yet is "not yet" ("n"), never an absence,
    unless his banzuke record already says "absent" for today.
    """
    pool = {}  # rikishiID -> {day: cell}
    playoffs = {div: [] for div in DIVISIONS}
    race = {}
    today_participants = set()  # scheduled today (live mode)
    today_wins = {}  # division feed -> {rikishiID: wins today} (live)
    torikumi_counts = {}
    last_day = 0  # last day (1..15) with at least one decided bout

    if seed and live_day:
        for div in DIVISIONS:
            for row in (seed.get("divisions", {}).get(div) or {}).get("rows", []):
                for day, cell in enumerate(row.get("cells") or [], 1):
                    if day < live_day and cell.get("r") in ("w", "l"):
                        pool.setdefault(row["id"], {})[day] = cell
                        last_day = max(last_day, day)

    fetch_days = range(1, 17)
    if live_day:
        fetch_days = [live_day] + ([16] if live_day == 15 else [])

    for div in DIVISIONS:
        per_rikishi = {}
        total_matches = 0
        for day in fetch_days:
            if prefetched is not None and (div, day) in prefetched:
                matches = prefetched[(div, day)]
            else:
                t = get(f"/basho/{BASHO}/torikumi/{div}/{day}")
                matches = t.get("torikumi") or []
            if day <= 15:
                total_matches += len(matches)
                if any(m.get("winnerId") is not None for m in matches):
                    last_day = max(last_day, day)
            for m in matches:
                wid = m.get("winnerId")
                eid, wid2 = m.get("eastId"), m.get("westId")
                if live_day and day == live_day:
                    today_participants.update(
                        x for x in (eid, wid2) if x is not None)
                if eid is None or wid2 is None or wid is None:
                    continue
                loser = wid2 if wid == eid else eid
                # A second bout on the same day is a playoff (yusho
                # kettei-sen), as is anything filed on "day 16" -- even
                # against the same opponent as the regular bout, whose
                # cell it must not overwrite. Playoff wins never count
                # in the race series or the 15-day record.
                dup = False
                if day <= 15:
                    for rid, oid in ((eid, wid2), (wid2, eid)):
                        if pool.get(rid, {}).get(day) is not None:
                            dup = True
                if day <= 15 and not dup and div in DAILY_DIVISIONS:
                    per_rikishi.setdefault(wid, [0] * 15)
                    for d in range(day - 1, 15):
                        per_rikishi[wid][d] += 1
                if day >= 16 or dup:
                    playoffs[div].append({
                        "winnerId": wid, "winner": opp_jp(wid, m.get("winnerEn"), name_jp),
                        "loserId": loser,
                        "loser": opp_jp(loser, m.get("westShikona") if loser == wid2 else m.get("eastShikona"), name_jp),
                        "kimarite": m.get("kimarite") or "",
                    })
                    continue
                kim = m.get("kimarite") or ""
                for rid, oid in ((eid, wid2), (wid2, eid)):
                    pool.setdefault(rid, {})[day] = {
                        "r": "w" if rid == wid else "l",
                        "opp": oid,
                        "oppName": opp_jp(oid, m.get("westShikona") if oid == wid2 else m.get("eastShikona"), name_jp),
                        "kim": kim,
                        "fusen": kim == "fusen",
                    }
        if div in DAILY_DIVISIONS:
            race[div] = {str(k): v for k, v in per_rikishi.items()}
            if live_day:
                today_wins[div] = {k: v[live_day - 1]
                                   for k, v in per_rikishi.items()}
        torikumi_counts[div] = total_matches
        print(f"torikumi {div}: {total_matches} matches, {len(playoffs[div])} playoff(s)")

    # Trim the flat tail of the race series: during a live basho the
    # cumulative arrays are only meaningful up to the last completed day.
    for _div in race:
        race[_div] = {k: v[:last_day] for k, v in race[_div].items()}
    print(f"last completed day: {last_day}")

    res_map = {"win": ("w", False), "loss": ("l", False),
               "fusen win": ("w", True), "fusen loss": ("l", True)}
    hoshitori = {"bashoId": BASHO, "divisions": {}}
    for div in DIVISIONS:
        entries = []
        for side in ("east", "west"):
            for e in banzuke[div][side]:
                entries.append((e, 0 if side == "east" else 1))
        entries.sort(key=lambda x: (x[0]["rankValue"], x[1]))
        rows = []
        for e, _s in entries:
            rid = e["id"]
            rec = raw_records.get(rid) or []
            rec_absent = sum(1 for r in rec if r.get("result") in ("absent", ""))
            my = pool.get(rid, {})
            full_absent = (not my) and len(rec) == 15 and rec_absent == 15
            cells = []
            w = l = a = 0
            for day in range(1, 16):
                c = my.get(day)
                if day > last_day:
                    # Not wrestled yet (basho in progress): empty cell,
                    # never an absence.
                    cells.append({"r": "n"})
                elif c is not None:
                    cells.append(c)
                    if c["r"] == "w":
                        w += 1
                    else:
                        l += 1
                elif live_day and day == live_day:
                    # Today, no decided bout yet: not an absence,
                    # except a daily-division wrestler who is not
                    # scheduled at all today and whose record says
                    # "absent" (kyujo). Lower divisions have non-bout
                    # days marked "absent" in the record too, but
                    # those are empty cells, as in the full build.
                    today_rec = rec[day - 1] if len(rec) >= day else {}
                    if full_absent or (
                            div in DAILY_DIVISIONS
                            and rid not in today_participants
                            and today_rec.get("result") == "absent"):
                        cells.append({"r": "a"})
                        a += 1
                    else:
                        cells.append({"r": "n"})
                elif div in DAILY_DIVISIONS or full_absent:
                    cells.append({"r": "a"})
                    a += 1
                else:
                    cells.append({"r": "n"})
            rows.append({
                "id": rid, "shikona": e["shikona"], "shikonaEn": e["shikonaEn"],
                "rank": e["rank"], "rankValue": e["rankValue"],
                "wins": w, "losses": l, "absences": a, "cells": cells,
            })
        hoshitori["divisions"][div] = {"rows": rows, "playoffs": playoffs[div]}

        # cross-check: bout sequence (result + opponent + fusen) and the
        # number of non-bout days must agree with the banzuke record[].
        mism = 0
        checked = 0
        for row in rows:
            rec = raw_records.get(row["id"]) or []
            if len(rec) != 15:
                print(f"  XCHECK {div} id={row['id']}: record length {len(rec)} != 15")
                continue
            seq = [r for r in rec if r.get("result") not in ("absent", "")]
            bout_cells = [c for c in row["cells"] if c["r"] in ("w", "l")]
            if live_day:
                seq = seq[:len(bout_cells)]
            if len(seq) != len(bout_cells):
                mism += 1
                print(f"  XCHECK {div} id={row['id']}: {len(bout_cells)} bout cells vs {len(seq)} record bouts")
                continue
            for r, got in zip(seq, bout_cells):
                exp_r, exp_f = res_map.get(r.get("result"), ("?", None))
                checked += 1
                ok = got["r"] == exp_r and got.get("fusen", False) == exp_f \
                    and got.get("opp") == r.get("opponentID")
                if not ok:
                    mism += 1
                    if mism <= 5:
                        print(f"  XCHECK mismatch {div} id={row['id']}: record={r} vs cell={got}")
            n_absent_rec = sum(1 for r in rec if r.get("result") in ("absent", ""))
            # Mid-basho the record's future days are "" and would all
            # count as absences here; only check this once complete.
            if not live_day and n_absent_rec != 15 - len(bout_cells):
                mism += 1
                print(f"  XCHECK {div} id={row['id']}: record absent {n_absent_rec} != {15 - len(bout_cells)}")
        print(f"  XCHECK {div}: {checked} bout cells checked, {mism} mismatches")

    if live_day:
        # The per-feed race above only saw today's bouts. Extend the
        # series already on disk (seed_race, through yesterday) with
        # today's wins per feed, which reproduces the full build's
        # series exactly, cross-division bouts included. Re-running
        # the light update the same day is idempotent: today's value
        # is always yesterday's value plus today's total wins.
        race = {}
        for div in DAILY_DIVISIONS:
            seed_series = (seed_race or {}).get(div) or {}
            wins_today = today_wins.get(div) or {}
            series = {}
            for rid in set(seed_series) | {str(k) for k in wins_today}:
                base = list(seed_series.get(rid) or [])
                base = base[:live_day - 1]
                while len(base) < live_day - 1:
                    base.append(base[-1] if base else 0)
                if last_day >= live_day:
                    base.append((base[-1] if base else 0)
                                + wins_today.get(int(rid), 0))
                else:
                    base = base[:last_day]
                if base and base[-1] > 0:
                    series[rid] = base
            race[div] = series
    return hoshitori, race, torikumi_counts, last_day


def basho_status(last_day):
    """(status, daysCompleted) from the last day with decided bouts."""
    if last_day >= 15:
        return "finished", 15
    if last_day <= 0:
        return "upcoming", 0
    return "live", last_day


YUSHO_TYPES = {"Makuuchi", "Juryo", "Makushita", "Sandanme",
               "Jonidan", "Jonokuchi"}


def awards_ready(basho):
    """True when the basho meta carries the full awards: a yusho for
    every division plus the special prizes. The API can lag here --
    the last day-15 bout (and any playoff) may be decided while the
    yusho / specialPrizes lists are still empty."""
    types = {y.get("type") for y in basho.get("yusho") or []
             if isinstance(y, dict)}
    return YUSHO_TYPES <= types and bool(basho.get("specialPrizes"))


def reconcile_finished(basho, status, days_done):
    """Hold "finished" back until the awards are in.

    Without this, the first update after the final bout flips the
    site to finished and the top page renders the results card from
    a basho meta whose yusho / specialPrizes are still empty. Staying
    "live" at 15 days keeps the race chart and the day-15 bout list
    (winners included) on the top page, with no empty card; the next
    update that sees the awards -- light or full -- flips it over.
    """
    if status == "finished" and not awards_ready(basho):
        print("basho state: day 15 decided but yusho/special prizes "
              "not in the API yet; staying live until they arrive")
        return "live", 15
    return status, days_done


def apply_hoshitori_totals(banzuke, hoshitori):
    """Overwrite wins/losses/absences in banzuke with the hoshitori
    aggregation (fusen win = win, fusen loss = loss), so the two data
    files can never disagree. Returns (checked, mismatches_before)."""
    totals = {}
    for div, dobj in hoshitori["divisions"].items():
        for row in dobj["rows"]:
            totals[row["id"]] = (row["wins"], row["losses"], row["absences"])
    checked = 0
    mism = 0
    for div, sides in banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                t = totals.get(e["id"])
                if t is None:
                    continue
                checked += 1
                if (e["wins"], e["losses"], e["absences"]) != t:
                    mism += 1
                e["wins"], e["losses"], e["absences"] = t
    print(f"banzuke totals overwritten from hoshitori: {checked} wrestlers, {mism} differed")
    return checked, mism


def check_banzuke_counts(banzuke, source):
    """Guardian check: every wrestler on the banzuke must reach the table.

    The banzuke table pairs east/west by rankValue. If one side ever
    carries two wrestlers with the same rankValue (which the API does
    return for some past basho), a naive rankValue-keyed pairing would
    silently overwrite one of them and he would vanish from the table.
    The renderer now keeps duplicates as extra same-label rows, but the
    anomaly itself must never pass unnoticed: warn (stderr) whenever a
    duplicate (side, rankValue) group or a duplicated rikishi id appears,
    and whenever a simulated pairing would show fewer wrestlers than the
    banzuke holds. Prints nothing when everything is consistent, so
    normal runs stay quiet. Returns the list of problem strings.
    """
    problems = []
    for div, sides in banzuke.items():
        total = 0
        shown = 0
        seen_ids = set()
        by_side_val = {}
        for side in ("east", "west"):
            rows = sides.get(side) or []
            total += len(rows)
            for e in rows:
                if e["id"] in seen_ids:
                    problems.append(
                        f"{div}: rikishi id {e['id']} ({e.get('shikona')}) "
                        f"appears more than once in the division")
                seen_ids.add(e["id"])
                by_side_val.setdefault((side, e["rankValue"]), []).append(e)
        for (side, val), group in sorted(by_side_val.items()):
            if len(group) > 1:
                who = ", ".join(
                    f"{g.get('shikona')} (id {g['id']}, {g.get('rank')})" for g in group)
                problems.append(
                    f"{div} {side}: {len(group)} wrestlers share rankValue {val}: {who}")
        # simulate the table pairing: one row per rankValue, paired by
        # position inside the rankValue group; count placed wrestlers.
        vals = {v for (_s, v) in by_side_val}
        for val in vals:
            shown += len(by_side_val.get(("east", val), []))
            shown += len(by_side_val.get(("west", val), []))
        if shown != total:
            problems.append(
                f"{div}: banzuke holds {total} wrestlers but the table "
                f"would show {shown}")
    for p in problems:
        print(f"  WARN banzuke check [{source}]: {p}", file=sys.stderr)
    return problems


def fetch_banzuke_slim(basho_id, keep_records_for=None):
    """Slim banzuke for one basho. Returns (slim, raw_records)."""
    out = {}
    raw_records = {}
    for div in DIVISIONS:
        bz = get(f"/basho/{basho_id}/banzuke/{div}")
        slim = {}
        for side in ("east", "west"):
            rows = []
            for e in bz.get(side) or []:
                if keep_records_for and basho_id == keep_records_for:
                    raw_records[e["rikishiID"]] = e.get("record") or []
                rec = e.get("record") or []
                # Fusen (win/loss by default) counts as a win/loss,
                # never as an absence -- same rule as the hoshitori
                # aggregation. (Kinbozan 202611: 10 wins + 1 fusen win
                # + 4 losses is 11-4, not 10-4-1 absent.)
                wins = sum(1 for r in rec if r.get("result") in ("win", "fusen win"))
                losses = sum(1 for r in rec if r.get("result") in ("loss", "fusen loss"))
                # "absent" and "" (older API data / fully-absent
                # wrestlers) are absences; anything unknown is not
                # silently counted either way.
                absences = sum(1 for r in rec
                               if r.get("result") in ("absent", ""))
                rows.append({
                    "id": e["rikishiID"],
                    "shikona": shikona_short(e.get("shikonaJp")),
                    "shikonaEn": e.get("shikonaEn"),
                    "rank": e["rank"],
                    "rankValue": e["rankValue"],
                    "wins": wins, "losses": losses, "absences": absences,
                })
            slim[side] = rows
        if not slim["east"] and not slim["west"]:
            raise RuntimeError(f"empty banzuke: {basho_id} {div}")
        out[div] = slim
        print(f"banzuke {basho_id} {div}: E{len(slim['east'])} W{len(slim['west'])}")
    check_banzuke_counts(out, f"basho {basho_id}")
    return out, raw_records



def kanji_num(n):
    d = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九"]
    if n < 10:
        return d[n]
    t, r = divmod(n, 10)
    return (d[t] if t > 1 else "") + "十" + (d[r] if r else "")


def basho_names(bid):
    """Tournament name in the site's 4 languages, stored in the data
    (prevResults.name) so the top page can label the previous basho
    (e.g. 2026年十一月場所) without guessing on the client side.
    Japanese uses the Western year: the API gives no era name, so an
    era label would need a manual fix at every era change."""
    y, mo = int(bid[:4]), int(bid[4:6])
    en = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"][mo - 1]
    es = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre"][mo - 1]
    return {
        "ja": f"{y}年{kanji_num(mo)}月場所",
        "en": f"{en} {y}",
        "mn": f"{y} оны {mo}-р сар",
        "es": f"{es} de {y}",
    }

def attach_prev_results(basho, prev_banzuke):
    """Keep the previous basho's yusho / special prizes / top Makuuchi
    records in basho.json as prevResults, so the top page can show
    last tournament's results before the next one starts (the current
    basho meta has no yusho yet while upcoming)."""
    try:
        prev_meta = get(f"/basho/{PREV_BASHO}")
    except Exception:
        # Do not silently publish an upcoming top page without the
        # previous results; get() has already retried extensively.
        raise
    rows = []
    for side in ("east", "west"):
        rows.extend((prev_banzuke.get("makuuchi") or {}).get(side) or [])
    rows.sort(key=lambda e: (-e["wins"], e["rankValue"]))
    basho["prevResults"] = {
        "bashoId": PREV_BASHO,
        "name": basho_names(PREV_BASHO),
        "date": prev_meta.get("date") or PREV_BASHO,
        "startDate": prev_meta.get("startDate"),
        "endDate": prev_meta.get("endDate"),
        "yusho": prev_meta.get("yusho") or [],
        "specialPrizes": prev_meta.get("specialPrizes") or [],
        "top": [{k: e[k] for k in
                 ("id", "shikona", "shikonaEn", "rank", "wins", "losses", "absences")}
                for e in rows[:8]],
    }
    print(f"prevResults: {PREV_BASHO} top {len(basho['prevResults']['top'])}")

def build_results(basho, banzuke, raw_records, name_jp):
    """Torikumi-derived data: hoshitori + race, with banzuke totals and
    the basho state (finished / live / upcoming) reconciled and saved."""
    hoshitori, race, torikumi_counts, last_day = build_hoshitori(banzuke, name_jp, raw_records)
    apply_hoshitori_totals(banzuke, hoshitori)
    status, days_done = reconcile_finished(basho, *basho_status(last_day))
    basho["status"] = status
    basho["daysCompleted"] = days_done
    print(f"basho state: {status}, {days_done} day(s) completed")
    save("basho.json", basho)
    save("banzuke.json", banzuke)
    save("race.json", {"bashoId": BASHO, "divisions": race, "matchCounts": torikumi_counts})
    save("hoshitori.json", hoshitori)
    return hoshitori, race


def main():
    resolve_targets()
    # ---- basho meta (saved later, once the state is known) ----
    basho = get(f"/basho/{BASHO}")
    if basho.get("date") != BASHO:
        # A freshly announced basho can briefly serve a stub meta
        # (date="") alongside its banzuke; the id we targeted is the
        # authoritative date, everything else is kept as served.
        basho["date"] = BASHO

    # ---- banzuke: current + previous (for movement) ----
    rank_map = {}  # authoritative rank string -> rankValue from real banzuke data
    banzuke, raw_records = fetch_banzuke_slim(BASHO, keep_records_for=BASHO)
    prev_banzuke, _ = fetch_banzuke_slim(PREV_BASHO)
    for bz in (banzuke, prev_banzuke):
        for div, sides in bz.items():
            for side in ("east", "west"):
                for e in sides[side]:
                    rank_map[e["rank"]] = e["rankValue"]

    # previous rank lookup across all divisions of the previous basho
    prev_rank = {}
    for div, sides in prev_banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                prev_rank[e["id"]] = {"rank": e["rank"], "rankValue": e["rankValue"], "division": div}
    for div, sides in banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                p = prev_rank.get(e["id"])
                if p:
                    e["prevRank"] = p["rank"]
                    e["prevRankValue"] = p["rankValue"]
                    e["prevDivision"] = p["division"]
    # banzuke.json itself is saved by build_results(), after its
    # wins/losses/absences have been overwritten from the hoshitori.

    # id -> Japanese short shikona, from the banzuke of all divisions
    name_jp = {}
    all_ids = []
    for _div, _sides in banzuke.items():
        for _side in ("east", "west"):
            for _e in _sides[_side]:
                name_jp[_e["id"]] = _e["shikona"]
                all_ids.append(_e["id"])
    all_ids = sorted(set(all_ids))
    print(f"wrestlers on banzuke: {len(all_ids)}")

    # ---- torikumi: race (makuuchi/juryo) + hoshitori (all divisions) ----
    attach_prev_results(basho, prev_banzuke)
    build_results(basho, banzuke, raw_records, name_jp)

    # ---- rikishi pages: EVERY wrestler on the banzuke ----
    # Docs are collected and written as ONE bundled file
    # (data/rikishi_all.json, id -> doc) instead of one file per
    # wrestler, so the site stays at a handful of files to upload.
    index = []
    rikishi_docs = {}
    for n, rid in enumerate(all_ids, 1):
        prof = get(f"/rikishi/{rid}")
        stats = get(f"/rikishi/{rid}/stats")
        mdata = get(f"/rikishi/{rid}/matches")
        records = mdata.get("records") or []
        if mdata.get("total") and mdata["total"] != len(records):
            print(f"  WARN id={rid}: matches total {mdata['total']} != records {len(records)}")

        by_basho = {}
        kim_win = {}
        kim_loss = {}
        for m in records:
            bid = m.get("bashoId")
            if not bid or m.get("division") == "Mae-zumo":
                # Mae-zumo is pre-banzuke exhibition: no rank exists, exclude from history
                continue
            if m.get("winnerId") is None:
                # Undecided / not yet fought: never count as a loss.
                continue
            is_east = m.get("eastId") == rid
            my_rank = m.get("eastRank") if is_east else m.get("westRank")
            won = m.get("winnerId") == rid
            kim = m.get("kimarite") or "unknown"
            if won:
                kim_win[kim] = kim_win.get(kim, 0) + 1
            else:
                kim_loss[kim] = kim_loss.get(kim, 0) + 1
            b = by_basho.setdefault(bid, {
                "bashoId": bid, "division": rank_to_division(my_rank) or m.get("division"),
                "rank": my_rank, "rankValue": rank_map.get(my_rank) or rank_to_value(my_rank),
                "wins": 0, "losses": 0,
            })
            if (m.get("day") or 0) > 15:
                # Playoff (kettei-sen): not part of the 15-day record.
                # Kept separately so wins/losses match the hoshitori (15 days).
                opp_id = m.get("westId") if is_east else m.get("eastId")
                opp_en = m.get("westShikona") if is_east else m.get("eastShikona")
                b.setdefault("playoff", []).append({
                    "oppId": opp_id,
                    "opp": opp_jp(opp_id, opp_en, name_jp, fetch_profile=True),
                    "result": "win" if won else "loss",
                    "kimarite": kim,
                })
                continue
            if won:
                b["wins"] += 1
            else:
                b["losses"] += 1

        all_basho = sorted(by_basho.values(), key=lambda x: x["bashoId"])
        # 全場所を保持する。以前は「2022年以降＋初土俵場所のみ」に切っていたため、
        # 朝乃山の大関時代（2020〜2021年）のような昔の最高位が番付推移から
        # 抜けて実態と合わなかった（2026-12-22 ユーザー指摘）。
        kept = all_basho
        truncated = False

        # Career highest rank: from the FULL by_basho table,
        # earliest basho wins ties. The
        # profile's currentRank is added as a candidate so a wrestler
        # who is fully absent in the current basho still gets credit
        # for the rank he holds. (A peak held only during a fully
        # absent PAST basho is invisible to matches; that gap is why
        # the stored value is merged in below -- see _prev_highest.
        # The initial values came from the 2026-12-08 backfill, which
        # scanned every banzuke back to 199303.)
        best = None
        for b in all_basho:
            if b["rankValue"] is None:
                continue
            key = (b["rankValue"], b["bashoId"])
            if best is None or key < best[0]:
                best = (key, b["rank"])
        cur_rank = prof.get("currentRank")
        cur_val = rank_map.get(cur_rank) or rank_to_value(cur_rank)
        if cur_rank and cur_val is not None:
            key = (cur_val, BASHO)
            if best is None or key < best[0]:
                best = (key, cur_rank)
        prev_rank = _prev_highest.get(str(rid))
        prev_val = rank_map.get(prev_rank) or rank_to_value(prev_rank)
        if prev_rank and prev_val is not None:
            # bashoId unknown for the stored value; on a value tie keep
            # the freshly computed (known-earliest) string.
            if best is None or prev_val < best[0][0]:
                best = ((prev_val, ""), prev_rank)
        highest_rank = best[1] if best else None

        doc = {
            "profile": prof,
            "stats": stats,
            "rankHistory": kept,
            "bashoResults": list(reversed(kept)),
            "kimariteWin": kim_win,
            "kimariteLoss": kim_loss,
            "historyNote": {
                "from": all_basho[0]["bashoId"] if all_basho else "",
                "truncated": truncated,
                "totalBashoInMatches": len(all_basho),
                "keptBasho": len(kept),
            },
            "highestRank": highest_rank,
            # awards (yusho / sansho / kinboshi) are built by
            # fetch_awards.py into awards.json at the project root;
            # re-merge here so a full re-fetch does not drop them.
            # Kinboshi opponents are retired yokozuna whose cached
            # name may be roman; run it through opp_jp on the way in
            # so an old awards.json cannot reintroduce roman names.
            # Kept LAST in the doc: fetch_awards.py appends the key at
            # the end and fetch_resume.py builds docs without it, so
            # this order keeps rikishi_all.json byte-stable no matter
            # which of the three tools wrote it last (a different order
            # would surface as a phantom one-line diff on every
            # unattended run after an awards refresh).
            **({"awards": _awards_fixed(_awards_cache[str(rid)], name_jp)} if str(rid) in _awards_cache else {}),
        }
        rikishi_docs[str(rid)] = doc
        index.append({
            "id": rid,
            "shikona": shikona_short(prof.get("shikonaJp")),
            "shikonaEn": prof.get("shikonaEn"),
            "currentRank": prof.get("currentRank"),
            "heya": prof.get("heya"),
        })
        if n % 50 == 0:
            print(f"  rikishi progress: {n}/{len(all_ids)}")
    save("rikishi_all.json", rikishi_docs)
    build_torikumi()
    build_dataset_js()
    build_sitemap()
    print("done")


def hoshitori_only():
    """Rebuild the torikumi-derived data (basho state, banzuke totals,
    race, hoshitori) without touching the rikishi data
    (data/rikishi_all.json)."""
    resolve_targets()
    basho = get(f"/basho/{BASHO}")
    if basho.get("date") != BASHO:
        basho["date"] = BASHO
    banzuke, raw_records = fetch_banzuke_slim(BASHO, keep_records_for=BASHO)
    prev_banzuke, _ = fetch_banzuke_slim(PREV_BASHO)
    prev_rank = {}
    for div, sides in prev_banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                prev_rank[e["id"]] = {"rank": e["rank"], "rankValue": e["rankValue"], "division": div}
    for div, sides in banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                p = prev_rank.get(e["id"])
                if p:
                    e["prevRank"] = p["rank"]
                    e["prevRankValue"] = p["rankValue"]
                    e["prevDivision"] = p["division"]
    name_jp = {}
    for _div, _sides in banzuke.items():
        for _side in ("east", "west"):
            for _e in _sides[_side]:
                name_jp[_e["id"]] = _e["shikona"]
    attach_prev_results(basho, prev_banzuke)
    build_results(basho, banzuke, raw_records, name_jp)
    build_torikumi()
    build_dataset_js()
    build_sitemap()
    print("hoshitori-only done")


def _load_json(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def seed_missing_days(seed, raw_records, day):
    """Days before `day` whose decided bouts are not in the seed
    hoshitori on disk, as a sorted list (empty when complete).

    The banzuke record[] array is day-indexed (record[day - 1] is
    that day's result; verified against the real API for 202611
    days 7/8/14, all 593 wrestlers), so each earlier day can be
    checked bout by bout against the seed cells. This catches the
    case where the previous day's last update never landed: without
    the check, those bouts would be reused as "no bout" and shown
    as absences (daily divisions) until the next full run.
    """
    if day <= 1:
        return []
    res_map = {"win": ("w", False), "loss": ("l", False),
               "fusen win": ("w", True), "fusen loss": ("l", True)}
    seed_cells = {}
    for div in DIVISIONS:
        rows = (seed.get("divisions", {}).get(div) or {}).get("rows", [])
        for row in rows:
            seed_cells[row["id"]] = row.get("cells") or []
    missing = set()
    for rid, rec in raw_records.items():
        cells = seed_cells.get(rid) or []
        for d in range(1, day):
            r = rec[d - 1] if len(rec) >= d else {}
            exp = res_map.get(r.get("result"))
            if exp is None:
                continue
            cell = cells[d - 1] if len(cells) >= d else {}
            if (cell.get("r") != exp[0]
                    or cell.get("opp") != r.get("opponentID")
                    or bool(cell.get("fusen")) != exp[1]):
                missing.add(d)
    return sorted(missing)


def pre_basho_light(start, today_jst):
    """Light update before the basho starts: day 1 / day 2 bouts only.

    The day 1 and day 2 matchups are decided two days before the
    basho starts, so from start-2 the clock's 10-minute light runs
    (09:10-18:10 JST; the clock fires on odd-month days 8-28, which
    covers most basho) fetch just those two days (12 requests) and
    rewrite torikumi.json when they appear or change. Nothing else
    is touched: basho state stays "upcoming" and the top page shows
    the bout section (day 1 / day 2 switch) above the previous
    results and the new banzuke. Outside start-2 .. start-1, or
    when the data on disk is not this basho yet, this is a no-op;
    the 11:07 / 18:37 full runs still pick the bouts up either way.
    """
    if not (start - datetime.timedelta(days=2) <= today_jst < start):
        print(f"light: {today_jst} is before {BASHO} ({start}..); skipping")
        return
    existing = _load_json("basho.json") or {}
    if existing.get("date") != BASHO or existing.get("status") != "upcoming":
        print("light: on-disk data is not the upcoming basho; skipping")
        return
    divisions = fetch_torikumi_day(1)
    next_divisions = fetch_torikumi_day(2)
    payload = torikumi_payload(1, divisions, 2, next_divisions)
    if _load_json("torikumi.json") == payload:
        print("light: pre-basho torikumi unchanged; nothing to write")
        return
    save("torikumi.json", payload)
    build_dataset_js()
    counts = {d: len(v) for d, v in divisions.items()}
    print(f"light: pre-basho torikumi day 1 {counts}, "
          f"nextDay {payload['nextDay']}")


def light_update():
    """Mid-basho light update: today's bouts only.

    Refreshes basho state / banzuke totals / race / hoshitori /
    torikumi for ALL 6 divisions from today's torikumi feeds plus the
    current banzuke, reusing the hoshitori already on disk for earlier
    days. Tomorrow's torikumi is fetched too (6 more requests), so
    tomorrow's matchups appear on the top page and in the banzuke
    pre-fill as soon as the API files them, without waiting for the
    18:37 full run. Yesterday's bouts (for the top page's
    yesterday/today/tomorrow switch) are reused from the
    torikumi.json already on disk when present -- the evening full
    run and the first light run of the day leave them there -- and
    fetched (6 requests) only when missing. Rikishi pages
    (data/rikishi_all.json) are not touched; the full run rebuilds
    those. API requests: basho auto-detect probes (3) + basho meta
    (1) + banzuke (6) + today's torikumi (6) + tomorrow's torikumi
    (6; the day-16 playoff feed instead on day 15) -- about 22 per
    run, against ~1,900 for a full run. The clock fires this every
    10 minutes from 09:10 (just before the morning jonokuchi bouts)
    through 18:10 JST, so today's lower-division results show up
    from the morning and the top page's "today" is never stale.

    Outside the basho dates this is a no-op (nothing is written), so
    the clock may fire it on non-basho days harmlessly -- except the
    two days before the basho starts, when pre_basho_light() picks
    up the day 1 / day 2 matchups as soon as they are filed.
    SUMO_LIGHT_DAY pins the day number (testing / manual repair).
    """
    resolve_targets()
    basho = get(f"/basho/{BASHO}")
    if basho.get("date") != BASHO:
        basho["date"] = BASHO

    pinned_day = os.environ.get("SUMO_LIGHT_DAY")
    if pinned_day:
        day = int(pinned_day)
    else:
        try:
            start = datetime.date.fromisoformat((basho.get("startDate") or "")[:10])
            end = datetime.date.fromisoformat((basho.get("endDate") or "")[:10])
        except ValueError:
            print(f"light: no basho dates for {BASHO}; skipping")
            return
        today_jst = (datetime.datetime.now(datetime.timezone.utc)
                     + datetime.timedelta(hours=9)).date()
        if today_jst < start:
            pre_basho_light(start, today_jst)
            return
        if today_jst > end:
            print(f"light: {today_jst} is outside {BASHO} "
                  f"({start}..{end}); skipping")
            return
        day = (today_jst - start).days + 1
    if not 1 <= day <= 15:
        print(f"light: day {day} out of range; skipping")
        return

    existing_basho = _load_json("basho.json") or {}
    seed = _load_json("hoshitori.json")
    if (existing_basho.get("date") != BASHO or not seed
            or seed.get("bashoId") != BASHO):
        # Data on disk is not this basho yet (e.g. the morning full
        # run failed): fall back to the heavier rebuild once; the
        # next light run will find matching data and stay light.
        print("light: on-disk data is not this basho; "
              "falling back to hoshitori-only rebuild")
        hoshitori_only()
        return

    banzuke, raw_records = fetch_banzuke_slim(BASHO, keep_records_for=BASHO)

    # The seed is only reusable when every earlier day is in it. If
    # the previous day's last update never landed, its decided bouts
    # are missing here and would surface as absences; rebuild the
    # torikumi-derived data once instead (still far lighter than a
    # full run: no rikishi pages). The race seed gets the same
    # treatment -- it is extended from yesterday's series, so a
    # missing or foreign race.json cannot be patched up lightly.
    existing_race = _load_json("race.json") or {}
    missing = seed_missing_days(seed, raw_records, day)
    if missing or (day > 1 and existing_race.get("bashoId") != BASHO):
        print(f"light: seed data incomplete (missing days {missing}, "
              f"race basho {existing_race.get('bashoId')}); "
              "falling back to hoshitori-only rebuild")
        hoshitori_only()
        return

    # Previous-rank movement and prevResults do not change mid-basho;
    # carry them over from the data already on disk instead of
    # re-fetching the previous basho.
    prev_info = {}
    for div, sides in (_load_json("banzuke.json") or {}).items():
        for side in ("east", "west"):
            for e in sides.get(side) or []:
                if e.get("prevRank"):
                    prev_info[e["id"]] = {k: e[k] for k in
                                          ("prevRank", "prevRankValue",
                                           "prevDivision") if k in e}
    name_jp = {}
    for div, sides in banzuke.items():
        for side in ("east", "west"):
            for e in sides[side]:
                name_jp[e["id"]] = e["shikona"]
                if e["id"] in prev_info:
                    e.update(prev_info[e["id"]])
    if existing_basho.get("prevResults"):
        basho["prevResults"] = existing_basho["prevResults"]

    # Today's torikumi, fetched once and used for both the hoshitori
    # pool and torikumi.json (the top page's bout list, winners
    # included as they are decided). Tomorrow's torikumi is fetched
    # as well so the next day's matchups show up as soon as they are
    # filed; it never feeds the hoshitori pool (no results yet, and
    # a pre-filed fusen must not count before the day is wrestled).
    prefetched = {}
    divisions = {}
    for div in DIVISIONS:
        t = get(f"/basho/{BASHO}/torikumi/{div}/{day}")
        matches = t.get("torikumi") or []
        prefetched[(div, day)] = matches
        divisions[div] = [{
            "eastId": m.get("eastId"),
            "westId": m.get("westId"),
            "winnerId": m.get("winnerId") or None,
            "kimarite": m.get("kimarite") or None,
        } for m in sorted(matches, key=lambda x: x.get("matchNo") or 0)]
    next_day = day + 1 if day < 15 else None
    next_divisions = fetch_torikumi_day(next_day) if next_day else None
    prev_day = day - 1 if day > 1 else None
    prev_divisions = None
    if prev_day:
        # Yesterday's results do not change any more; reuse whichever
        # slot of the on-disk torikumi.json already holds that day
        # (the evening full run stores it as the primary day, later
        # light runs as prevDay) instead of fetching it again.
        on_disk = _load_json("torikumi.json") or {}
        if on_disk.get("bashoId") == BASHO:
            for dkey, vkey in (("prevDay", "prevDivisions"),
                               ("day", "divisions"),
                               ("nextDay", "nextDivisions")):
                if on_disk.get(dkey) == prev_day and on_disk.get(vkey):
                    prev_divisions = on_disk[vkey]
                    break
        if prev_divisions is None:
            prev_divisions = fetch_torikumi_day(prev_day)
    if day == 15:
        for div in DIVISIONS:
            t = get(f"/basho/{BASHO}/torikumi/{div}/16")
            prefetched[(div, 16)] = t.get("torikumi") or []

    hoshitori, race, _counts, last_day = build_hoshitori(
        banzuke, name_jp, raw_records, seed=seed, live_day=day,
        prefetched=prefetched,
        seed_race=existing_race.get("divisions"))
    apply_hoshitori_totals(banzuke, hoshitori)

    decided_today = sum(1 for div in DIVISIONS
                        for m in prefetched[(div, day)]
                        if m.get("winnerId") is not None)
    total_today = sum(len(prefetched[(div, day)]) for div in DIVISIONS)
    if day == 15 and total_today and decided_today == total_today:
        # All bouts decided is not enough on its own: stay live
        # until the yusho / special prizes reach the basho meta, so
        # the top page never shows an empty results card (this also
        # covers a playoff still to come after the regular bouts).
        basho["status"], basho["daysCompleted"] = reconcile_finished(
            basho, "finished", 15)
    else:
        basho["status"] = "live"
        basho["daysCompleted"] = last_day
    print(f"light: day {day}, {decided_today}/{total_today} bouts decided, "
          f"state {basho['status']}, daysCompleted {basho['daysCompleted']}")

    save("basho.json", basho)
    save("banzuke.json", banzuke)
    save("race.json", {"bashoId": BASHO, "divisions": race,
                       "matchCounts": existing_race.get("matchCounts") or {}})
    save("hoshitori.json", hoshitori)
    save("torikumi.json", torikumi_payload(day, divisions,
                                           next_day, next_divisions,
                                           prev_day, prev_divisions))
    build_dataset_js()
    print("light done")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--detect-basho":
        # Print "<latest> <previous>" basho ids (banzuke published) and
        # exit; used by the automation to report/verify its target.
        _latest = detect_latest_basho()
        print(f"{_latest} {detect_prev_basho(_latest)}")
    elif len(sys.argv) > 1 and sys.argv[1] == "--dataset-only":
        # Rebuild only the derived files (data/dataset.js, sitemap.xml)
        # from the JSON already on disk; no API requests.
        with open(os.path.join(OUT, "banzuke.json"), encoding="utf-8") as f:
            check_banzuke_counts(json.load(f), "--dataset-only (banzuke.json on disk)")
        build_dataset_js()
        build_sitemap()
    elif len(sys.argv) > 1 and sys.argv[1] == "--hoshitori-only":
        hoshitori_only()
    elif len(sys.argv) > 1 and sys.argv[1] == "--light":
        light_update()
    else:
        main()
