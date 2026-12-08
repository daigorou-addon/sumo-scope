"use strict";
/* SumoScope common: theme, language (ja/en/mn/es), helpers */
var I18N = {
  ja: {
    tagline: "番付と星の動きが、グラフで全部見える",
    navTop: "トップ", navBanzuke: "番付・星取表",
    torikumiHeading: "{d}日目の取組", lastResults: "前場所の結果", liveHeading: "開催中（{d}日目まで）", upcomingHeading: "開催前",
    yusho: "優勝", sansho: "三賞",
    shukun: "殊勲賞", kanto: "敢闘賞", gino: "技能賞",
    race: "優勝争い（幕内）", raceNote: "日ごとの累計勝ち数（上位5人）",
    hoshitori: "星取表", wins: "勝", losses: "敗", absences: "休",
    rikishiCol: "力士", playoff: "優勝決定戦", playoffShort: "決定戦",
    fusenWin: "不戦勝", fusenLoss: "不戦敗",
    hstLegend: "○=勝ち ●=負け 休=休場 不=不戦勝・不戦敗。各マスの縦書きは対戦相手",
    east: "東", west: "西",
    banzukeTitle: "番付", prevBasho: "前場所",
    profile: "プロフィール", awards: "受賞歴", kinboshi: "金星",
    heya: "部屋", shusshin: "出身地", birth: "生年月日",
    height: "身長", weight: "体重", debut: "初土俵", currentRank: "現在の番付",
    career: "通算成績", matches: "試合数", totalWins: "勝", totalLosses: "敗",
    totalAbsences: "休場", yushoCount: "優勝回数", bashoCount: "出場場所数",
    rankHistory: "番付推移", bashoResults: "場所ごとの成績",
    kimWin: "勝った決まり手", kimLoss: "負けた決まり手",
    thBasho: "場所", thDivision: "段", thRank: "番付", thRecord: "勝–敗–休",
    day: "日目", backTop: "← トップへ戻る", backBanzuke: "← 番付・星取表へ戻る",
    loading: "読み込み中…", noData: "データがありません",
    terms: "利用規約", privacy: "プライバシーポリシー",
    footText: "SumoScopeは、大相撲の番付・取組結果をグラフで見やすくまとめた個人運営の非公式サイトです。日本相撲協会とは関係ありません。",
    sitemapNote: "データは定期的に更新しています。",
    histNote: "※ {y}年以降＋初土俵場所のみ表示（全{total}場所中{kept}場所）"
  },
  en: {
    tagline: "Rankings and win charts for every sumo tournament",
    navTop: "Top", navBanzuke: "Banzuke & Results",
    torikumiHeading: "Day {d} bouts", lastResults: "Last tournament results", liveHeading: "In progress (through day {d})", upcomingHeading: "Not yet started",
    yusho: "Champion", sansho: "Special prizes",
    shukun: "Outstanding Performance", kanto: "Fighting Spirit", gino: "Technique",
    race: "Title race (Makuuchi)", raceNote: "Cumulative wins by day (top 5)",
    hoshitori: "Win-loss table", wins: "W", losses: "L", absences: "abs.",
    rikishiCol: "Rikishi", playoff: "Championship playoff", playoffShort: "Playoff",
    fusenWin: "Win by default", fusenLoss: "Loss by default",
    hstLegend: "○=win ●=loss, 休=absent, 不=win/loss by default. Vertical text in each cell is the opponent",
    east: "East", west: "West",
    banzukeTitle: "Banzuke (rankings)", prevBasho: "prev.",
    profile: "Profile", awards: "Honours", kinboshi: "Kinboshi (gold stars)",
    heya: "Stable", shusshin: "From", birth: "Born",
    height: "Height", weight: "Weight", debut: "Debut", currentRank: "Current rank",
    career: "Career record", matches: "Matches", totalWins: "Wins", totalLosses: "Losses",
    totalAbsences: "Absences", yushoCount: "Championships", bashoCount: "Tournaments",
    rankHistory: "Rank history", bashoResults: "Results by tournament",
    kimWin: "Winning techniques", kimLoss: "Losing techniques",
    thBasho: "Tournament", thDivision: "Division", thRank: "Rank", thRecord: "W–L–Abs",
    day: "Day", backTop: "← Back to top", backBanzuke: "← Back to banzuke & results",
    loading: "Loading…", noData: "No data",
    terms: "Terms", privacy: "Privacy",
    footText: "SumoScope is an unofficial, personally run site that visualises sumo rankings and results in charts. It is not affiliated with the Japan Sumo Association.",
    sitemapNote: "Data is updated periodically.",
    histNote: "* Showing tournaments from {y} onward plus the debut tournament ({kept} of {total})"
  },
  mn: {
    tagline: "Бантзүкэ болон давсан унасан дүн бүрийг графикаар",
    navTop: "Нүүр хуудас", navBanzuke: "Бантзүкэ ба дүн",
    torikumiHeading: "{d}-р өдрийн барилдаан", lastResults: "Өмнөх тэмцээний дүн", liveHeading: "Үргэлжилж байна ({d} дэх өдөр хүртэл)", upcomingHeading: "Эхлээгүй байна",
    yusho: "Түрүү", sansho: "Гурван шагнал",
    shukun: "Гарамгай шагнал", kanto: "Дайчин шагнал", gino: "Уран чадварын шагнал",
    race: "Түрүүний өрсөлдөөн (Макүүчи)", raceNote: "Өдөр бүрийн нийлбэр давсан тоо (эхний 5)",
    hoshitori: "Дүнгийн хүснэгт", wins: "Давсан", losses: "Унасан", absences: "Өнжсөн",
    rikishiCol: "Бөх", playoff: "Түрүүний шийдвэрлэх барилдаан", playoffShort: "Шийдвэрлэх",
    fusenWin: "Өрсөлдөгчгүй давсан", fusenLoss: "Өрсөлдөгчгүй унасан",
    hstLegend: "○=давсан ●=унасан, 休=өнжсөн, 不=өрсөлдөгчгүй давсан/унасан. Нүд бүрийн босоо бичиг нь өрсөлдөгч",
    east: "Дорнод", west: "Өрнөд",
    banzukeTitle: "Бантзүкэ", prevBasho: "өмнөх",
    profile: "Танилцуулга", awards: "Шагнал", kinboshi: "Алтан од (кинбоши)",
    heya: "Дэвжээ", shusshin: "Төрсөн нутаг", birth: "Төрсөн огноо",
    height: "Өндөр", weight: "Жин", debut: "Анхны тэмцээн", currentRank: "Одоогийн чансаа",
    career: "Нийт үзүүлэлт", matches: "Барилдаан", totalWins: "Давсан", totalLosses: "Унасан",
    totalAbsences: "Өнжсөн", yushoCount: "Түрүүлсэн тоо", bashoCount: "Тэмцээний тоо",
    rankHistory: "Чансааны өөрчлөлт", bashoResults: "Тэмцээн бүрийн дүн",
    kimWin: "Давсан мэх", kimLoss: "Унасан мэх",
    thBasho: "Тэмцээн", thDivision: "Зиндаа", thRank: "Чансаа", thRecord: "Давсан-Унасан-Тасалсан",
    day: "дахь өдөр", backTop: "← Нүүр хуудас руу", backBanzuke: "← Бантзүкэ ба дүн руу",
    loading: "Ачаалж байна…", noData: "Мэдээлэл алга",
    terms: "Үйлчилгээний нөхцөл", privacy: "Нууцлалын бодлого",
    footText: "SumoScope нь сүмогийн чансаа болон тэмцээний дүнг графикаар харуулдаг хувийн, албан бус сайт юм. Японы сүмогийн холбоотой хамааралгүй.",
    sitemapNote: "Мэдээллийг тогтмол шинэчилдэг.",
    histNote: "* {y} оноос хойших болон анхны тэмцээнийг харуулав (нийт {total}-аас {kept})"
  },
  es: {
    tagline: "El banzuke y los resultados de cada torneo de sumo, en gráficos",
    navTop: "Inicio", navBanzuke: "Banzuke y resultados",
    torikumiHeading: "Combates del día {d}", lastResults: "Resultados del último torneo", liveHeading: "En curso (hasta el día {d})", upcomingHeading: "Aún no ha comenzado",
    yusho: "Campeón", sansho: "Premios especiales",
    shukun: "Rendimiento destacado", kanto: "Espíritu de lucha", gino: "Técnica",
    race: "Lucha por el título (Makuuchi)", raceNote: "Victorias acumuladas por día (top 5)",
    hoshitori: "Tabla de resultados", wins: "V", losses: "D", absences: "aus.",
    rikishiCol: "Luchador", playoff: "Desempate por el título", playoffShort: "Desempate",
    fusenWin: "Victoria por incomparecencia", fusenLoss: "Derrota por incomparecencia",
    hstLegend: "○=victoria ●=derrota, 休=ausencia, 不=victoria/derrota por incomparecencia. El texto vertical de cada celda es el rival",
    east: "Este", west: "Oeste",
    banzukeTitle: "Banzuke", prevBasho: "ant.",
    profile: "Perfil", awards: "Palmarés", kinboshi: "Kinboshi (estrellas doradas)",
    heya: "Heya (escuela)", shusshin: "Origen", birth: "Nacimiento",
    height: "Altura", weight: "Peso", debut: "Debut", currentRank: "Rango actual",
    career: "Historial", matches: "Combates", totalWins: "Victorias", totalLosses: "Derrotas",
    totalAbsences: "Ausencias", yushoCount: "Campeonatos", bashoCount: "Torneos",
    rankHistory: "Evolución del rango", bashoResults: "Resultados por torneo",
    kimWin: "Técnicas ganadoras", kimLoss: "Técnicas perdedoras",
    thBasho: "Torneo", thDivision: "División", thRank: "Rango", thRecord: "V–D–Aus",
    day: "Día", backTop: "← Volver al inicio", backBanzuke: "← Volver al banzuke y resultados",
    loading: "Cargando…", noData: "Sin datos",
    terms: "Términos", privacy: "Privacidad",
    footText: "SumoScope es un sitio personal y no oficial que muestra el banzuke y los resultados del sumo en gráficos. No está afiliado a la Asociación Japonesa de Sumo.",
    sitemapNote: "Los datos se actualizan periódicamente.",
    histNote: "* Se muestran los torneos desde {y} y el de debut ({kept} de {total})"
  }
};
var LANGS = ["ja", "en", "mn", "es"];
function getLang() {
  var l = "ja";
  try { l = localStorage.getItem("sumoscope_lang") || "ja"; } catch (e) {}
  return LANGS.indexOf(l) >= 0 ? l : "ja";
}
function t(key) {
  var l = getLang();
  return (I18N[l] && I18N[l][key]) || I18N.ja[key] || key;
}
function applyI18n() {
  var els = document.querySelectorAll("[data-i18n]");
  for (var i = 0; i < els.length; i++) {
    els[i].textContent = t(els[i].getAttribute("data-i18n"));
  }
  document.documentElement.lang = getLang();
}
function initChrome(current) {
  var sel = document.getElementById("langSel");
  if (sel) {
    sel.value = getLang();
    sel.addEventListener("change", function () {
      try { localStorage.setItem("sumoscope_lang", sel.value); } catch (e) {}
      location.reload();
    });
  }
  var btn = document.getElementById("themeBtn");
  function paintBtn() {
    /* MLBScopeJAPAN theme.js と同一ロジック：今のテーマのマークを出す
       （ライト表示中は「☀」、ダーク表示中は「☾」） */
    var th = document.documentElement.getAttribute("data-theme") || "dark";
    btn.textContent = th === "light" ? "☀" : "☾";
  }
  if (btn) {
    paintBtn();
    btn.addEventListener("click", function () {
      var th = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", th);
      try { localStorage.setItem("sumoscope_theme", th); } catch (e) {}
      paintBtn();
    });
  }
  applyI18n();
  var tk = { banzuke: "banzukeTitle", terms: "terms", privacy: "privacy" }[current];
  if (tk) document.title = t(tk) + " | SumoScope";
}
/* rank string "Maegashira 16 East" -> Japanese label "前頭16枚目" (rank names stay Japanese in all languages) */
var RANK_JP = {
  Yokozuna: "横綱", Ozeki: "大関", Sekiwake: "関脇", Komusubi: "小結",
  Maegashira: "前頭", Juryo: "十両", Makushita: "幕下", Sandanme: "三段目",
  Jonidan: "序二段", Jonokuchi: "序ノ口"
};
var MAIME = { Maegashira: 1, Juryo: 1, Makushita: 1, Sandanme: 1, Jonidan: 1, Jonokuchi: 1 };
function rankLabel(rankStr) {
  if (!rankStr) return "";
  var m = rankStr.match(/^([A-Za-z]+)\s+(\d+)/);
  if (!m || !RANK_JP[m[1]]) return rankStr;
  var base = RANK_JP[m[1]];
  if (MAIME[m[1]]) return base + m[2] + "枚目";
  return base;
}
function rankName(en) { return RANK_JP[en] || en; }
function divLabel(k) {
  if (!k) return "";
  return DIV_JP[k] || k;
}
var DIV_JP = {
  makuuchi: "幕内", juryo: "十両", makushita: "幕下",
  sandanme: "三段目", jonidan: "序二段", jonokuchi: "序ノ口",
  Makuuchi: "幕内", Juryo: "十両", Makushita: "幕下",
  Sandanme: "三段目", Jonidan: "序二段", Jonokuchi: "序ノ口"
};
/* 決まり手の日本語名辞書（Sumo-APIのローマ字キー -> 日本語）。
   辞書に無いものはローマ字のまま返す。fusen は勝敗で表示を変える。 */
