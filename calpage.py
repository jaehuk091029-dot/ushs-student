# -*- coding: utf-8 -*-
# 학사일정 고치기 화면 (/cal/edit). 서버 쪽은 caledit.py
# 사진 읽기는 tesseract.js(브라우저 안 OCR, 무료)로 하고, 읽은 글에서 날짜·일정 이름을 골라내는 것은 아래 calParse (⟦parse⟧ 사이) 가 함.

CAL_PAGE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex">
<title>학사일정 고치기</title>
<link rel="icon" href="/icon.png?v=2">
<meta name="theme-color" content="#6a5f53">
<style>
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
[hidden]{display:none !important}
html,body{margin:0; background:#f4f2ef; color:#222}
body{font-family:"Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",-apple-system,sans-serif; font-size:15.5px; line-height:1.5; word-break:keep-all; padding-bottom:80px}
a{color:inherit}
button,input,select,textarea{font:inherit; color:inherit}
button{cursor:pointer}
.bar{background:#6a5f53; color:#fff; padding:calc(env(safe-area-inset-top) + 12px) 16px 12px}
.bar .in{max-width:1100px; margin:0 auto; display:flex; justify-content:space-between; align-items:center; gap:10px}
.bar b{font-size:19px; font-weight:800; letter-spacing:-.02em}
.bar a{color:#e6dfd6; font-size:14px; text-decoration:none}
.wrap{max-width:1100px; margin:0 auto; padding:14px 12px}
.box{background:#fff; border:1px solid #ddd6cc; padding:16px; margin-bottom:12px}
.box h2{font-size:17px; margin:0 0 4px; font-weight:800; letter-spacing:-.02em}
.box .sub{color:#6d655c; font-size:14px; margin:0 0 12px}
.btn{background:#fff; border:1px solid #4a4138; padding:7px 14px; font-weight:700; font-size:14.5px}
.btn.dark{background:#2b2520; color:#fff; border-color:#2b2520}
.btn:disabled{opacity:.45; cursor:default}
.btn.sm{padding:4px 10px; font-size:13.5px}
.who{display:flex; flex-wrap:wrap; gap:6px 12px; align-items:center; font-size:14px; color:#4d463f; margin-bottom:10px}
.who .tag{background:#fbf0e1; border:1px solid #e7cfa9; padding:1px 8px; font-size:12.5px; font-weight:700; color:#7a5a36}
.who button{background:none; border:0; text-decoration:underline; color:#6d655c; padding:0; font-size:14px}
.line{display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:8px 0}
.line label{font-size:14px; color:#4d463f}
input[type=text],input[type=number],input[type=month],input[type=date],select,textarea{border:1px solid #c9c0b4; background:#fff; padding:6px 8px; font-size:15px; border-radius:0}
input:focus,select:focus,textarea:focus{outline:2px solid #e0a04a; outline-offset:-1px}
textarea{width:100%; min-height:110px; font-size:14px}
.drop{display:block; border:1px dashed #b5aa9c; background:#faf8f5; padding:18px; text-align:center; color:#6d655c; font-size:14.5px; cursor:pointer}
.drop.on{background:#fbf0e1; border-color:#e0a04a}
.drop b{color:#2b2520}
.prog{height:6px; background:#eee8e0; margin-top:10px}
.prog i{display:block; height:100%; width:0; background:#6a5f53; transition:width .2s}
.msg{font-size:14px; margin-top:8px; color:#4d463f; white-space:pre-line}
.msg.err{color:#b3261e}
.msg.ok{color:#1d6b3a}
details summary{cursor:pointer; font-size:14.5px; font-weight:700; color:#4d463f; margin-top:10px}

.cols{display:block}
.pic{position:relative; background:#2b2520; margin-bottom:12px}
.pic img{display:block; max-width:100%; margin:0 auto; cursor:zoom-in}
.pic .pbar{display:flex; justify-content:space-between; align-items:center; padding:6px 10px; color:#e6dfd6; font-size:13px}
.pic .pbar button{background:none; border:1px solid #8a7f72; color:#fff; padding:2px 10px; font-size:13px}
.pic.big img{cursor:zoom-out; max-width:none; width:200%}
.pic.big{overflow:auto; max-height:80vh}
@media (min-width:900px){
  .cols.two{display:grid; grid-template-columns:minmax(0,5fr) minmax(0,7fr); gap:12px; align-items:start}
  .cols.two .pic{position:sticky; top:10px; max-height:calc(100vh - 20px); overflow:auto; margin:0}
}

.head2{display:flex; flex-wrap:wrap; gap:8px; align-items:center}
.head2 input[type=text]{flex:1; min-width:160px; font-weight:700}
.mon{font-size:13px; font-weight:800; color:#7a5a36; margin:14px 0 4px; padding-bottom:3px; border-bottom:2px solid #6a5f53}
.r{display:grid; grid-template-columns:132px 14px 132px minmax(0,1fr) 78px 30px; gap:6px; align-items:center; padding:4px 4px; border-bottom:1px solid #eee8e0}
.r input,.r select{width:100%; padding:5px 6px; font-size:14.5px}
.r .til{text-align:center; color:#888}
.r .x{border:0; background:none; font-size:20px; line-height:1; color:#999; padding:0}
.r .x:hover{color:#b3261e}
.r.new{background:#fbf0e1}
.r.bad{background:#fde8e6}
.r.hol .nm{color:#c0392b}
.r.exam .nm{font-weight:700}
.r .flag{grid-column:1/-1; font-size:12.5px; color:#b3261e}
.r .flag.n{color:#7a5a36}
@media (max-width:640px){
  .r{grid-template-columns:minmax(0,1fr) 12px minmax(0,1fr) 66px; padding:8px 2px}
  .r input,.r select{min-width:0; font-size:14px; padding:5px 4px}
  .r .nm{grid-column:1/4; grid-row:2}
  .r .kd{grid-column:4/5; grid-row:2}
  .r .x{grid-column:4; grid-row:1; justify-self:end; width:36px}
}
.empty{color:#888; font-size:14px; padding:10px 0}
.foot{position:fixed; left:0; right:0; bottom:0; background:#fff; border-top:1px solid #ddd6cc; padding:10px 12px calc(env(safe-area-inset-bottom) + 10px); z-index:5}
.foot .in{max-width:1100px; margin:0 auto; display:flex; gap:8px; align-items:center}
.foot .st{flex:1; font-size:14px; color:#4d463f}
.log{list-style:none; margin:0; padding:0; font-size:14px}
.log li{padding:5px 0; border-bottom:1px solid #eee8e0; display:flex; gap:10px}
.log time{color:#888; white-space:nowrap; font-size:13px}
.chk{display:flex; gap:8px; align-items:center; font-size:14.5px; margin:8px 0}
.help{font-size:13.5px; color:#6d655c; margin:6px 0 0; padding-left:18px}
.help li{margin:2px 0}
</style>
</head>
<body>
<div class="bar"><div class="in"><b>학사일정 고치기</b><a href="/#s-sched">앱으로 돌아가기</a></div></div>
<div class="wrap">

  <section class="box" id="v-login">
    <h2>학교 계정으로 로그인</h2>
    <p class="sub">학사일정은 편집 권한이 있는 사람만 고칠 수 있어요. 학교 구글 계정(@ushs.hs.kr)으로 로그인해 주세요.</p>
    <button class="btn dark" id="loginBtn">학교 구글 계정으로 로그인</button>
    <div class="msg" id="loginMsg"></div>
  </section>

  <section class="box" id="v-perm" hidden>
    <h2>편집 권한이 없어요</h2>
    <p class="sub" id="permText"></p>
    <button class="btn" id="otherBtn">다른 계정으로 로그인</button>
  </section>

  <div id="v-main" hidden>
    <div class="who"><span id="whoMail"></span><span class="tag" id="whoRole"></span><button id="logoutBtn">로그아웃</button></div>

    <section class="box">
      <h2>사진으로 넣기</h2>
      <p class="sub">학교에서 받은 학사일정표 사진이나 캡처를 올리면 날짜와 일정을 읽어 아래 표에 넣어요. 읽은 줄은 노란색으로 표시되니 사진과 맞는지 보고 고친 뒤 저장하세요.</p>
      <label class="drop" id="drop"><input type="file" id="file" accept="image/*" hidden><b>사진 고르기</b> 또는 여기에 끌어다 놓기<br><small>사진은 이 기기 안에서만 읽고 서버에 올리지 않아요</small></label>
      <div class="line">
        <label for="sy">학년도</label><input type="number" id="sy" min="2020" max="2100" style="width:96px">
        <label><input type="radio" name="mode" value="add" checked> 지금 일정에 더하기</label>
        <label><input type="radio" name="mode" value="replace"> 읽은 것으로 모두 바꾸기</label>
      </div>
      <div class="prog" id="prog" hidden><i></i></div>
      <div class="msg" id="readMsg"></div>
      <details>
        <summary>글로 붙여 넣기 (학교 홈페이지·한글 파일에서 복사)</summary>
        <textarea id="paste" placeholder="예)&#10;10.13(화)~10.16(금) 2학기 중간고사&#10;10월 9일 한글날&#10;11월&#10;19일 대학수학능력시험"></textarea>
        <div class="line"><button class="btn" id="pasteBtn">이 글에서 읽기</button></div>
      </details>
      <details>
        <summary>나이스에 올라간 학사일정 가져오기</summary>
        <p class="sub" style="margin-top:6px">아래 표의 '보여 줄 달' 동안 나이스에 등록된 일정을 가져와 더해요. 학교가 나이스에 넣은 것만 나와요.</p>
        <button class="btn" id="neisBtn">나이스에서 가져오기</button>
      </details>
    </section>

    <div class="cols" id="cols">
      <div class="pic" id="pic" hidden>
        <div class="pbar"><span>올린 사진 (누르면 크게)</span><button id="picClose">닫기</button></div>
        <img id="picImg" alt="올린 학사일정표">
      </div>
      <section class="box" style="margin:0 0 12px">
        <h2>일정 표</h2>
        <p class="sub">한 줄이 일정 하나예요. 하루짜리는 끝나는 날을 비워 두면 돼요. 종류가 '휴일'이면 빨간색, '시험'이면 굵게 보여요.</p>
        <div class="head2">
          <input type="text" id="title" maxlength="40" placeholder="예) 2026학년도 2학기" aria-label="일정표 이름">
        </div>
        <div class="line">
          <label for="mFrom">보여 줄 달</label><input type="month" id="mFrom"><span>~</span><input type="month" id="mTo">
          <button class="btn sm" id="fitBtn">일정에 맞추기</button>
        </div>
        <div id="rows"></div>
        <div class="line"><button class="btn" id="addBtn">한 줄 더하기</button><button class="btn" id="clearNew" hidden>노란 표시 지우기</button></div>
      </section>
    </div>

    <section class="box">
      <h2>바꾼 기록</h2>
      <ul class="log" id="log"></ul>
      <div class="line"><button class="btn" id="undoBtn" hidden>마지막 저장 되돌리기</button></div>
    </section>

    <section class="box" id="v-owner" hidden>
      <h2>편집할 사람</h2>
      <p class="sub">여기 적은 학교 계정은 학사일정을 고칠 수 있어요. 한 줄에 한 명씩 적어 주세요. 주인은 따로 적지 않아도 늘 고칠 수 있어요.</p>
      <textarea id="eds" placeholder="예) 2026001@ushs.hs.kr"></textarea>
      <label class="chk"><input type="checkbox" id="open"> 학교 계정이면 누구나 고칠 수 있게 하기</label>
      <div class="line"><button class="btn dark" id="edsBtn">편집할 사람 저장</button></div>
      <div class="msg" id="edsMsg"></div>
    </section>
  </div>
</div>

<div class="foot" id="foot" hidden><div class="in">
  <span class="st" id="st">바뀐 곳 없음</span>
  <button class="btn" id="resetBtn" disabled>고친 것 취소</button>
  <button class="btn dark" id="saveBtn" disabled>저장</button>
</div></div>

<!-- 보안(12/16): 바깥 스크립트는 지금 내용의 지문(SRI)이 맞을 때만 실행 → 남의 서버(CDN)가 바꿔치기돼도 로그인 표를 훔치지 못함. 판을 올리면 지문도 새로 -->
<script src="https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js" integrity="sha384-ZaR6mWzmJtrRibZ1Vm7SoHFr8OXjyAuGAXalGDKqbxFT18oi/z+oZLIRFkpeNor1" crossorigin="anonymous"></script>
<script src="https://www.gstatic.com/firebasejs/10.14.1/firebase-auth-compat.js" integrity="sha384-I1LYojsZ5RM1cOda44Z2h42Qa6YfsQ1XkXxREnhp4ueYBR/4d1pG1K+NZM537Vsj" crossorigin="anonymous"></script>
<script>
// ⟦parse⟧
// 읽은 글(사진 OCR 결과나 붙여 넣은 글)에서 일정을 골라냄. sy = 학년도(3~12월은 sy년, 1~2월은 sy+1년)
// 돌려주는 것: [[시작 "YYYY-MM-DD", 끝, 이름, 종류("", "휴일", "시험")], ...]  이름을 못 읽은 줄은 이름을 비워 둠(화면에서 빨간 줄로 보임)
function calParse(text, sy){
  var HOL = /(공휴일|휴업일|재량휴업|방학$|연휴|대체\s*공휴|대체\s*휴일|성탄|크리스마스|신정|새해|설날|설\s*연휴|추석|한글날|개천절|광복절|삼일절|3[.·]1절|어린이날|현충일|석가탄신|부처님|선거일)/;
  var EXAM = /(고사|시험|수능|평가원|모의평가|학력평가)/;
  function pad(n){ return (n < 10 ? "0" : "") + n; }
  function ymd(m, d){
    if (!(m >= 1 && m <= 12 && d >= 1 && d <= 31)) return "";
    var y = m >= 3 ? sy : sy + 1, t = new Date(Date.UTC(y, m - 1, d));
    if (t.getUTCMonth() !== m - 1) return "";
    return y + "-" + pad(m) + "-" + pad(d);
  }
  function kindOf(name){ return HOL.test(name) ? "휴일" : (EXAM.test(name) ? "시험" : ""); }
  function cleanName(s){
    s = s.replace(/[|｜¦_=*#•●○◎◇◆□■▶▷►。ㆍ]+/g, " ").replace(/(^|\s)[ㄱ-ㅣᄀ-ᇿ](?=\s|$)/g, " ")
         .replace(/^[^가-힣A-Za-z0-9]+/, "").replace(/[^가-힣A-Za-z0-9)]+$/, "").replace(/\s+/g, " ").trim();
    return (s.match(/[가-힣]/g) || []).length >= 2 ? s.slice(0, 60) : "";   // 한글 두 글자도 없으면 잘못 읽은 것으로 보고 비움
  }
  function norm(raw){
    var L = raw.normalize ? raw.normalize("NFKC") : raw;
    return L.replace(/[～∼〜]/g, "~").replace(/\s*[–—]\s*/g, "~")
      // 날짜 뒤 요일 "(화)" 은 "일" 로 바꿔 날짜라는 표시로 씀. 사진에서 읽으면 요일이 (9) (%) @) 처럼 깨지기도 해서 1~2글자면 모두 요일로 봄
      .replace(/(\d)\s*일?\s*\.?\s*[\(\[]\s*[^()\[\]\s~]{1,2}\s*[\)\]]/g, "$1일 ")
      .replace(/(\d)\s*일?\s*\.?\s*\(\s*[^()\s~]{1,2}(?=\s*~|\s|$)/g, "$1일 ")
      .replace(/(\d)[@©®]\)?/g, "$1일 ").replace(/일\s+~/g, "일~").replace(/~\s+/g, "~")
      .replace(/(\d)\s*\.\s*(?=\d)/g, "$1.").replace(/\s+/g, " ").trim();
  }
  // 달 머리: "9월" 줄, 또는 표의 '월' 칸("10 | 9일 한글날")
  function header(L){
    var mh = L.match(/^(\d{1,2})\s*월(?!\s*\d)\s*(.*)$/);
    if (mh) return {m: +mh[1], rest: mh[2]};
    var mc = L.match(/^(\d{1,2})\s*[|ㅣ\]:.]?\s+(?=\d{1,2}\s*일|\d{1,2}\s*[./]\s*\d)/);
    if (mc) return {m: +mc[1], rest: L.slice(mc[0].length)};
    return null;
  }
  var lines = String(text || "").split(/\r?\n/).map(norm);
  // 사진에서 11·12·10 의 앞자리를 빠뜨려 1·2·0 으로 읽는 일이 잦음 → 앞뒤 달 머리 사이에 들어가도록 고침
  var heads = [];
  lines.forEach(function(L, i){ var h = header(L); if (h) heads.push({i: i, m: h.m}); });
  function so(m){ return (m + 9) % 12; }   // 학년도 안의 순서 (3월 = 0)
  heads.forEach(function(h, k){
    var p = k ? heads[k - 1].m : 0, n = k + 1 < heads.length ? heads[k + 1].m : 0;
    var ok = function(m){ return m >= 1 && m <= 12 && (!p || so(m) >= so(p)) && (!n || so(m) <= so(n)); };
    if (ok(h.m)) return;
    var c = ({0: [10], 1: [11, 10, 12], 2: [12]})[h.m] || [];
    for (var j = 0; j < c.length; j++) if (ok(c[j])){ h.m = c[j]; return; }
  });
  var fixed = {}; heads.forEach(function(h){ fixed[h.i] = h.m; });
  var out = [], seen = {}, ctxMonth = 0;
  lines.forEach(function(L, li){
    if (!L) return;
    var nums = (L.match(/\b\d{1,2}\b/g) || []).length, hangul = (L.match(/[가-힣]/g) || []).length;
    if (nums >= 5 && hangul < 4) return;   // 숫자만 줄줄이 있는 줄(달력 칸의 날짜 줄)
    var h = header(L);
    if (h && fixed[li] >= 1 && fixed[li] <= 12){ ctxMonth = fixed[li]; L = h.rest.trim(); if (!L) return; }
    L = L.replace(/^[|ㅣ\]:.\s]+/, "");
    // 날짜 낱말: 10.13 / 10/13 / 10월 13일 / (달이 정해진 뒤) 13일
    var re = /(\d{1,2})\s*(?:[./]|월\s*)\s*(\d{1,2})\s*[.일]?|(^|[^\d.])(\d{1,2})\s*일(?![가-힣])/g, toks = [], m;
    while ((m = re.exec(L))){
      if (m[1]) toks.push({m: +m[1], d: +m[2], a: m.index, b: m.index + m[0].length});
      else if (ctxMonth) toks.push({m: ctxMonth, d: +m[4], a: m.index + m[3].length, b: m.index + m[0].length});
    }
    if (!toks.length){
      var dl = ctxMonth && L.match(/^(\d{1,2})(?:~(\d{1,2}))?\s+(?=[^\d])/);   // 달 머리 아래 "23 연구성과공유회", "29~30 빅뱅축제"
      if (!dl) return;
      toks.push({m: ctxMonth, d: +dl[1], a: 0, b: dl[0].length, e2: dl[2] ? +dl[2] : 0});
    }
    var groups = [];
    for (var i = 0; i < toks.length; i++){
      var t = toks[i], g = {s: t, e: t, a: t.a, b: t.b};
      if (t.e2) g.e = {m: t.m, d: t.e2};
      var nx = toks[i + 1];
      if (nx && /^\s*~\s*$/.test(L.slice(t.b, nx.a))){ g.e = nx; g.b = nx.b; i++; }
      else if (!t.e2){
        var dm = L.slice(t.b).match(/^\s*~\s*(\d{1,2})\s*일?(?![\d.\/월])/);   // 9.24~25
        if (dm){ g.e = {m: t.m, d: +dm[1]}; g.b = t.b + dm[0].length; }
      }
      groups.push(g);
    }
    groups.forEach(function(g, k){
      var name = cleanName(L.slice(g.b, k + 1 < groups.length ? groups[k + 1].a : L.length));
      if (!name && k === 0) name = cleanName(L.slice(0, g.a));   // "중간고사 10.13~10.16" 처럼 이름이 앞에
      if (!name && !/일/.test(L.slice(g.a, g.b))) return;   // 이름도 없고 날짜인지도 확실하지 않으면 버림
      var em = g.e.m, ed = g.e.d;
      if (g.e !== g.s && em === g.s.m && ed < g.s.d) em = g.s.m % 12 + 1;   // 12.28~3 같은 것
      var s = ymd(g.s.m, g.s.d), e = ymd(em, ed) || s;
      if (!s) return;
      if (e < s) e = s;
      var key = s + "|" + e + "|" + name;
      if (seen[key]) return;
      seen[key] = 1;
      out.push([s, e, name, kindOf(name)]);
    });
  });
  out.sort(function(a, b){ return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0); });
  return out;
}
// ⟦/parse⟧

(function(){
  var FB = __FB__;
  var $ = function(id){ return document.getElementById(id); };
  var TOK = localStorage.getItem("ushs-cal-tok") || "", DOC = null, ROWS = [], ORIG = "", PICURL = "";
  var WD = "일월화수목금토";

  function el(tag, cls, text){ var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function api(path, body){
    var o = {method: body ? "POST" : "GET", headers: {"X-Cal-Token": TOK}};
    if (body){ o.headers["Content-Type"] = "application/json"; o.body = JSON.stringify(body); }
    return fetch(path, o).then(function(r){ return r.json().catch(function(){ return {}; }).then(function(j){ j._status = r.status; return j; }); });
  }
  function show(v){ ["v-login", "v-perm", "v-main"].forEach(function(k){ $(k).hidden = k !== v; }); $("foot").hidden = v !== "v-main"; }
  function msg(id, text, cls){ var m = $(id); m.textContent = text || ""; m.className = "msg" + (cls ? " " + cls : ""); }
  function schoolYear(today){ var y = +today.slice(0, 4), m = +today.slice(5, 7); return m >= 3 ? y : y - 1; }
  function when(ms){ var d = new Date(ms); return (d.getMonth() + 1) + "/" + d.getDate() + " " + d.getHours() + ":" + ("0" + d.getMinutes()).slice(-2); }

  // ---------- 로그인 ----------
  var auth = null;
  try { firebase.initializeApp(FB); auth = firebase.auth(); } catch (e) {}
  $("loginBtn").onclick = function(){
    if (!auth){ msg("loginMsg", "로그인 도구를 불러오지 못했어요. 인터넷 연결을 확인하고 새로고침해 주세요.", "err"); return; }
    var p = new firebase.auth.GoogleAuthProvider();
    p.setCustomParameters({hd: "ushs.hs.kr", prompt: "select_account"});
    msg("loginMsg", "로그인 창에서 학교 계정을 골라 주세요…");
    auth.signInWithPopup(p).then(function(r){ return r.user.getIdToken(); }).then(function(t){
      msg("loginMsg", "확인하는 중…");
      return api("/api/cal/login", {idToken: t});
    }).then(function(j){
      if (!j) return;
      if (j.ok){ TOK = j.token; localStorage.setItem("ushs-cal-tok", TOK); msg("loginMsg", ""); load(); return; }
      msg("loginMsg", j.why === "school" ? "학교 계정(@ushs.hs.kr)으로만 로그인할 수 있어요." : "로그인을 확인하지 못했어요. 잠시 뒤에 다시 해 주세요.", "err");
    }).catch(function(e){
      var c = (e && e.code) || "";
      msg("loginMsg", c.indexOf("popup-closed") >= 0 || c.indexOf("cancelled") >= 0 ? "로그인 창이 닫혔어요. 다시 눌러 주세요." :
        c.indexOf("popup-blocked") >= 0 ? "브라우저가 로그인 창을 막았어요. 팝업을 허용해 주세요." :
        c.indexOf("unauthorized-domain") >= 0 ? "아직 이 주소에서 로그인을 쓸 수 없게 설정돼 있어요. 관리자에게 알려 주세요." :
        "로그인하지 못했어요. (" + (c || "알 수 없는 오류") + ")", "err");
    });
  };
  function logout(){ TOK = ""; localStorage.removeItem("ushs-cal-tok"); try { auth && auth.signOut(); } catch (e) {} show("v-login"); }
  $("logoutBtn").onclick = logout;
  $("otherBtn").onclick = function(){ logout(); $("loginBtn").click(); };

  // ---------- 불러오기 ----------
  function load(){
    if (!TOK){ show("v-login"); return; }
    api("/api/cal/data").then(function(j){
      if (j.why === "login"){ logout(); return; }
      if (j.why === "perm"){ $("permText").textContent = j.email + " 계정은 아직 학사일정을 고칠 수 없어요. 앱 관리자에게 이 메일을 편집할 사람으로 넣어 달라고 알려 주세요."; show("v-perm"); return; }
      if (!j.ok){ show("v-login"); msg("loginMsg", "불러오지 못했어요. 새로고침해 주세요.", "err"); return; }
      DOC = j;
      $("whoMail").textContent = j.email;
      $("whoRole").textContent = j.role === "owner" ? "주인" : "편집자";
      $("title").value = j.title || "";
      $("mFrom").value = j.months[0]; $("mTo").value = j.months[1];
      if (!$("sy").value) $("sy").value = schoolYear(j.today);
      ROWS = j.items.map(function(x){ return {s: x[0], e: x[1] === x[0] ? "" : x[1], n: x[2], k: x[3] || ""}; });
      ORIG = snap();
      drawRows(); drawLog();
      $("v-owner").hidden = j.role !== "owner";
      if (j.role === "owner"){ $("eds").value = (j.editors || []).join("\n"); $("open").checked = !!j.open; }
      show("v-main"); dirty();
    }).catch(function(){ show("v-login"); msg("loginMsg", "서버에 연결하지 못했어요. 잠시 뒤에 새로고침해 주세요.", "err"); });
  }
  function snap(){ return JSON.stringify([$("title").value.trim(), $("mFrom").value, $("mTo").value, ROWS.map(function(r){ return [r.s, r.e || r.s, r.n.trim(), r.k]; })]); }

  // ---------- 표 ----------
  function md(s){ if (!s) return ""; var d = new Date(s + "T00:00:00Z"); return (d.getUTCMonth() + 1) + "/" + d.getUTCDate() + "(" + WD[d.getUTCDay()] + ")"; }
  function problem(r){
    if (!r.s) return "시작하는 날을 넣어 주세요";
    if (r.e && r.e < r.s) return "끝나는 날이 시작하는 날보다 앞이에요";
    if (!r.n.trim()) return "일정 이름을 넣어 주세요";
    var a = $("mFrom").value, b = $("mTo").value;
    if (a && b && ((r.e || r.s).slice(0, 7) < a || r.s.slice(0, 7) > b)) return "보여 줄 달 밖이라 앱에 안 나와요";
    return "";
  }
  function drawRows(){
    var box = $("rows"); box.textContent = "";
    ROWS.sort(function(a, b){ return (a.s || "9") < (b.s || "9") ? -1 : (a.s || "9") > (b.s || "9") ? 1 : 0; });
    if (!ROWS.length) box.appendChild(el("div", "empty", "일정이 없어요. 사진을 올리거나 '한 줄 더하기'를 눌러 주세요."));
    var lastM = null;
    ROWS.forEach(function(r){
      var m = r.s ? r.s.slice(0, 7) : "";
      if (m !== lastM){ lastM = m; box.appendChild(el("div", "mon", m ? m.slice(0, 4) + "년 " + (+m.slice(5)) + "월" : "날짜 없음")); }
      var row = el("div", "r");
      if (r.isNew) row.classList.add("new");
      if (r.k === "휴일") row.classList.add("hol");
      if (r.k === "시험") row.classList.add("exam");
      var s = el("input"); s.type = "date"; s.value = r.s; s.setAttribute("aria-label", "시작하는 날");
      var e = el("input"); e.type = "date"; e.value = r.e; e.setAttribute("aria-label", "끝나는 날 (하루면 비워 둠)");
      var n = el("input", "nm"); n.type = "text"; n.value = r.n; n.maxLength = 60; n.placeholder = "일정 이름"; n.setAttribute("aria-label", "일정 이름");
      var k = el("select", "kd"); ["", "휴일", "시험"].forEach(function(v){ var o = el("option", "", v || "보통"); o.value = v; k.appendChild(o); }); k.value = r.k;
      var x = el("button", "x", "×"); x.title = "이 줄 지우기"; x.setAttribute("aria-label", "이 줄 지우기");
      var flag = el("div", "flag");
      function check(){
        var p = problem(r);
        row.classList.toggle("bad", !!p);
        flag.className = "flag" + (p ? "" : " n");
        flag.textContent = p || (r.isNew ? "사진·글에서 읽은 줄 · " + md(r.s) + (r.e ? " ~ " + md(r.e) : "") : "");
        flag.hidden = !flag.textContent;
      }
      s.onchange = function(){ r.s = s.value; check(); dirty(); };
      s.onblur = function(){ if (m !== (r.s || "").slice(0, 7)) drawRows(); };
      e.onchange = function(){ r.e = e.value === r.s ? "" : e.value; check(); dirty(); };
      n.oninput = function(){ r.n = n.value; check(); dirty(); };
      k.onchange = function(){ r.k = k.value; row.classList.toggle("hol", r.k === "휴일"); row.classList.toggle("exam", r.k === "시험"); dirty(); };
      x.onclick = function(){ ROWS.splice(ROWS.indexOf(r), 1); drawRows(); dirty(); };
      row.appendChild(s); row.appendChild(el("span", "til", "~")); row.appendChild(e); row.appendChild(n); row.appendChild(k); row.appendChild(x); row.appendChild(flag);
      check();
      box.appendChild(row);
    });
    $("clearNew").hidden = !ROWS.some(function(r){ return r.isNew; });
  }
  $("addBtn").onclick = function(){
    var d = $("mFrom").value ? $("mFrom").value + "-01" : "";
    ROWS.push({s: d, e: "", n: "", k: "", isNew: true}); drawRows(); dirty();
    var all = document.querySelectorAll("#rows .nm"); for (var i = 0; i < all.length; i++){ if (!all[i].value){ all[i].focus(); break; } }
  };
  $("clearNew").onclick = function(){ ROWS.forEach(function(r){ r.isNew = false; }); drawRows(); };
  $("fitBtn").onclick = function(){
    var ds = ROWS.filter(function(r){ return r.s; }).map(function(r){ return r.s; }).sort();
    if (!ds.length) return;
    $("mFrom").value = ds[0].slice(0, 7);
    var last = ROWS.map(function(r){ return r.e || r.s; }).filter(Boolean).sort().pop().slice(0, 7);
    var a = ds[0].slice(0, 7), mm = (+last.slice(0, 4) - +a.slice(0, 4)) * 12 + (+last.slice(5) - +a.slice(5));
    if (mm > 11){ var y = +a.slice(0, 4), m = +a.slice(5) + 11; y += Math.floor((m - 1) / 12); m = (m - 1) % 12 + 1; last = y + "-" + (m < 10 ? "0" : "") + m; }
    $("mTo").value = last; drawRows(); dirty();
  };
  ["title", "mFrom", "mTo"].forEach(function(id){ $(id).addEventListener("input", function(){ if (id !== "title") drawRows(); dirty(); }); });

  function dirty(){
    var changed = DOC && snap() !== ORIG, bad = ROWS.filter(function(r){ return problem(r) && problem(r).indexOf("달 밖") < 0; }).length;
    $("saveBtn").disabled = !changed || bad > 0;
    $("resetBtn").disabled = !changed;
    $("st").textContent = bad ? "고칠 줄 " + bad + "개 (빨간 줄)" : (changed ? "저장하지 않은 고친 곳이 있어요" : "바뀐 곳 없음 · 일정 " + ROWS.length + "개");
  }
  window.addEventListener("beforeunload", function(e){ if (DOC && snap() !== ORIG){ e.preventDefault(); e.returnValue = ""; } });
  $("resetBtn").onclick = function(){ if (confirm("저장하지 않은 고친 것을 모두 취소할까요?")) load(); };

  var SRC = "";
  $("saveBtn").onclick = function(){
    var b = $("saveBtn"); b.disabled = true; $("st").textContent = "저장하는 중…";
    api("/api/cal/save", {
      base: DOC.at, title: $("title").value, months: [$("mFrom").value, $("mTo").value], src: SRC,
      items: ROWS.map(function(r){ return [r.s, r.e || r.s, r.n.trim(), r.k]; })
    }).then(function(j){
      if (j.ok){ SRC = ""; load(); setTimeout(function(){ $("st").textContent = "저장했어요. 앱의 학사일정에 바로 나와요."; }, 400); return; }
      if (j._status === 401){ alert("로그인이 끝났어요. 다시 로그인해 주세요. (고친 것은 이 화면에 남아 있으니 로그인 뒤 다시 저장하세요)"); TOK = ""; localStorage.removeItem("ushs-cal-tok"); $("loginBtn").click(); b.disabled = false; return; }
      $("st").textContent = j.msg || "저장하지 못했어요."; b.disabled = false;
    }).catch(function(){ $("st").textContent = "서버에 연결하지 못했어요. 다시 눌러 주세요."; b.disabled = false; });
  };

  // ---------- 기록·되돌리기·편집자 ----------
  function drawLog(){
    var ul = $("log"); ul.textContent = "";
    (DOC.log || []).forEach(function(l){ var li = el("li"); li.appendChild(el("time", "", when(l.t))); li.appendChild(el("span", "", l.by.replace(/@.*/, "") + " · " + l.what)); ul.appendChild(li); });
    if (!(DOC.log || []).length) ul.appendChild(el("li", "", "아직 이 화면에서 고친 적이 없어요. 지금 앱에는 처음 넣어 둔 일정표가 나와요."));
    $("undoBtn").hidden = !DOC.canUndo;
  }
  $("undoBtn").onclick = function(){
    if (!confirm("마지막으로 저장한 것을 그 전 모습으로 되돌릴까요?")) return;
    api("/api/cal/undo", {}).then(function(j){ if (j.ok) load(); else alert(j.msg || "되돌리지 못했어요."); });
  };
  $("edsBtn").onclick = function(){
    var list = $("eds").value.split(/[\s,;]+/).map(function(x){ return x.trim().toLowerCase(); }).filter(Boolean);
    var wrong = list.filter(function(x){ return !/^[a-z0-9._%+-]+@ushs\.hs\.kr$/.test(x); });
    if (wrong.length){ msg("edsMsg", "학교 계정(@ushs.hs.kr)이 아닌 것: " + wrong.join(", "), "err"); return; }
    api("/api/cal/editors", {editors: list, open: $("open").checked}).then(function(j){
      if (j.ok){ msg("edsMsg", "저장했어요. 편집할 사람 " + j.editors.length + "명" + (j.open ? ", 학교 계정 누구나 고칠 수 있음" : ""), "ok"); load(); }
      else msg("edsMsg", j.msg || "저장하지 못했어요.", "err");
    });
  };

  // ---------- 사진·글에서 읽기 ----------
  function addFound(found, src){
    if (!found.length){ msg("readMsg", "날짜가 붙은 일정을 찾지 못했어요. 사진이 흐리거나 달력 모양이면 잘 안 읽혀요. 사진을 보면서 '한 줄 더하기'로 넣거나, 글로 붙여 넣어 보세요.", "err"); return; }
    var replace = document.querySelector("input[name=mode]:checked").value === "replace";
    if (replace && ROWS.length && !confirm("지금 표의 일정 " + ROWS.length + "개를 지우고 읽은 " + found.length + "개로 바꿀까요? (저장하기 전에는 '고친 것 취소'로 되돌릴 수 있어요)")) return;
    if (replace) ROWS = [];
    var have = {}; ROWS.forEach(function(r){ have[r.s + "|" + (r.e || r.s) + "|" + r.n.replace(/\s/g, "")] = 1; });
    var n = 0;
    found.forEach(function(f){
      if (have[f[0] + "|" + f[1] + "|" + f[2].replace(/\s/g, "")]) return;
      ROWS.push({s: f[0], e: f[1] === f[0] ? "" : f[1], n: f[2], k: f[3], isNew: true}); n++;
    });
    SRC = src;
    // 새로 읽은 일정이 '보여 줄 달' 밖이면 그 달까지 넓힘 (모두 바꾸기면 새 일정에 딱 맞춤)
    if (replace || !$("mFrom").value || !$("mTo").value) $("fitBtn").click();
    else {
      var lo = found.map(function(f){ return f[0].slice(0, 7); }).sort()[0], hi = found.map(function(f){ return f[1].slice(0, 7); }).sort().pop();
      if (lo < $("mFrom").value) $("mFrom").value = lo;
      if (hi > $("mTo").value) $("mTo").value = hi;
    }
    drawRows(); dirty();
    msg("readMsg", "일정 " + found.length + "개를 찾아 " + n + "개를 표에 넣었어요" + (found.length > n ? " (이미 있는 " + (found.length - n) + "개는 뺐어요)" : "") + ". 노란 줄을 사진과 맞춰 보고 저장하세요.", "ok");
    var first = document.querySelector("#rows .r.new"); if (first) first.scrollIntoView({block: "center", behavior: "smooth"});
  }
  $("pasteBtn").onclick = function(){ addFound(calParse($("paste").value, +$("sy").value || schoolYear(DOC.today)), "글"); };
  $("neisBtn").onclick = function(){
    var b = $("neisBtn"); b.disabled = true; msg("readMsg", "나이스에서 가져오는 중…");
    api("/api/cal/neis?from=" + $("mFrom").value + "&to=" + $("mTo").value).then(function(j){
      b.disabled = false;
      if (!j.ok){ msg("readMsg", j.msg || "가져오지 못했어요.", "err"); return; }
      addFound(j.items, "나이스");
    }).catch(function(){ b.disabled = false; msg("readMsg", "가져오지 못했어요.", "err"); });
  };

  var tessP = null;
  function loadTess(){
    if (tessP) return tessP;
    tessP = new Promise(function(ok, no){
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js";
      s.integrity = "sha384-GJqSu7vueQ9qN0E9yLPb3Wtpd7OrgK8KmYzC8T1IysG1bcvxvIO4qtYR/D3A991F"; s.crossOrigin = "anonymous";   // 보안(12/16): 지문(SRI) 확인
      s.onload = function(){ ok(window.Tesseract); }; s.onerror = function(){ tessP = null; no(new Error("load")); };
      document.head.appendChild(s);
    });
    return tessP;
  }
  function setProg(p){ $("prog").hidden = p == null; if (p != null) $("prog").firstChild.style.width = Math.round(p * 100) + "%"; }
  function prep(img){
    // 글자가 잘 읽히게: 짧은 변이 너무 작으면 키우고(최대 긴 변 3000), 흑백으로
    // 표의 긴 가로·세로 줄은 글자 읽기를 크게 망치므로 지움 (흑백으로 바꾼 뒤 길게 이어진 검은 줄만)
    var w = img.naturalWidth, h = img.naturalHeight, k = Math.min(3000 / Math.max(w, h), Math.max(1, 2200 / Math.max(w, h)));
    var c = document.createElement("canvas"), W = c.width = Math.round(w * k), H = c.height = Math.round(h * k);
    var g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, W, H); g.drawImage(img, 0, 0, W, H);
    var d = g.getImageData(0, 0, W, H), p = d.data, dark = new Uint8Array(W * H), kill = new Uint8Array(W * H), i, x, y, s;
    for (i = 0; i < W * H; i++) dark[i] = (0.299 * p[i * 4] + 0.587 * p[i * 4 + 1] + 0.114 * p[i * 4 + 2]) < 150 ? 1 : 0;
    var L = Math.max(40, Math.round(Math.min(W, H) * 0.12));
    for (y = 0; y < H; y++){ x = 0; while (x < W){ if (dark[y * W + x]){ s = x; while (x < W && dark[y * W + x]) x++; if (x - s >= L) for (var a = s; a < x; a++) kill[y * W + a] = 1; } else x++; } }
    for (x = 0; x < W; x++){ y = 0; while (y < H){ if (dark[y * W + x]){ s = y; while (y < H && dark[y * W + x]) y++; if (y - s >= L) for (var b = s; b < y; b++) kill[b * W + x] = 1; } else y++; } }
    for (i = 0; i < W * H; i++){ var v = dark[i] && !kill[i] ? 0 : 255; p[i * 4] = p[i * 4 + 1] = p[i * 4 + 2] = v; p[i * 4 + 3] = 255; }
    g.putImageData(d, 0, 0);
    return c;
  }
  function readImage(file){
    if (!file || !/^image\//.test(file.type)){ msg("readMsg", "사진 파일(jpg·png 등)을 골라 주세요.", "err"); return; }
    if (PICURL) URL.revokeObjectURL(PICURL);
    PICURL = URL.createObjectURL(file);
    $("picImg").src = PICURL; $("pic").hidden = false; $("cols").classList.add("two");
    msg("readMsg", "글자 읽기 도구를 불러오는 중… (처음 한 번은 몇 MB 를 받아요)"); setProg(0.02);
    var img = new Image();
    img.onload = function(){
      var canvas = prep(img);
      loadTess().then(function(T){
        return T.recognize(canvas, "kor+eng", {logger: function(m){
          if (m.status === "recognizing text"){ setProg(0.3 + 0.7 * m.progress); msg("readMsg", "사진에서 글자 읽는 중… " + Math.round(m.progress * 100) + "%"); }
          else if (m.progress != null){ setProg(0.3 * m.progress); }
        }});
      }).then(function(r){
        setProg(null);
        var text = (r && r.data && r.data.text) || "";
        $("paste").value = text;
        addFound(calParse(text, +$("sy").value || schoolYear(DOC.today)), "사진");
      }).catch(function(){ setProg(null); msg("readMsg", "사진을 읽지 못했어요. 인터넷 연결을 확인하고 다시 해 주세요.", "err"); });
    };
    img.onerror = function(){ setProg(null); msg("readMsg", "사진을 열지 못했어요.", "err"); };
    img.src = PICURL;
  }
  $("file").onchange = function(){ readImage(this.files[0]); this.value = ""; };
  var drop = $("drop");
  ["dragenter", "dragover"].forEach(function(t){ drop.addEventListener(t, function(e){ e.preventDefault(); drop.classList.add("on"); }); });
  ["dragleave", "drop"].forEach(function(t){ drop.addEventListener(t, function(e){ e.preventDefault(); drop.classList.remove("on"); }); });
  drop.addEventListener("drop", function(e){ var f = e.dataTransfer && e.dataTransfer.files[0]; if (f) readImage(f); });
  document.addEventListener("paste", function(e){
    if (!DOC || /^(INPUT|TEXTAREA)$/.test((document.activeElement || {}).tagName)) return;
    var it = [].slice.call((e.clipboardData || {}).items || []).filter(function(i){ return /^image\//.test(i.type); })[0];
    if (it) readImage(it.getAsFile());
  });
  $("picImg").onclick = function(){ $("pic").classList.toggle("big"); };
  $("picClose").onclick = function(){ $("pic").hidden = true; $("cols").classList.remove("two"); };

  load();
})();
</script>
</body>
</html>
"""
