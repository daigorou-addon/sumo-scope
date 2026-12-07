"use strict";
initChrome("index");
/* 1位の金だけはテーマ対応（style.css の --race1。ライトでは濃い金）。
   2位以下は両テーマで視認できるため固定色のまま。 */
var RACE_COLORS = ["#d9a441", "#e5484d", "#4caf7d", "#5b8def", "#b07fe8"];
function raceColor(idx) {
  return idx === 0 ? "var(--race1)" : RACE_COLORS[idx % RACE_COLORS.length];
}

function nameLink(id, name) {
  return '<a href="rikishi.html?id=' + id + '">' + esc(name) + "</a>";
}
function recordText(e) {
  var s = e.wins + t("wins") + " " + e.losses + t("losses");
  if (e.absences) s += " " + e.absences + t("absences");
  return s;
}
/* 星取表は番付と一体化した新聞式の表（幕内）で出す。描画は common.js の
   renderUnifiedTable が担当（番付ページと共通）。 */

Promise.all([fetchJson("data/basho.json"), fetchJson("data/banzuke.json"), fetchJson("data/race.json"), fetchJson("data/hoshitori.json")])
  .then(function (res) {
    var basho = res[0], banzuke = res[1], race = res[2];
    var hoshitori = res[3];
    document.getElementById("bashoTitle").textContent = bashoLabel(basho.date);
    var sd = basho.startDate.slice(0, 10), ed = basho.endDate.slice(0, 10);
    document.getElementById("bashoDates").textContent = sd + " – " + ed;

    /* basho state (written by fetch_data.py): finished / live / upcoming.
       Older data without the fields is treated as finished, 15 days. */
    var status = basho.status || "finished";
    var daysDone = typeof basho.daysCompleted === "number" ? basho.daysCompleted : 15;
    /* 終了済み以外（開催中・開催前）は優勝・三賞の欄ごと隠す。状態は日付の行に出す。 */
    var finished = status === "finished";
    var heading = document.getElementById("resultsHeading");
    var card = document.getElementById("resultsCard");
    if (heading) heading.style.display = finished ? "" : "none";
    if (card) card.style.display = finished ? "" : "none";
    if (!finished) {
      var st = status === "live" ? t("liveHeading").replace("{d}", daysDone) : t("upcomingHeading");
      document.getElementById("bashoDates").textContent = sd + " – " + ed + "　" + st;
    }
    /* 星取表は終了済みのときだけトップに出す。開催中・開催前は見出しごと隠し、
       描画もしない（星取表は番付ページの一体化表で見られる）。 */
    var hstHeading = document.getElementById("hoshitoriHeading");
    var hstCard = document.getElementById("hoshitoriCard");
    if (hstHeading) hstHeading.style.display = finished ? "" : "none";
    if (hstCard) hstCard.style.display = finished ? "" : "none";

    /* 今日の取組（開催中のみ・幕内と十両）。data/torikumi.json が無い／空なら出さない。 */
    if (status === "live") {
      fetchJson("data/torikumi.json").then(function (tk) {
        var byId = {};
        ["makuuchi", "juryo"].forEach(function (dv) {
          ["east", "west"].forEach(function (s) {
            (banzuke[dv] && banzuke[dv][s] || []).forEach(function (e) { byId[e.id] = e; });
          });
        });
        function side(id, cls, winnerId) {
          var e = byId[id];
          if (!e) return "<div class='tk-side " + cls + "'>" + esc(String(id)) + "</div>";
          var win = winnerId != null && winnerId === id ? " win" : "";
          var inner = esc(e.shikona);
          if (win) {
            /* 勝者の印は白星と同じ丸（.star-w）を名前の横に置く（東は前、西は後） */
            var disc = "<span class='star star-w tk-disc'></span>";
            inner = cls === "west" ? inner + disc : disc + inner;
          }
          return "<div class='tk-side " + cls + win + "'><a href=\"rikishi.html?id=" + id + "\">" + inner + "</a>" +
            "<span class='tk-rank'>" + esc(rankLabelFull(e.rank)) + "</span></div>";
        }
        var html = "";
        ["makuuchi", "juryo"].forEach(function (dv) {
          var list = tk && tk.divisions && tk.divisions[dv];
          if (!list || !list.length) return;
          html += "<div class='tk-div'>" + esc(divLabel(dv)) + "</div>";
          list.forEach(function (m) {
            var mid = m.winnerId != null && m.kimarite ? esc(kimLabel(m.kimarite, true)) : "vs";
            html += "<div class='tk-row'>" + side(m.eastId, "east", m.winnerId) +
              "<div class='tk-vs'>" + mid + "</div>" + side(m.westId, "west", m.winnerId) + "</div>";
          });
        });
        if (!html) return;
        document.getElementById("torikumiHeading").textContent = t("torikumiHeading").replace("{d}", tk.day);
        document.getElementById("torikumiCard").innerHTML = html;
        document.getElementById("torikumiBox").style.display = "";
      }).catch(function () { /* 取組データなし：欄は出さない */ });
    }

    var prizeName = { "Shukun-sho": t("shukun"), "Kanto-sho": t("kanto"), "Gino-sho": t("gino") };
    document.getElementById("yushoList").innerHTML = basho.yusho.map(function (y) {
      var nm = y.shikonaJp.split("　")[0].split("(")[0];
      return "<li><span class='badge'>" + esc(divLabel(y.type)) + "</span>" +
        nameLink(y.rikishiId, nm) + "</li>";
    }).join("");
    document.getElementById("sanshoList").innerHTML = basho.specialPrizes.map(function (p) {
      var nm = p.shikonaJp.split("　")[0].split("(")[0];
      return "<li><span class='badge sub'>" + esc(prizeName[p.type] || p.type) + "</span>" +
        nameLink(p.rikishiId, nm) + "</li>";
    }).join("");

    /* race chart: top 5 makuuchi by wins so far. Works for a basho in
       progress too: each series is cut at the last completed day, so
       nothing is drawn (or NaN'd) for days not yet wrestled. */
    var mk = race.divisions.makuuchi || {};
    var entries = Object.keys(mk).map(function (id) {
      var arr = (mk[id] || []).slice(0, Math.max(0, daysDone));
      return { id: +id, wins: arr, final: arr.length ? arr[arr.length - 1] : 0 };
    }).sort(function (a, b) { return b.final - a.final; }).slice(0, 5);
    var nameById = {};
    ["east", "west"].forEach(function (s) {
      banzuke.makuuchi[s].forEach(function (e) { nameById[e.id] = e.shikona; });
    });
    if (daysDone > 0 && entries.length) drawRace(entries, nameById, daysDone);
    else {
      document.getElementById("raceChart").innerHTML = "<div class='sub'>" + t("noData") + "</div>";
      document.getElementById("raceLegend").innerHTML = "";
    }

    /* unified banzuke + hoshitori table (makuuchi), newspaper style.
       Finished basho only: on live/upcoming the section is hidden above
       and the table is not rendered at all. */
    if (finished) {
      renderUnifiedTable(
        document.getElementById("uTable"),
        document.getElementById("uNotes"),
        banzuke.makuuchi,
        hoshitori && hoshitori.divisions ? hoshitori.divisions.makuuchi : null
      );
    }
  })
  .catch(function (err) {
    document.getElementById("yushoList").innerHTML = "<li>" + t("noData") + " (" + esc(err.message) + ")</li>";
  });