var KIMARITE_JP = {
  oshidashi: "押し出し", yorikiri: "寄り切り", hatakikomi: "はたき込み",
  tsukiotoshi: "突き落とし", uwatenage: "上手投げ", yoritaoshi: "寄り倒し",
  tsukidashi: "突き出し", oshitaoshi: "押し倒し", okuridashi: "送り出し",
  hikiotoshi: "引き落とし", shitatenage: "下手投げ", sukuinage: "掬い投げ",
  uwatedashinage: "上手出し投げ", katasukashi: "肩透かし", kotenage: "小手投げ",
  shitatedashinage: "下手出し投げ", tsukitaoshi: "突き倒し", okuritaoshi: "送り倒し",
  sotogake: "外掛け", tottari: "とったり", abisetaoshi: "浴びせ倒し",
  hikkake: "引っ掛け", uwatehineri: "上手捻り", kirikaeshi: "切り返し",
  kimedashi: "極め出し", shitatehineri: "下手捻り", kubinage: "首投げ",
  watashikomi: "渡し込み", ashitori: "足取り", utchari: "うっちゃり",
  tsuridashi: "吊り出し", okurinage: "送り投げ", kakenage: "掛け投げ",
  kekaeshi: "蹴返し", kainahineri: "腕捻り", uchigake: "内掛け",
  makiotoshi: "巻き落とし", uchimuso: "内無双", okurihikiotoshi: "送り引き落とし",
  kubihineri: "首捻り", amiuchi: "網打ち", komatasukui: "小股掬い",
  nimaigeri: "二枚蹴り", sakatottari: "逆とったり", tokkurinage: "徳利投げ",
  tsuriotoshi: "吊り落とし", okuritsuridashi: "送り吊り出し",
  okuritsuriotoshi: "送り吊り落とし", okurigake: "送り掛け",
  kawazugake: "河津掛け", ketaguri: "蹴手繰り", kimetaoshi: "極め倒し",
  koshinage: "腰投げ", kotehineri: "小手捻り", osakate: "大逆手",
  sabaori: "鯖折り", sotokomata: "外小股", susoharai: "裾払い",
  susotori: "裾取り", tasukizori: "襷反り", tsutaezori: "伝え反り",
  waridashi: "割り出し", zubuneri: "頭捻り", harimanage: "波離間投げ",
  ipponzeoi: "一本背負い", izori: "居反り", chongake: "ちょん掛け",
  gasshohineri: "合掌捻り", ushiromotare: "後ろもたれ", hansoku: "反則",
  isamiashi: "勇み足", fumidashi: "踏み出し", tsukite: "突き手",
  tsukihiza: "突き膝", koshikudake: "腰砕け", unknown: "不明"
};
function kimLabel(kim, isWin) {
  if (kim === "fusen") return isWin ? t("fusenWin") : t("fusenLoss");
  return KIMARITE_JP[kim] || kim || "";
}
/* 部屋名の日本語辞書（Sumo-APIのローマ字 -> 日本語）。
   現在の全45部屋を網羅（2026年11月場所時点の協会公式一覧と照合済み）。
   辞書に無い部屋はローマ字のまま返す。 */
