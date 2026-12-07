"use strict";
initChrome("banzuke");
var DIVS = ["makuuchi", "juryo", "makushita", "sandanme", "jonidan", "jonokuchi"];
var BZ = null;
var HST = null;
var TK = null;
var NAME_BY_ID = {};
var currentDiv = "makuuchi";

/* 取組データ（torikumi.json）から、その日の対戦相手の先入れを作る。
   段外対戦（十両力士が幕内で取る等）は取組が相手の段のフィードにだけ
   載るので、全段の取組をプールして力士ID→相手を引く。相手名は
   番付全段から作った ID→四股名マップで解決し、マップに無い相手は
   出さない。renderUnifiedTable の prefill 形式で返す。 */
function buildPrefill() {
  if (!TK || !TK.day || !TK.divisions) return null;
  var oppById = {};
  DIVS.forEach(function (dv) {
    (TK.divisions[dv] || []).forEach(function (m) {
      if (m.eastId != null && NAME_BY_ID[m.westId]) oppById[m.eastId] = { opp: m.westId, oppName: NAME_BY_ID[m.westId] };
      if (m.westId != null && NAME_BY_ID[m.eastId]) oppById[m.westId] = { opp: m.eastId, oppName: NAME_BY_ID[m.eastId] };
    });
  });
  return { day: TK.day, oppById: oppById };
}

/* フォールバック用：星取データが無い段のための従来のペア表 */
function cellHtml(e, isWest) {
  if (!e) return '<div class="bz-cell' + (isWest ? " west" : "") + '"></div>';
  var rec = e.wins + t("wins") + " " + e.losses + t("losses") + (e.absences ? " " + e.absences + t("absences") : "");
  return '<div class="bz-cell' + (isWest ? " west" : "") + '">' +
    '<span class="bz-name"><a href="rikishi.html?id=' + e.id + '">' + esc(e.shikona) + "</a></span>" +
    '<div class="bz-meta">' + rec + (e.prevRank ? " · " + moveHtml(e) : "") + "</div></div>";
}
function renderFallback(data) {
  var E = data.east, W = data.west;
  /* 一体化表と同じく、行はインデックスではなく rankValue で東西を組む。
     同じ側に同じ rankValue が2人いる場合は上書きせず、同ラベルの
     追加行として並べる（一体化表側と同じ堅牢化）。 */
  var eByVal = {}, wByVal = {}, valSet = {};
  E.forEach(function (x) { (eByVal[x.rankValue] = eByVal[x.rankValue] || []).push(x); valSet[x.rankValue] = true; });
  W.forEach(function (x) { (wByVal[x.rankValue] = wByVal[x.rankValue] || []).push(x); valSet[x.rankValue] = true; });
  var order = Object.keys(valSet).map(Number).sort(function (a, b) { return a - b; });
  var rows = '<div class="bz-row head"><div class="bz-cell">' + esc(t("east")) + '</div>' +
    '<div class="bz-rank"></div><div class="bz-cell west">' + esc(t("west")) + "</div></div>";
  for (var i = 0; i < order.length; i++) {
    var es = eByVal[order[i]] || [], ws = wByVal[order[i]] || [];
    var nPair = Math.max(es.length, ws.length);
    for (var k = 0; k < nPair; k++) {
      var e = es[k] || null, w = ws[k] || null;
      rows += '<div class="bz-row">' + cellHtml(e, false) +
        '<div class="bz-rank">' + (e ? esc(rankLabel(e.rank)) : (w ? esc(rankLabel(w.rank)) : "")) + "</div>" +
        cellHtml(w, true) + "</div>";
    }
  }
  document.getElementById("bzBody").innerHTML = rows;
}
function render(div) {
  currentDiv = div;
  var tabs = document.querySelectorAll("#divTabs button");
  tabs.forEach(function (b) { b.classList.toggle("current", b.getAttribute("data-div") === div); });
  var data = BZ[div];
  var wrap = document.getElementById("bzWrap");
  var fallback = document.getElementById("bzBody");
  var notes = document.getElementById("bzNotes");
  if (!data) {
    wrap.style.display = "none";
    fallback.style.display = "";
    fallback.innerHTML = "<div style='padding:12px;'>" + t("noData") + "</div>";
    notes.innerHTML = "";
    return;
  }
  var hstDiv = HST && HST.divisions ? HST.divisions[div] : null;
  if (hstDiv) {
    /* 番付＋星取の一体化表（新聞式）。全段に星取データがある */
    wrap.style.display = "";
    fallback.style.display = "none";
    renderUnifiedTable(document.getElementById("bzTable"), notes, data, hstDiv, buildPrefill());
  } else {
    wrap.style.display = "none";
    fallback.style.display = "";
    notes.innerHTML = "";
    renderFallback(data);
  }
}
Promise.all([fetchJson("data/banzuke.json"), fetchJson("data/basho.json"), fetchJson("data/hoshitori.json"),
  fetchJson("data/torikumi.json").catch(function () { return null; })])
  .then(function (res) {
    BZ = res[0];
    HST = res[2];
    TK = res[3];
    DIVS.forEach(function (d) {
      if (!BZ[d]) return;
      ["east", "west"].forEach(function (s) {
        (BZ[d][s] || []).forEach(function (e) { NAME_BY_ID[e.id] = e.shikona; });
      });
    });
    document.getElementById("bzBasho").textContent = bashoLabel(res[1].date);
    var tabsHtml = "";
    DIVS.forEach(function (d) {
      if (BZ[d]) tabsHtml += '<button type="button" data-div="' + d + '">' + divLabel(d) + "</button>";
    });
    var tabsEl = document.getElementById("divTabs");
    tabsEl.innerHTML = tabsHtml;
    tabsEl.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () { render(b.getAttribute("data-div")); });
    });
    var initial = new URLSearchParams(location.search).get("div");
    render(DIVS.indexOf(initial) >= 0 && BZ[initial] ? initial : "makuuchi");
  })
  .catch(function (err) {
    document.getElementById("bzBody").style.display = "";
    document.getElementById("bzWrap").style.display = "none";
    document.getElementById("bzBody").innerHTML = "<div style='padding:12px;'>" + t("noData") + " (" + esc(err.message) + ")</div>";
  });
