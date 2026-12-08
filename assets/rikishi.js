"use strict";
initChrome("rikishi");
var id = new URLSearchParams(location.search).get("id");

/* 段の並びと、番付名から段を割り出す表（データ上の division が昇進先の段になっている場所があるため、表示は番付名を優先する） */
var DIV_ORDER = ["Makuuchi", "Juryo", "Makushita", "Sandanme", "Jonidan", "Jonokuchi"];
var RANK_DIV = { Yokozuna: "Makuuchi", Ozeki: "Makuuchi", Sekiwake: "Makuuchi", Komusubi: "Makuuchi", Maegashira: "Makuuchi",
  Juryo: "Juryo", Makushita: "Makushita", Sandanme: "Sandanme", Jonidan: "Jonidan", Jonokuchi: "Jonokuchi" };
function bashoDiv(b) { return RANK_DIV[String(b.rank || "").split(" ")[0]] || b.division; }
function yushoText(st) {
  var by = st.yushoByDivision, parts = [];
  if (by) DIV_ORDER.forEach(function (k) { if (by[k] > 0) parts.push(divLabel(k) + " " + by[k]); });
  return parts.length ? parts.join(" / ") : st.yusho;
}
/* 休場数は、15日制（幕内・十両）または7番制（幕下以下）の取組数から、勝ち負けを引いて求める */
function bashoAbsences(b) {
  var dv = bashoDiv(b), expected = (dv === "Makuuchi" || dv === "Juryo") ? 15 : 7;
  return Math.max(0, expected - b.wins - b.losses);
}

function row(k, v) { return "<tr><th style='width:38%'>" + esc(k) + "</th><td>" + esc(v) + "</td></tr>"; }
function bars(obj, elId, isWin) {
  var all = Object.keys(obj).map(function (k) { return [k, obj[k]]; })
    .sort(function (a, b) { return b[1] - a[1]; });
  var total = all.reduce(function (s, kv) { return s + kv[1]; }, 0);
  var entries = all.slice(0, 10);
  var el = document.getElementById(elId);
  if (!entries.length) { el.textContent = t("noData"); return; }
  var max = entries[0][1];
  el.innerHTML = entries.map(function (kv) {
    var pct = total ? Math.round(kv[1] / total * 100) : 0;
    return '<div class="bar-row"><span>' + esc(kimLabel(kv[0], isWin)) + '</span><span class="bar-track"><span class="bar-fill" style="display:block;width:' +
      Math.round(kv[1] / max * 100) + '%"></span></span><span class="num">' + kv[1] + " (" + pct + "%)</span></div>";
  }).join("");
}
function drawRankChart(hist) {
  var pts = hist.filter(function (b) { return b.rankValue; });
  var el = document.getElementById("rankChart");
  if (pts.length < 2) { el.textContent = t("noData"); return; }
  var W = 720, H = 300, L = 64, R = 12, T = 12, B = 30;
  var iw = W - L - R, ih = H - T - B;
  /* 縦軸は番付の「順位の並び」で等間隔にする（段ごとの100刻みのままだと、前頭内の上下が潰れて見えないため） */
  var OFF = [0, 0, 3, 7, 10, 13, 31, 45, 105, 185, 285];
  function ord(v) { return OFF[Math.floor(v / 100)] + (v % 100) - 1; }
  var vals = pts.map(function (p) { return ord(p.rankValue); });
  var minV = Math.min.apply(null, vals) - 2, maxV = Math.max.apply(null, vals) + 2;
  if (minV < 0) minV = 0;
  if (maxV - minV < 8) maxV = minV + 8;
  function X(i) { return L + (pts.length === 1 ? iw / 2 : iw * i / (pts.length - 1)); }
  function Y(v) { return T + ih * (v - minV) / (maxV - minV); }
  var DN = ["", "Yokozuna", "Ozeki", "Sekiwake", "Komusubi", "Maegashira", "Juryo", "Makushita", "Sandanme", "Jonidan", "Jonokuchi"];
  var span = maxV - minV, tickStep = 1;
  tickStep = span <= 12 ? 2 : span <= 30 ? 5 : span <= 60 ? 10 : span <= 120 ? 20 : 50;
  var s = '<svg class="chart" viewBox="0 0 ' + W + " " + H + '" role="img">';
  var lastTickY = null;
  for (var o = Math.ceil(minV); o <= maxV; o++) {
    var d = 1;
    while (d < 10 && o >= OFF[d + 1]) d++;
    var n = o - OFF[d] + 1, label = null;
    if (d <= 4) { if (n === 1) label = rankName(DN[d]); }
    else if (n === 1 || n % tickStep === 0) label = rankLabel(DN[d] + " " + n + " East");
    if (label === null) continue;
    if (lastTickY !== null && Y(o) - lastTickY < 18) continue;
    lastTickY = Y(o);
    s += '<line x1="' + L + '" y1="' + Y(o) + '" x2="' + (W - R) + '" y2="' + Y(o) + '" stroke="var(--grid)" stroke-width="1"/>';
    s += '<text x="' + (L - 5) + '" y="' + (Y(o) + 4) + '" text-anchor="end" font-size="10" fill="var(--muted)">' + esc(label) + "</text>";
  }
  var step = Math.max(1, Math.floor(pts.length / 8));
  pts.forEach(function (p, i) {
    if (i % step === 0 || i === pts.length - 1) {
      s += '<text x="' + X(i) + '" y="' + (H - 10) + '" text-anchor="middle" font-size="9" fill="var(--muted)">' + p.bashoId.slice(0, 4) + "/" + p.bashoId.slice(4) + "</text>";
    }
  });
  var line = pts.map(function (p, i) { return X(i).toFixed(1) + "," + Y(ord(p.rankValue)).toFixed(1); }).join(" ");
  s += '<polyline points="' + line + '" fill="none" stroke="var(--accent)" stroke-width="2"/>';
  var last = pts[pts.length - 1];
  s += '<circle cx="' + X(pts.length - 1) + '" cy="' + Y(ord(last.rankValue)) + '" r="3.5" fill="var(--accent)"/>';
  pts.forEach(function (p, i) {
    s += '<circle cx="' + X(i) + '" cy="' + Y(ord(p.rankValue)) + '" r="6" fill="transparent"><title>' +
      esc(bashoLabel(p.bashoId)) + " " + esc(rankLabel(p.rank)) + "</title></circle>";
  });
  s += "</svg>";
  el.innerHTML = s;
}