var HEYA_JP = {
  Ajigawa: "安治川", Arashio: "荒汐", Asahiyama: "朝日山", Asakayama: "浅香山",
  Dewanoumi: "出羽海", Fujishima: "藤島", Futagoyama: "二子山", Hakkaku: "八角",
  Hanaregoma: "放駒", Hidenoyama: "秀ノ山", Ikazuchi: "雷", Isegahama: "伊勢ヶ濱",
  Isenoumi: "伊勢ノ海", Kasugano: "春日野", Kataonami: "片男波", Kise: "木瀬",
  Kokonoe: "九重", Minato: "湊", Minatogawa: "湊川", Musashigawa: "武蔵川",
  Nakamura: "中村", Naruto: "鳴戸", Nishiiwa: "西岩", Nishikido: "錦戸",
  Oshima: "大島",
  Nishonoseki: "二所ノ関", Oitekaze: "追手風", Onomatsu: "阿武松", Onoe: "尾上",
  Otake: "大嶽", Otowayama: "音羽山", Oshiogawa: "押尾川", Sadogatake: "佐渡ヶ嶽",
  Sakaigawa: "境川", Shibatayama: "芝田山", Shikihide: "式秀", Shikoroyama: "錣山",
  Tagonoura: "田子ノ浦", Takadagawa: "高田川", Takasago: "高砂", Takekuma: "武隈",
  Tamanoi: "玉ノ井", Tatsunami: "立浪", Tokitsukaze: "時津風", Yamahibiki: "山響"
};
function heyaLabel(h) {
  if (!h) return "";
  if (getLang() === "ja" && HEYA_JP[h]) return HEYA_JP[h] + "部屋";
  return h;
}
/* 番付のフル表記（東／西つき）。例 "Yokozuna 1 East" -> "東横綱"、
   "Maegashira 3 West" -> "西前頭3枚目" */