function drawRace(entries, nameById, daysDone) {
  var W = 720, H = 300, L = 34, R = 10, T = 12, B = 26;
  var iw = W - L - R, ih = H - T - B;
  var lastIdx = Math.max(0, Math.min(15, daysDone) - 1);
  var maxW = 0;
  entries.forEach(function (e) { maxW = Math.max(maxW, e.final); });
  maxW = Math.max(maxW, 1);
  function X(d) { return L + (iw * d) / 14; }
  function Y(v) { return T + ih - (ih * v) / maxW; }
  var s = '<svg class="chart" viewBox="0 0 ' + W + " " + H + '" role="img">';
  for (var g = 0; g <= maxW; g++) {
    s += '<line x1="' + L + '" y1="' + Y(g) + '" x2="' + (W - R) + '" y2="' + Y(g) + '" stroke="var(--grid)" stroke-width="1"/>';
    s += '<text x="' + (L - 5) + '" y="' + (Y(g) + 4) + '" text-anchor="end" font-size="10" fill="var(--muted)">' + g + "</text>";
  }
  for (var d = 0; d < 15; d++) {
    s += '<text x="' + X(d) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="10" fill="var(--muted)">' + (d + 1) + "</text>";
  }
  entries.forEach(function (e, idx) {
    var c = raceColor(idx);
    var pts = e.wins.map(function (v, d) { return X(d).toFixed(1) + "," + Y(v).toFixed(1); }).join(" ");
    s += '<polyline points="' + pts + '" fill="none" stroke="' + c + '" stroke-width="2"/>';
    s += '<circle cx="' + X(lastIdx) + '" cy="' + Y(e.final) + '" r="3.5" fill="' + c + '"/>';
  });
  s += "</svg>";
  document.getElementById("raceChart").innerHTML = s;
  document.getElementById("raceLegend").innerHTML = entries.map(function (e, idx) {
    return "<span><i style='background:" + raceColor(idx) + "'></i>" +
      esc(nameById[e.id] || e.id) + " " + e.final + t("wins") + "</span>";
  }).join("");
}