if (!id) {
  document.getElementById("rName").textContent = t("noData");
} else {
  fetchJson("data/rikishi_all.json").then(function (all) {
    var doc = all && all[id];
    if (!doc) {
      /* 束ねファイルに無いID＝従来の個別ファイル404と同じ表示にする */
      throw new Error(location.protocol === "file:"
        ? "Failed to fetch"
        : "404 data/rikishi/" + encodeURIComponent(id) + ".json");
    }
    return doc;
  }).then(function (doc) {
    var p = doc.profile, st = doc.stats;
    var short = (p.shikonaJp || "").split("　")[0].split("(")[0];
    document.getElementById("rName").textContent = short;
    document.title = short + " | SumoScope";
    (function () {
      var url = "https://daigorou-addon.github.io/sumo-scope/rikishi.html?id=" + encodeURIComponent(id);
      var d = short + "（" + rankLabelFull(p.currentRank) + "）の通算成績・番付推移・決まり手の傾向をグラフで確認できます。";
      function setM(sel, attr, v) { var el = document.querySelector(sel); if (el) el.setAttribute(attr, v); }
      setM('link[rel="canonical"]', "href", url);
      setM('meta[property="og:url"]', "content", url);
      setM('meta[property="og:title"]', "content", short + " | SumoScope");
      setM('meta[property="og:description"]', "content", d);
      setM('meta[name="description"]', "content", d);
    })();
    document.getElementById("rRank").textContent = rankLabelFull(p.currentRank) + "（" + (p.shikonaEn || "") + "）";
    var birth = (p.birthDate || "").slice(0, 10);
    document.getElementById("profileTable").innerHTML =
      row(t("currentRank"), rankLabelFull(p.currentRank)) +
      row(t("heya"), heyaLabel(p.heya)) +
      row(t("shusshin"), shusshinLabel(p.shusshin)) +
      row(t("birth"), birth) +
      row(t("height"), p.height ? p.height + " cm" : "") +
      row(t("weight"), p.weight ? p.weight + " kg" : "") +
      row(t("debut"), bashoLabel(p.debut));
    document.getElementById("statsTable").innerHTML =
      row(t("matches"), st.totalMatches) +
      row(t("totalWins"), st.totalWins) +
      row(t("totalLosses"), st.totalLosses) +
      row(t("totalAbsences"), st.totalAbsences) +
      row(t("yushoCount"), yushoText(st)) +
      row(t("bashoCount"), st.basho) +
      row(t("sansho") || "三賞", (st.sansho ? t("shukun") + " " + (st.sansho["Shukun-sho"] || 0) + " / " + t("kanto") + " " + (st.sansho["Kanto-sho"] || 0) + " / " + t("gino") + " " + (st.sansho["Gino-sho"] || 0) : ""));
    var aw = doc.awards;
    if (aw && ((aw.yusho && aw.yusho.length) || (aw.sansho && aw.sansho.length) || (aw.kinboshi && aw.kinboshi.length))) {
      var prizeJp = { "Shukun-sho": t("shukun"), "Kanto-sho": t("kanto"), "Gino-sho": t("gino") };
      var blocks = [];
      if (aw.yusho && aw.yusho.length) {
        blocks.push("<div><strong>" + esc(t("yusho")) + "（" + aw.yusho.length + "）</strong>：" +
          aw.yusho.map(function (y) {
            return esc(bashoLabel(y.bashoId)) + " " + esc(divLabel(y.division));
          }).join("、") + "</div>");
      }
      if (aw.sansho && aw.sansho.length) {
        blocks.push("<div><strong>" + esc(t("sansho")) + "（" + aw.sansho.length + "）</strong>：" +
          aw.sansho.map(function (s) {
            return esc(bashoLabel(s.bashoId)) + " " + esc(prizeJp[s.prize] || s.prize);
          }).join("、") + "</div>");
      }
      if (aw.kinboshi && aw.kinboshi.length) {
        blocks.push("<div><strong>" + esc(t("kinboshi")) + "（" + aw.kinboshi.length + "）</strong>：" +
          aw.kinboshi.map(function (k) {
            return esc(bashoLabel(k.bashoId)) + " " + starHtml(true) + " " + esc(k.opp);
          }).join("、") + "</div>");
      }
      document.getElementById("awardsBody").innerHTML = blocks.join("");
      document.getElementById("awardsWrap").style.display = "";
    }
    drawRankChart(doc.rankHistory);
    if (doc.historyNote && doc.historyNote.truncated) {
      document.getElementById("rankNote").textContent = t("histNote")
        .replace("{y}", doc.historyNote.from.slice(0, 4))
        .replace("{total}", doc.historyNote.totalBashoInMatches)
        .replace("{kept}", doc.historyNote.keptBasho);
    }
    var tb = document.querySelector("#bashoTable tbody");
    tb.innerHTML = doc.bashoResults.map(function (b) {
      var ab = bashoAbsences(b);
      var rec = b.wins + "–" + b.losses + (ab > 0 ? "–" + ab : "");
      if (b.playoff && b.playoff.length) {
        rec += '<div class="bz-meta">' + esc(t("playoffShort")) + "：" + b.playoff.map(function (p) {
          var win = p.result === "win";
          return starHtml(win) + " " + esc(p.opp) + "（" + esc(kimLabel(p.kimarite, win)) + "）";
        }).join("、") + "</div>";
      }
      return "<tr><td>" + esc(bashoLabel(b.bashoId)) + "</td><td>" + esc(divLabel(bashoDiv(b))) +
        "</td><td>" + esc(rankLabel(b.rank)) + '</td><td class="num">' + rec + "</td></tr>";
    }).join("");
    bars(doc.kimariteWin, "kimWin", true);
    bars(doc.kimariteLoss, "kimLoss", false);
  }).catch(function (err) {
    document.getElementById("rName").textContent = t("noData") + " (" + err.message + ")";
  });
}