function rankLabelFull(rankStr) {
  if (!rankStr) return "";
  var isE = /East\s*$/.test(rankStr), isW = /West\s*$/.test(rankStr);
  var side = isE ? "東" : (isW ? "西" : "");
  return side + rankLabel(rankStr);
}
/* 出身地の日本語化辞書。都道府県・国名は全件、市町村は主要なものから。
   辞書に無い部分は推測で漢字を当てず、ローマ字のまま残す。 */
var PREF_JP = {
  Hokkaido: "北海道", Aomori: "青森県", Iwate: "岩手県", Miyagi: "宮城県",
  Akita: "秋田県", Yamagata: "山形県", Fukushima: "福島県", Ibaraki: "茨城県",
  Tochigi: "栃木県", Gunma: "群馬県", Saitama: "埼玉県", Chiba: "千葉県",
  Tokyo: "東京都", Kanagawa: "神奈川県", Niigata: "新潟県", Toyama: "富山県",
  Ishikawa: "石川県", Fukui: "福井県", Yamanashi: "山梨県", Nagano: "長野県",
  Gifu: "岐阜県", Shizuoka: "静岡県", Aichi: "愛知県", Mie: "三重県",
  Shiga: "滋賀県", Kyoto: "京都府", Osaka: "大阪府", Hyogo: "兵庫県",
  Nara: "奈良県", Wakayama: "和歌山県", Tottori: "鳥取県", Shimane: "島根県",
  Okayama: "岡山県", Hiroshima: "広島県", Yamaguchi: "山口県", Tokushima: "徳島県",
  Kagawa: "香川県", Ehime: "愛媛県", Kochi: "高知県", Fukuoka: "福岡県",
  Saga: "佐賀県", Nagasaki: "長崎県", Kumamoto: "熊本県", Oita: "大分県",
  Miyazaki: "宮崎県", Kagoshima: "鹿児島県", Okinawa: "沖縄県"
};
var REGION_JP = {
  Mongolia: "モンゴル", Ulaanbaatar: "ウランバートル", "Töv": "トゥブ県",
  Uvs: "ウブス県", Bayankhongor: "バヤンホンゴル", Ulaangom: "ウラーンゴム",
  Kazakhstan: "カザフスタン", Almaty: "アルマトイ", Russia: "ロシア",
  Ukraine: "ウクライナ", "Vinnytsia Oblast": "ヴィーンヌィツャ州",
  "Zaporizhia Oblast": "ザポリージャ州", China: "中国",
  "Inner Mongolia": "内モンゴル", Philippines: "フィリピン",
  "Province of Laguna": "ラグナ州", America: "アメリカ", UK: "イギリス"
};
var CITY_JP = {
  "Toyama-shi": "富山市", "Kurayoshi-shi": "倉吉市", "Goshogawara-shi": "五所川原市",
  "Kashiwa-shi": "柏市", "Asaka-shi": "朝霞市", "Fukushima-shi": "福島市",
  "Kofu-shi": "甲府市", "Matsudo-shi": "松戸市", "Koshigaya-shi": "越谷市",
  "Hirado-shi": "平戸市", "Neyagawa-shi": "寝屋川市", "Kanazawa-shi": "金沢市",
  "Uto-shi": "宇土市", "Yaizu-shi": "焼津市", "Kumamoto-shi": "熊本市",
  "Towada-shi": "十和田市", "Tsuchiura-shi": "土浦市", "Sakata-shi": "酒田市",
  "Uruma-shi": "うるま市", "Atami-shi": "熱海市", "Higashimurayama-shi": "東村山市",
  "Seiyo-shi": "西予市", "Kurihara-shi": "栗原市", "Sukagawa-shi": "須賀川市",
  "Kawasaki-shi": "川崎市", "Tachikawa-shi": "立川市", "Ichikawa-shi": "市川市",
  "Naha-shi": "那覇市", "Shijonawate-shi": "四條畷市", "Utsunomiya-shi": "宇都宮市",
  "Kyoto-shi": "京都市", "Osaka-shi": "大阪市", "Morioka-shi": "盛岡市",
  "Mito-shi": "水戸市", "Nishinoomote-shi": "西之表市", "Isahaya-shi": "諫早市",
  "Yatsushiro-shi": "八代市", "Shima-shi": "志摩市", "Nishio-shi": "西尾市",
  "Yokohama-shi": "横浜市", "Iruma-shi": "入間市", "Soka-shi": "草加市",
  "Ise-shi": "伊勢市", "Nago-shi": "名護市", "Himeji-shi": "姫路市",
  "Higashihiroshima-shi": "東広島市", "Itoigawa-shi": "糸魚川市", "Konan-shi": "江南市",
  "Kochi-shi": "高知市", "Tatsuno-shi": "たつの市", "Aso-shi": "阿蘇市",
  "Daito-shi": "大東市", "Takasago-shi": "高砂市", "Otsu-shi": "大津市",
  "Kinokawa-shi": "紀の川市", "Gifu-shi": "岐阜市", "Ogaki-shi": "大垣市",
  "Yubari-shi": "夕張市", "Hita-shi": "日田市", "Sado-shi": "佐渡市",
  "Onojo-shi": "大野城市", "Miyakojima-shi": "宮古島市", "Takamatsu-shi": "高松市",
  "Hachimantai-shi": "八幡平市", "Matsuyama-shi": "松山市", "Omura-shi": "大村市",
  "Mishima-shi": "三島市", "Kakogawa-shi": "加古川市", "Hakui-shi": "羽咋市",
  "Ichinomiya-shi": "一宮市", "Kawaguchi-shi": "川口市", "Kamogawa-shi": "鴨川市",
  "Fukutsu-shi": "福津市", "Kiyosu-shi": "清須市", "Iwakuni-shi": "岩国市",
  "Okinawa-shi": "沖縄市", "Saga-shi": "佐賀市", "Yokote-shi": "横手市",
  "Higashiosaka-shi": "東大阪市", "Chofu-shi": "調布市", "Fuji-shi": "富士市",
  "Tosashimizu-shi": "土佐清水市", "Tsugaru-shi": "つがる市", "Takaoka-shi": "高岡市",
  "Kamagaya-shi": "鎌ケ谷市", "Narita-shi": "成田市", "Amagasaki-shi": "尼崎市",
  "Koriyama-shi": "郡山市", "Niigata-shi": "新潟市", "Oshu-shi": "奥州市",
  "Tsukuba-shi": "つくば市", "Tsu-shi": "津市", "Yao-shi": "八尾市",
  "Kai-shi": "甲斐市", "Honjo-shi": "本庄市", "Akita-shi": "秋田市",
  "Nara-shi": "奈良市", "Sapporo-shi": "札幌市", "Arida-shi": "有田市",
  "Kitakyushu-shi": "北九州市", "Zama-shi": "座間市", "Koga-shi": "古賀市",
  "Tomakomai-shi": "苫小牧市", "Chiba-shi": "千葉市", "Okaya-shi": "岡谷市",
  "Awaji-shi": "淡路市", "Fujinomiya-shi": "富士宮市", "Kasugai-shi": "春日井市",
  "Buzen-shi": "豊前市", "Nakatsu-shi": "中津市", "Toyohashi-shi": "豊橋市",
  "Hokuto-shi": "北斗市", "Yamaguchi-shi": "山口市", "Takizawa-shi": "滝沢市",
  "Otawara-shi": "大田原市", "Kikuchi-shi": "菊池市", "Joetsu-shi": "上越市",
  "Suzuka-shi": "鈴鹿市", "Hakusan-shi": "白山市", "Takasaki-shi": "高崎市",
  "Nagoya-shi": "名古屋市", "Kasama-shi": "笠間市", "Nasukarasuyama-shi": "那須烏山市",
  "Ishinomaki-shi": "石巻市", "Kobe-shi": "神戸市", "Seki-shi": "関市",
  "Nagareyama-shi": "流山市", "Hiroshima-shi": "広島市", "Fukuroi-shi": "袋井市",
  "Ashiya-shi": "芦屋市", "Aki-shi": "安芸市", "Amami-shi": "奄美市",
  "Nagano-shi": "長野市", "Komaki-shi": "小牧市", "Ikeda-shi": "池田市",
  "Bizen-shi": "備前市", "Toyonaka-shi": "豊中市", "Okayama-shi": "岡山市",
  "Matsubara-shi": "松原市", "Beppu-shi": "別府市", "Chikushino-shi": "筑紫野市",
  "Gose-shi": "御所市", "Maniwa-shi": "真庭市", "Kariya-shi": "刈谷市",
  "Yoshikawa-shi": "吉川市", "Kokubunji-shi": "国分寺市", "Susaki-shi": "須崎市",
  "Iwata-shi": "磐田市", "Fukuoka-shi": "福岡市", "Kasukabe-shi": "春日部市",
  "Niihama-shi": "新居浜市", "Fuchu-shi": "府中市", "Ichinoseki-shi": "一関市",
  "Izu-shi": "伊豆市", "Fussa-shi": "福生市", "Tsubame-shi": "燕市",
  "Agano-shi": "阿賀野市", "Hino-shi": "日野市", "Hanamaki-shi": "花巻市",
  "Usa-shi": "宇佐市", "Fujimino-shi": "ふじみ野市", "Saitama-shi": "さいたま市",
  "Tokorozawa-shi": "所沢市", "Handa-shi": "半田市", "Misato-shi": "三郷市",
  "Kagoshima-shi": "鹿児島市", "Kawanishi-shi": "川西市", "Matsusaka-shi": "松阪市",
  "Takarazuka-shi": "宝塚市", "Odawara-shi": "小田原市", "Akishima-shi": "昭島市",
  "Mizunami-shi": "瑞浪市", "Funabashi-shi": "船橋市", "Oume-shi": "青梅市",
  "Ueda-shi": "上田市", "Kitanagoya-shi": "北名古屋市", "Nihonmatsu-shi": "二本松市",
  "Shimada-shi": "島市", "Toyota-shi": "豊田市", "Minamisatsuma-shi": "南さつま市",
  "Unzen-shi": "雲仙市", "Inashiki-shi": "稲敷市", "Minamiuonuma-shi": "南魚沼市",
  "Okazaki-shi": "岡崎市", "Yaita-shi": "矢板市", "Izumisano-shi": "泉佐野市",
  "Kawanoe-shi": "川之江市", "Izumo-shi": "出雲市", "Komatsu-shi": "小松市",
  "Kaizuka-shi": "貝塚市", "Sagamihara-shi": "相模原市", "Ama-shi": "あま市",
  "Yashio-shi": "八潮市", "Matsumoto-shi": "松本市", "Kakamigahara-shi": "各務原市",
  "Futtsu-shi": "富津市", "Maebashi-shi": "前橋市", "Minamisoma-shi": "南相馬市",
  "Ichihara-shi": "市原市", "Kawagoe-shi": "川越市", "Fukui-shi": "福井市",
  "Oyama-shi": "小山市", "Kani-shi": "可児市", "Nobeoka-shi": "延岡市",
  "Oumihachiman-shi": "近江八幡市", "Unnan-shi": "雲南市", "Urasoe-shi": "浦添市",
  "Muroto-shi": "室戸市", "Hamamatsu-shi": "浜松市", "Itami-shi": "伊丹市",
  "Kitami-shi": "北見市", "Noda-shi": "野田市", "Tsuru-shi": "都留市",
  "Shibata-shi": "新発田市", "Zentsuji-shi": "善通寺市", "Shiogama-shi": "塩竈市",
  "Yanagawa-shi": "柳川市", "Miura-shi": "三浦市", "Higashikurume-shi": "東久留米市",
  "Takeo-shi": "武雄市", "Ushiku-shi": "牛久市", "Daisen-shi": "大仙市",
  "Fukaya-shi": "深谷市", "Akiruno-shi": "あきる野市", "Yonezawa-shi": "米沢市",
  "Oita-shi": "大分市", "Takehara-shi": "竹原市", "Aomori-shi": "青森市",
  "Matsue-shi": "松江市", "Mutsu-shi": "むつ市"
};
var KU_JP = {
  "Adachi-ku": "足立区", "Asao-ku": "麻生区", "Bunkyo-ku": "文京区",
  "Chuo-ku": "中央区", "Edogawa-ku": "江戸川区", "Fushimi-ku": "伏見区",
  "Hakata-ku": "博多区", "Higashi-ku": "東区", "Ikuno-ku": "生野区",
  "Inage-ku": "稲毛区", "Itabashi-ku": "板橋区", "Joto-ku": "城東区",
  "Kanagawa-ku": "神奈川区", "Katsushika-ku": "葛飾区", "Kawasaki-ku": "川崎区",
  "Kita-ku": "北区", "Kiyota-ku": "清田区", "Kohoku-ku": "港北区",
  "Kokuraminami-ku": "小倉南区", "Koto-ku": "江東区", "Meito-ku": "名東区",
  "Midori-ku": "緑区", "Mihama-ku": "美浜区", "Minami-ku": "南区",
  "Minato-ku": "港区", "Minuma-ku": "見沼区", "Naka-ku": "中区",
  "Nerima-ku": "練馬区", "Nishi-ku": "西区", "Nishikyo-ku": "西京区",
  "Ota-ku": "大田区", "Sakae-ku": "栄区", "Seya-ku": "瀬谷区",
  "Suginami-ku": "杉並区", "Suma-ku": "須磨区", "Sumida-ku": "墨田区",
  "Totsuka-ku": "戸塚区", "Tsurumi-ku": "鶴見区", "Tsuzuki-ku": "都筑区",
  "Ukyo-ku": "右京区", "Wakaba-ku": "若葉区"
};
var GUN_JP = {
  "Abuta-gun": "虻田郡", "Chichibu-gun": "秩父郡", "Chikujo-gun": "築上郡",
  "Futaba-gun": "双葉郡", "Hashima-gun": "羽島郡", "Higashiibaraki-gun": "東茨城郡",
  "Hiki-gun": "比企郡", "Horoizumi-gun": "幌泉郡", "Hosu-gun": "鳳珠郡",
  "Ibi-gun": "揖斐郡", "Inashiki-gun": "稲敷郡", "Itano-gun": "板野郡",
  "Iwanai-gun": "岩内郡", "Izumi-gun": "出水郡", "Kahoku-gun": "河北郡",
  "Kamimashiki-gun": "上益城郡", "Kasuya-gun": "糟屋郡", "Kikuchi-gun": "菊池郡",
  "Kiso-gun": "木曽郡", "Kitatsugaru-gun": "北津軽郡", "Koyu-gun": "児湯郡",
  "Kunigami-gun": "国頭郡", "Mikata-gun": "美方郡", "Minamiakita-gun": "南秋田郡",
  "Minamiuonuma-gun": "南魚沼郡", "Myozai-gun": "名西郡", "Naka-gun": "中郡",
  "Nakatado-gun": "仲多度郡", "Nishiokitama-gun": "西置賜郡",
  "Nishishirakawa-gun": "西白河郡", "Nishitsugaru-gun": "西津軽郡",
  "Niwa-gun": "丹羽郡", "Oki-gun": "隠岐郡", "Osato-gun": "大里郡",
  "Oshima-gun": "大島郡", "Senboku-gun": "仙北郡", "Shimokita-gun": "下北郡",
  "Tagata-gun": "田方郡", "Wake-gun": "和気郡", "Yaeyama-gun": "八重山郡"
};
var TOWN_JP = {
  "Agematsu-machi": "上松町", "Ami-machi": "阿見町", "Anamizu-machi": "穴水町",
  "Fukaura-machi": "深浦町", "Ikawa-machi": "井川町", "Namie-machi": "浪江町",
  "Oarai-machi": "大洗町", "Ogano-machi": "小鹿野町", "Oiso-machi": "大磯町",
  "Oma-machi": "大間町", "Ozu-machi": "大津町", "Sasaguri-machi": "篠栗町",
  "Shirataka-machi": "白鷹町", "Tokigawa-machi": "ときがわ町", "Tsubata-machi": "津幡町",
  "Tsuruta-machi": "鶴田町", "Umi-machi": "宇美町",
  "Aizumi-cho": "藍住町", "Ajigasawa-cho": "鰺ヶ沢町",
  "Amagiyugashima-cho": "天城湯ヶ島町", "Chikujo-cho": "築上町",
  "Erimo-cho": "えりも町", "Ibigawa-cho": "揖斐川町", "Ishii-cho": "石井町",
  "Iwanai-cho": "岩内町", "Kasamatsu-cho": "笠松町", "Kawaminami-cho": "川南町",
  "Kitajima-cho": "北島町", "Kotohira-cho": "琴平町", "Misato-cho": "美郷町",
  "Nagashima-cho": "長島町", "Noto-cho": "能登町", "Oguchi-cho": "大口町",
  "Okinoshima-cho": "隠岐の島町", "Setouchi-cho": "瀬戸内町",
  "Shinonsen-cho": "新温泉町", "Taketomi-cho": "竹富町",
  "Tokunoshima-cho": "徳之島町", "Toyako-cho": "洞爺湖町", "Wake-cho": "和気町",
  "Yorii-cho": "寄居町", "Yoron-cho": "与論町",
  "Morita-mura": "森田村", "Nishigo-mura": "西郷村",
  "Ie-son": "伊江村", "Uken-son": "宇検村"
};
function shusshinLabel(s) {
  if (!s || getLang() !== "ja") return s || "";
  return s.split(" - ").map(function (part) {
    var toks = part.split(", ");
    var pref = "", foreign = false;
    var out = toks.map(function (tk, i) {
      if (i === 0) {
        var base = tk.replace(/-(ken|fu|to)$/, "");
        if (PREF_JP[base]) { pref = base; return PREF_JP[base]; }
        if (REGION_JP[tk]) { foreign = true; return REGION_JP[tk]; }
        return tk;
      }
      if (tk === "Sakura-shi") return pref === "Tochigi" ? "さくら市" : "佐倉市";
      return CITY_JP[tk] || KU_JP[tk] || GUN_JP[tk] || TOWN_JP[tk] || REGION_JP[tk] || tk;
    });
    return out.join(foreign ? "・" : "");
  }).join(" - ");
}
/* 勝敗の丸：勝ちは白い丸（白星）、負けは黒い丸（黒星）を literal に描く。
   白は濃い輪郭、黒は明るい輪郭を付けるので、ダーク／ライト両背景で
   白は白・黒は黒として判別できる。色付きドットは使わない。
   不戦勝・不戦敗は同じ白黒丸の中に「不」の小字を入れて区別する
   （白丸には黒字、黒丸には白字。丸自体が少し大きくなる）。 */
function starHtml(win, fusen) {
  var cls = "star " + (win ? "star-w" : "star-l") + (fusen ? " star-fu" : "");
  var label = fusen ? (win ? "不戦勝" : "不戦敗") : (win ? "○" : "●");
  return '<span class="' + cls + '" role="img" aria-label="' + label + '">' +
    (fusen ? "不" : "") + "</span>";
}
function bashoLabel(bid) {
  if (!bid || bid.length < 6) return bid || "";
  var y = bid.slice(0, 4), mo = parseInt(bid.slice(4, 6), 10);
  var names = { 1: "一月場所", 3: "三月場所", 5: "五月場所", 7: "七月場所", 9: "九月場所", 11: "十一月場所" };
  return y + "年" + (names[mo] || (mo + "月場所"));
}
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}
/* データ読み込み：MLBScopeJAPAN と同じ二段構え。
   通常は fetch で data/*.json を読む。file:// で開いた場合（ZIPを解凍して
   直接開くプレビュー）は fetch が失敗するので、そのときだけ
   data/dataset.js を script タグで読み込んで window.SUMO_DATA を使う。
   どちらの経路でも、呼び出し側には全く同じデータが返る。 */
var _sumoDataJsPromise = null;
function loadSumoDataJs() {
  if (typeof window !== "undefined" && window.SUMO_DATA) {
    return Promise.resolve(window.SUMO_DATA);
  }
  if (_sumoDataJsPromise) return _sumoDataJsPromise;
  _sumoDataJsPromise = new Promise(function (resolve, reject) {
    var s = document.createElement("script");
    s.src = "data/dataset.js";
    s.onload = function () {
      if (window.SUMO_DATA) resolve(window.SUMO_DATA);
      else reject(new Error("dataset.js にデータが含まれていません"));
    };
    s.onerror = function () { reject(new Error("dataset.js の読み込みに失敗しました")); };
    document.head.appendChild(s);
  });
  return _sumoDataJsPromise;
}
function sumoDataLookup(all, path) {
  if (path === "data/basho.json") return all.basho;
  if (path === "data/banzuke.json") return all.banzuke;
  if (path === "data/race.json") return all.race;
  if (path === "data/hoshitori.json") return all.hoshitori;
  if (path === "data/torikumi.json") return all.torikumi;
  if (path === "data/rikishi_all.json") return all.rikishi;
  var m = path.match(/^data\/rikishi\/([^\/]+)\.json$/);
  if (m && all.rikishi) return all.rikishi[m[1]];
  return undefined;
}
function fetchJson(path) {
  return fetch(path).then(function (r) {
    if (!r.ok) throw new Error(r.status + " " + path);
    return r.json();
  }).catch(function (err) {
    return loadSumoDataJs().then(function (all) {
      var d = sumoDataLookup(all, path);
      if (d === undefined) throw err;
      return d;
    }, function () { throw err; });
  });
}

/* ---- 番付＋星取の一体化表（新聞式） ----
   1行＝1つの番付（東・西ペア）：
   [東の力士セル][東の15日分][中央の番付名][西の15日分][西の力士セル]
   各日のマスは ○／● と対戦相手の四股名（縦書き）だけ。決まり手は入れない。
   休場は「休」、不戦勝・不戦敗は丸の中に「不」の小字、取組の無い日は空マス。
   prefill を渡すと、対象日の結果の無いマスに対戦相手だけを先入れする
   （星なし・.u-opp-pre で控えめに）。 */
function rikishiLink(id, name) {
  return '<a href="rikishi.html?id=' + id + '">' + esc(name) + "</a>";
}
function moveHtml(e) {
  if (!e || !e.prevRank) return "";
  var arrow = "", cls = "";
  if (e.rankValue < e.prevRankValue) { arrow = "▲"; cls = "up"; }
  else if (e.rankValue > e.prevRankValue) { arrow = "▼"; cls = "down"; }
  else { arrow = "－"; }
  return '<span class="' + cls + '">' + arrow + "</span> " + t("prevBasho") + ": " + esc(rankLabel(e.prevRank));
}
function uWrestlerCell(e, hrow, isWest) {
  if (!e) return '<td class="u-name' + (isWest ? " u-west" : "") + '"></td>';
  var wins = hrow ? hrow.wins : e.wins;
  var losses = hrow ? hrow.losses : e.losses;
  var absences = hrow ? hrow.absences : e.absences;
  var rec = wins + t("wins") + " " + losses + t("losses") +
    (absences ? " " + absences + t("absences") : "");
  var mv = moveHtml(e);
  return '<td class="u-name' + (isWest ? " u-west" : "") + '">' +
    '<span class="u-wname">' + rikishiLink(e.id, e.shikona) + "</span>" +
    '<div class="u-meta">' + rec + "</div>" +
    (mv ? '<div class="u-meta">' + mv + "</div>" : "") + "</td>";
}
function uDayCell(c, pre) {
  if (!c || c.r === "n") {
    /* 対戦前の先入れ：その日の取組で相手が決まっているマスだけ、
       星なしで相手名のみを控えめに（.u-opp-pre）出す。
       名前の上には星1個分のスペーサー（.star-spacer）を置き、
       相手名の始まる縦位置を決着済みマスと揃える */
    if (pre && pre.oppName) return '<td class="u-day"><span class="star-spacer"></span><a class="u-opp u-opp-pre" href="rikishi.html?id=' + pre.opp + '">' + esc(pre.oppName) + "</a></td>";
    return '<td class="u-day"></td>';
  }
  if (c.r === "a") return '<td class="u-day"><span class="u-abs">休</span></td>';
  var win = c.r === "w";
  var h = '<td class="u-day">' + starHtml(win, c.fusen);
  if (c.oppName) h += '<a class="u-opp" href="rikishi.html?id=' + c.opp + '">' + esc(c.oppName) + "</a>";
  return h + "</td>";
}
/* prefill（任意・後方互換）：{day: 対象日(1-15), oppById: {力士ID: {opp, oppName}}}
   対象日の列で結果レコードの無いマスにだけ、対戦相手を先入れする。
   未指定なら従来どおりの描画になる。 */
function renderUnifiedTable(tableEl, notesEl, bzDiv, hstDiv, prefill) {
  var byId = {};
  if (hstDiv && hstDiv.rows) {
    hstDiv.rows.forEach(function (r) { byId[r.id] = r; });
  }
  var head = '<thead><tr><th class="u-name">' + esc(t("east")) + "</th>";
  for (var d = 1; d <= 15; d++) head += '<th class="u-day-h">' + d + "</th>";
  head += '<th class="u-rank"></th>';
  for (var d2 = 1; d2 <= 15; d2++) head += '<th class="u-day-h">' + d2 + "</th>";
  head += '<th class="u-name u-west">' + esc(t("west")) + "</th></tr></thead>";
  var E = bzDiv ? bzDiv.east : [];
  var W = bzDiv ? bzDiv.west : [];
  /* 行は配列のインデックスではなく rankValue で東西を組む。
     大関が東2人・西1人のような場所では片側にしか無い rankValue があり、
     インデックスで合わせると無い側が繰り上がってしまう（202611幕内で発生）。
     同じ側に同じ rankValue が2人いる場合（APIの返し方次第でありうる）に
     後の一人で上書きして片方が消えないよう、値は配列で持ち、同ラベルの
     追加行として並べる。通常（各側0〜1人）では従来と全く同じ描画になる。 */
  var eByVal = {}, wByVal = {}, valSet = {};
  E.forEach(function (x) { (eByVal[x.rankValue] = eByVal[x.rankValue] || []).push(x); valSet[x.rankValue] = true; });
  W.forEach(function (x) { (wByVal[x.rankValue] = wByVal[x.rankValue] || []).push(x); valSet[x.rankValue] = true; });
  var order = Object.keys(valSet).map(Number).sort(function (a, b) { return a - b; });
  var body = "<tbody>";
  for (var i = 0; i < order.length; i++) {
    var es = eByVal[order[i]] || [], ws = wByVal[order[i]] || [];
    var nPair = Math.max(es.length, ws.length);
    for (var k = 0; k < nPair; k++) {
      var e = es[k] || null, w = ws[k] || null;
      var er = e ? byId[e.id] : null;
      var wr = w ? byId[w.id] : null;
      body += "<tr>" + uWrestlerCell(e, er, false);
      for (var de = 0; de < 15; de++) body += uDayCell(er ? er.cells[de] : null,
        prefill && prefill.day === de + 1 && e ? prefill.oppById[e.id] : null);
      body += '<td class="u-rank">' + (e ? esc(rankLabel(e.rank)) : (w ? esc(rankLabel(w.rank)) : "")) + "</td>";
      for (var dw = 0; dw < 15; dw++) body += uDayCell(wr ? wr.cells[dw] : null,
        prefill && prefill.day === dw + 1 && w ? prefill.oppById[w.id] : null);
      body += uWrestlerCell(w, wr, true) + "</tr>";
    }
  }
  body += "</tbody>";
  tableEl.innerHTML = head + body;
  if (notesEl) {
    if (hstDiv && hstDiv.playoffs && hstDiv.playoffs.length) {
      notesEl.innerHTML = hstDiv.playoffs.map(function (p) {
        return "<div>" + esc(t("playoff")) + "：" + rikishiLink(p.winnerId, p.winner) +
          " " + starHtml(true) + "（" + esc(kimLabel(p.kimarite, true)) + "） " +
          rikishiLink(p.loserId, p.loser) + " " + starHtml(false) + "</div>";
      }).join("");
    } else {
      notesEl.innerHTML = "";
    }
  }
}
