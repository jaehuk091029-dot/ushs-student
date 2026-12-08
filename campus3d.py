# -*- coding: utf-8 -*-
# 3D 학교 (/3d). 위성 사진(네이버 지도)과 거리 사진을 보고 건물 자리·높이·색을 어림잡아 블록처럼 쌓은 것.
# 건물을 누르면 그 건물의 층과 교실이 나오고(교실 목록은 /api/map = mapdata.py 에서 가져옴), 교실을 누르면 앱의 평면 지도로 감.
# three.js 는 vendor/three-campus.min.js (필요한 부분만 묶은 것, 만드는 법은 vendor/three-entry.js 맨 위) 를 이 서버에서 직접 줌.
#
# 건물 자리를 고치려면 아래 BUILDINGS 의 숫자만 바꾸면 됨. 숫자는 위성 사진(가로 1500칸)에서 잰 [왼쪽 x, 위 y, 오른쪽 x, 아래 y] 이고
# 한 칸 = 0.2m. 층 수(fl)·모양(st)·지붕(roof)·누르면 보일 건물(pick)을 함께 적음.

CAMPUS_PAGE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, user-scalable=no">
<title>3D 울산과학고</title>
<link rel="icon" href="/icon.png?v=2">
<meta name="theme-color" content="#e9963c">
<link rel="modulepreload" href="/3d/three.js?v=187b">
<style>
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
[hidden]{display:none !important}
html,body{margin:0; height:100%; overflow:hidden; background:#cfe3f3; color:#222; overscroll-behavior:none}
body{font-family:"Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",-apple-system,sans-serif; font-size:15px; word-break:keep-all; touch-action:none; user-select:none; -webkit-user-select:none}
button{font:inherit; cursor:pointer; border:0}
a{color:inherit}
#cv{position:fixed; inset:0; width:100%; height:100%; display:block; outline:none}
.top{position:fixed; left:0; right:0; top:0; display:flex; align-items:center; gap:8px; padding:calc(env(safe-area-inset-top) + 10px) 12px 10px; pointer-events:none}
.top > *{pointer-events:auto}
.back{background:#e9963c; color:#2a221b; font-weight:800; border-radius:999px; padding:7px 14px; text-decoration:none; box-shadow:0 2px 8px rgba(0,0,0,.18); white-space:nowrap}
.ttl{font-weight:800; font-size:17px; color:#2a221b; text-shadow:0 1px 0 rgba(255,255,255,.7); white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.tools{position:fixed; right:10px; top:calc(env(safe-area-inset-top) + 58px); display:flex; flex-direction:column; gap:7px}
.tools button{background:rgba(255,255,255,.92); border-radius:12px; padding:7px 10px; font-size:13px; font-weight:700; box-shadow:0 2px 8px rgba(0,0,0,.15); color:#333; min-width:64px}
.tools button.on{background:#2a221b; color:#fff}
.views{position:fixed; left:10px; right:10px; bottom:calc(env(safe-area-inset-bottom) + 12px); display:flex; gap:7px; overflow-x:auto; scrollbar-width:none; transition:transform .25s}
.views::-webkit-scrollbar{display:none}
.views button{flex:0 0 auto; background:rgba(255,255,255,.92); border-radius:999px; padding:8px 14px; font-weight:700; font-size:14px; box-shadow:0 2px 8px rgba(0,0,0,.15); color:#333}
.tag{position:fixed; left:0; top:0; transform:translate(-50%,-100%); background:rgba(42,34,27,.82); color:#fff; font-size:12.5px; font-weight:700; padding:3px 8px; border-radius:8px; white-space:nowrap; pointer-events:auto; cursor:pointer; will-change:transform}
.tag::after{content:""; position:absolute; left:50%; bottom:-5px; margin-left:-5px; border:5px solid transparent; border-bottom:0; border-top-color:rgba(42,34,27,.82)}
.tag.small{font-size:11px; padding:2px 6px; background:rgba(255,255,255,.88); color:#333}
.tag.small::after{border-top-color:rgba(255,255,255,.88)}
.tag.sel{background:#d6007f}
.tag.sel::after{border-top-color:#d6007f}
#tags.off .tag{display:none}
body.boom .tag{pointer-events:none}
.sheet{position:fixed; left:0; right:0; bottom:0; max-height:62%; background:#fff; border-radius:18px 18px 0 0; box-shadow:0 -4px 20px rgba(0,0,0,.2); display:flex; flex-direction:column; padding-bottom:env(safe-area-inset-bottom); transition:transform .25s; touch-action:pan-y; user-select:text; -webkit-user-select:text}
.sheet.hide{transform:translateY(105%)}
@media (min-width:760px){ .sheet{left:auto; right:14px; bottom:14px; width:380px; max-height:calc(100% - 90px); border-radius:18px} }
.sh{padding:14px 16px 8px; border-bottom:1px solid #eee; position:relative}
.sh b{display:block; font-size:20px; font-weight:800; letter-spacing:-.02em}
.sh small{display:block; color:#7a6a5a; font-size:13px; margin-top:2px}
.sh .x{position:absolute; right:10px; top:10px; width:32px; height:32px; border-radius:50%; background:#f2efeb; font-size:18px; line-height:32px; text-align:center; color:#555}
.fl{display:flex; gap:6px; padding:10px 16px 4px; overflow-x:auto; scrollbar-width:none}
.fl::-webkit-scrollbar{display:none}
.fl button{flex:0 0 auto; background:#f2efeb; border-radius:999px; padding:5px 13px; font-weight:700; color:#555}
.fl button.on{background:#e9963c; color:#2a221b}
.rooms{overflow-y:auto; padding:6px 12px 14px; -webkit-overflow-scrolling:touch}
.rooms a{display:flex; justify-content:space-between; align-items:center; gap:8px; padding:9px 8px; border-bottom:1px solid #f1eee9; text-decoration:none}
.rooms a span{color:#9a8b7a; font-size:12px; white-space:nowrap}
.rooms a:active{background:#fff4e8}
.rooms p{margin:8px 6px; color:#7a6a5a; font-size:14px; line-height:1.55}
.go2d{display:block; margin:8px 8px 2px; text-align:center; background:#2a221b; color:#fff; border-radius:12px; padding:10px; font-weight:700; text-decoration:none}
.bbar{position:fixed; left:10px; right:10px; bottom:calc(env(safe-area-inset-bottom) + 12px); display:flex; flex-direction:column; align-items:flex-start; gap:7px; pointer-events:none}
.bbar > *{pointer-events:auto}
.bbar .row{display:flex; gap:7px; overflow-x:auto; scrollbar-width:none; max-width:100%}
.bbar .row::-webkit-scrollbar{display:none}
.bbar button{flex:0 0 auto; background:rgba(255,255,255,.92); border-radius:999px; padding:8px 13px; font-weight:700; font-size:14px; box-shadow:0 2px 8px rgba(0,0,0,.15); color:#333}
.bbar button.on{background:#c0392b; color:#fff}
.bbar .cnt{background:rgba(42,34,27,.82); color:#ffd27a; font-weight:800; font-size:13px; padding:4px 10px; border-radius:999px}
.tools #bBomb.on{background:#c0392b; color:#fff}
.joy{position:fixed; left:22px; bottom:calc(env(safe-area-inset-bottom) + 70px); width:120px; height:120px; border-radius:50%; background:rgba(255,255,255,.35); border:2px solid rgba(255,255,255,.8); box-shadow:0 2px 10px rgba(0,0,0,.15); touch-action:none}
.joy i{position:absolute; left:50%; top:50%; width:52px; height:52px; margin:-26px 0 0 -26px; border-radius:50%; background:rgba(42,34,27,.75)}
.hint{position:fixed; left:50%; bottom:calc(env(safe-area-inset-bottom) + 64px); transform:translateX(-50%); background:rgba(42,34,27,.8); color:#fff; font-size:13px; padding:6px 12px; border-radius:999px; white-space:nowrap; transition:opacity .6s; pointer-events:none}
.load{position:fixed; inset:0; display:flex; align-items:center; justify-content:center; flex-direction:column; gap:10px; background:#cfe3f3; font-weight:700; color:#2a221b; z-index:5}
.load small{font-weight:400; color:#555; max-width:80%; text-align:center}
</style>
</head>
<body>
<canvas id="cv" tabindex="0" aria-label="울산과학고 3D 캠퍼스. 끌어서 돌리고, 두 손가락으로 크게·작게, 건물을 누르면 층과 교실이 나와요."></canvas>
<div id="tags"></div>
<div class="top"><a class="back" href="/#s-map">← 앱</a><span class="ttl">3D 울산과학고</span></div>
<div class="tools">
  <button id="bWalk" aria-pressed="false">🚶 걷기</button>
  <button id="bTag" class="on" aria-pressed="true">🏷 이름</button>
  <button id="bTime">🌙 밤</button>
  <button id="bBomb" aria-pressed="false">💣 폭탄</button>
</div>
<div class="bbar" id="bbar" hidden>
  <span class="cnt" id="bCount">부순 블록 0</span>
  <div class="row">
    <button id="kSmall" class="on">💣 폭탄</button><button id="kBig">💥 큰 폭탄</button><button id="kPlane">✈️ 폭격기</button><button id="kReset">↺ 되돌리기</button><button id="kSnd" aria-label="소리 켜고 끄기">🔊</button>
  </div>
</div>
<div class="views" id="views"></div>
<div class="joy" id="joy" hidden><i></i></div>
<div class="hint" id="hint">끌어서 돌리기 · 두 손가락으로 크게 · 건물을 눌러 보세요</div>
<div class="sheet hide" id="sheet" role="dialog" aria-modal="false" aria-labelledby="shName">
  <div class="sh"><b id="shName"></b><small id="shSub"></small><button class="x" id="shX" aria-label="닫기">×</button></div>
  <div class="fl" id="shFl"></div>
  <div class="rooms" id="shRooms"></div>
</div>
<div class="load" id="load">3D 학교를 짓는 중…<small id="loadMsg"></small></div>

<script type="module">
import * as T from "/3d/three.js?v=187b";

var $ = function(id){ return document.getElementById(id); };
function el(tag, cls, txt){ var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

// ---------- 자리 ----------
// 위성 사진(가로 1500칸)의 칸 → 미터. x 는 동쪽(오른쪽), z 는 남쪽(아래쪽)
var S = 0.2, CX = 780, CY = 650, FH = 3.6;
function wx(px){ return (px - CX) * S; }
function wz(py){ return (py - CY) * S; }

var STAIR = {x1: wx(574), x2: wx(612), z1: wz(300), z2: wz(352), top: FH};   // 계단: z2(남쪽, 땅) → z1(북쪽, 테라스)
var STAIR2 = {x1: wx(888), x2: wx(934), z1: wz(283), z2: wz(332)};   // 공터 북쪽 계단: z1(북쪽, 언덕 위) → z2(남쪽, 공터)
var BANK = {x1: wx(672), x2: wx(888), z1: wz(283), z2: wz(332)};   // 공터 북쪽 비탈 잔디밭(계단과 같은 길이·기울기): z1(언덕 끝, 한 층 높이) → z2(공터 바닥)
var TERR = {x1: wx(556), x2: wx(627), z1: wz(246), z2: wz(300)};
// 땅이 한 층 높은 곳(뒤쪽 언덕, 본관동·탐구동 사이 공터는 땅 높이): 본관동·실험동·체육관·식당 말고는 1층이 땅에 묻혀 2층부터 보임(평면도에 1층이 없음).
// 실험동도 앞(남쪽)은 1층이 보이고 뒤쪽 반은 땅에 묻힘([250, 20, 612, 241]).
// [x1, y1, x2, y2] 위성 사진 칸. 이 위의 건물은 바닥 높이(base)가 1층
var PLAT = [[612, 20, 1340, 283], [250, 20, 612, 241], [627, 283, 668, 334], [955, 276, 1340, 398], [955, 398, 1082, 414]].map(function(r){ return {x1: wx(r[0]), z1: wz(r[1]), x2: wx(r[2]), z2: wz(r[3])}; });
// 탐구동 서쪽 날개(초록 유리) 남쪽 끝 1층은 뚫린 통로: 서쪽 계단 앞에서 본관동·탐구동 사이 공터(땅 높이)로 평평하게 이어짐
var PASS = {x1: wx(627), x2: wx(668), z1: wz(334), z2: wz(384)};
function onPlat(x, z){ for (var i = 0; i < PLAT.length; i++){ var r = PLAT[i]; if (x >= r.x1 && x <= r.x2 && z >= r.z1 && z <= r.z2) return true; } return false; }
function walkH(x, z){
  if (onPlat(x, z)) return FH;
  if (x > STAIR.x1 && x < STAIR.x2 && z > STAIR.z1 && z < STAIR.z2) return STAIR.top * (STAIR.z2 - z) / (STAIR.z2 - STAIR.z1);
  if (x > TERR.x1 && x < TERR.x2 && z > TERR.z1 && z < TERR.z2) return FH;
  if (x > BANK.x1 && x < BANK.x2 && z > BANK.z1 && z < BANK.z2) return FH * (BANK.z2 - z) / (BANK.z2 - BANK.z1);
  if (x > STAIR2.x1 && x < STAIR2.x2 && z > STAIR2.z1 && z < STAIR2.z2) return FH * (STAIR2.z2 - z) / (STAIR2.z2 - STAIR2.z1);
  return 0;
}
// 건물: [이름표 id, x1, y1, x2, y2, 층 수(음수면 높이 m), 벽 모양, 지붕, 바닥 층, 긴 쪽 창문 칸 수(0이면 저절로), 경사 지붕?]
// 벽 모양: main 본관(1층 흰 벽 + 2~4층 벽돌 기둥 사이 하늘색 창), mainsolid 본관 탑 옆 벽돌, lab 실험동(1층 베이지 벽돌 + 흰 벽·세로 창),
//          tan 황토색 벽돌(탐구·창의), dorm 기숙사, gym 체육관(붉은 벽돌·긴 세로 창), bluecor 하늘색 복도, glass 유리, gray·white
// 창문 칸 수는 거리·드론 사진에서 셈: 본관 앞 하늘색 창 11칸 + 탑 옆 벽돌 5칸, 실험동 흰 벽 20칸, 체육관 긴 창 9개, 기숙사 14~16칸
var BUILDINGS = [
  ["실험동", 262, 195, 556, 287, 5, "lab", "light", 0, 20],
  ["실험동", 556, 214, 614, 246, 2, "glass", "gray", 2, 0],
  ["탐구동", 612, 228, 866, 283, 4, "tan", "gray", 1, 14],
  ["탐구동", 627, 283, 668, 384, 4, "teal", "gray", 1, 6],
  ["창의동", 840, 112, 1022, 190, 4, "tan", "gray", 1, 10],
  ["창의동", 840, 190, 872, 252, 4, "tan", "gray", 1, 0],
  ["창의동", 1022, 62, 1090, 215, 2, "tan", "light", 1, 0],
  ["창의동", 866, 248, 955, 276, 2, "bluecor", "gray", 2, 0],    // 공터 쪽: 언덕 위 첫 층(2층)이 뚫린 통로, 3~4층만
  ["창의동", 1080, 248, 1142, 276, 3, "bluecor", "gray", 1, 0],
  ["흡연실", 1026, 32, 1086, 60, 1, "gray", "light", 1, 0],
  ["본관동", 628, 384, 720, 470, 4, "mainsolid", "gray", 0, 5],
  ["본관동", 720, 384, 926, 470, 4, "main", "gray", 0, 9],
  ["본관동", 926, 384, 972, 470, 3, "main", "gray", 1, 2],      // '학교' 글씨 아래: 1층이 뚫린 통로(필로티), 2~4층만
  ["본관동", 926, 384, 972, 432, 1, "glass", "gray", 0, 2],     // 통로 안쪽 유리문(체육관 쪽 출입문)
  // 체육관 북쪽 건물(평면도 단면): 2~4층 도서실·학습1실·학습2실 덩어리 + 체육관 쪽으로 붙은 좁은 줄(화장실·프린트·조정실·진학상담실·보건실).
  // 그 동쪽(좁은 줄 옆, 체육관 북쪽 벽 앞)은 비어 있는 언덕 위 마당. 1층(울곽GYM·탈의실)은 언덕에 묻힘
  // 2층 평면도 비율: 도서실 덩어리 깊이 ≈ 체육관 폭의 0.8, 좁은 줄 폭 ≈ 0.45·깊이 ≈ 0.63 → 도서실 북쪽 끝은 파란 복도 자리까지
  ["본관동", 955, 250, 1080, 341, 3, "tan", "dark", 1, 0],
  ["본관동", 955, 341, 1020, 414, 3, "tan", "dark", 1, 0],
  ["체육관", 965, 414, 1080, 618, -11.7, "gym", "mint", 0, 9],   // 1~3층 높이(2·3층은 체육관 상부 OPEN), 지붕 = 4층 높이의 체육관 옥상
  ["기숙사C", 1140, 133, 1302, 192, 4, "dorm", "mint", 1, 14, 1],
  ["기숙사B", 1140, 260, 1302, 316, 3, "dorm", "mint", 1, 14, 1],
  ["기숙사A", 1140, 398, 1302, 446, 4, "dorm", "slate", 0, 14, 1],
  ["기숙사A", 1246, 446, 1302, 602, 4, "dorm", "slate", 0, 13, 1],
  ["기숙사A", 1140, 446, 1246, 522, 2, "dorm", "green", 0, 0],
  ["기숙사A", 1140, 522, 1246, 602, 2, "gray", "dark", 0, 0],
  ["기숙사", 1118, 118, 1150, 398, 4, "dorm", "mint", 1, 0],
  ["경비실", 283, 1240, 306, 1268, 1, "white", "dark", 0, 2]
];
// 이름표와 누르면 나오는 설명. map: 교실 목록을 가져올 건물 이름(mapdata 의 건물)
var INFO = {
  "본관동": {sub: "교무실·행정실·교장실·도서실·교실 · 1~5층", map: 1},
  "탐구동": {sub: "층마다 한 과목 실험실: 2층 생물 · 3층 물리 · 4층 지구과학 · 5층 화학", map: 1},
  "창의동": {sub: "고헌마루(대강의실)·수학실·정보실·영재교육원", map: 1},
  "실험동": {sub: "2025년 8월에 문을 연 새 실험동 · 1층 박학당(강당)", map: 1},
  "체육관": {sub: "울곽GYM과 체육관 · 탈의실·체육교사실", map: 1},
  "천체관측실": {sub: "본관 둥근 탑 꼭대기 · 5층 천체관측실", map: 1},
  "기숙사A": {name: "기숙사 A동", sub: "1층 식당(급식실) · 위층은 A호실", map: 1},
  "기숙사B": {name: "기숙사 B동", sub: "B호실 · 외부인 숙소", map: 1},
  "기숙사C": {name: "기숙사 C동", sub: "C호실 · 사감실", map: 1},
  "기숙사": {name: "기숙사 복도동", sub: "A·B·C동을 잇는 복도", same: "기숙사A"},
  "축구장": {sub: "흙 운동장. 체육 시간과 체육대회가 열리는 곳"},
  "풋살장": {sub: "파란 바닥의 풋살장"},
  "농구장": {sub: "풋살장 아래 파란 농구장"},
  "주차장": {sub: "태양광 패널 지붕이 있는 주차장"},
  "노벨공원": {sub: "본관 앞 정원. 나무와 동그란 꽃밭"},
  "정문": {sub: "은행나무 길을 따라 들어오는 정문과 경비실"},
  "텃밭": {sub: "기숙사 옆 텃밭"},
  "전기차충전소": {sub: "기숙사 A동 옆 · 음식물·일반 쓰레기통도 이 근처"},
  "재활용 쓰레기장": {sub: "기숙사 C동 위쪽"},
  "흡연실": {sub: "창의동 맨 위 작은 건물"},
  "계단": {name: "바깥 큰 계단", sub: "광장에서 실험동 옆 2층 테라스로 올라가는 계단. 테라스에서 탐구동 2층 현관과 실험동 연결통로로 이어져요"},
  "경비실": {sub: "정문 옆 경비실", same: "정문"}
};
// 이름표 자리 [id, x, y(위성 사진 칸), 높이(m), 작은 글씨?]
var TAGS = [
  ["본관동", 800, 430, 20], ["탐구동", 740, 255, 20], ["창의동", 930, 150, 16], ["실험동", 400, 240, 20],
  ["체육관", 1022, 515, 15], ["천체관측실", 648, 468, 27], ["기숙사A", 1220, 420, 20], ["기숙사B", 1220, 288, 20], ["기숙사C", 1220, 162, 20],
  ["축구장", 685, 945, 2, 1], ["풋살장", 1047, 792, 2, 1], ["농구장", 1011, 942, 2, 1], ["주차장", 440, 470, 5, 1], ["노벨공원", 785, 560, 4, 1], ["계단", 593, 330, 6, 1],
  ["정문", 318, 1262, 6, 1], ["텃밭", 1395, 560, 2, 1], ["전기차충전소", 1300, 630, 3, 1], ["재활용 쓰레기장", 1205, 95, 3, 1]
];

// ---------- 그리기 준비 ----------
var cv = $("cv");
var COARSE = matchMedia("(pointer: coarse)").matches;
var renderer;
try {
  renderer = new T.WebGLRenderer({canvas: cv, antialias: true, powerPreference: "high-performance"});
} catch (e) {
  $("loadMsg").textContent = "이 기기·브라우저는 3D(WebGL)를 지원하지 않아요. 크롬이나 사파리 최신 버전으로 열어 주세요.";
  throw e;
}
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, COARSE ? 1.75 : 2));
renderer.outputColorSpace = T.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;
var scene = new T.Scene();
var SKY = new T.Color("#bcd9f0"), NIGHT = new T.Color("#0f1a2e");
scene.background = SKY.clone();
scene.fog = new T.Fog(SKY.clone(), 260, 900);
var camera = new T.PerspectiveCamera(50, 1, 0.5, 2500);
camera.position.set(-40, 150, 230);

var hemi = new T.HemisphereLight("#eaf4ff", "#6b7a58", 1.25);
scene.add(hemi);
var sun = new T.DirectionalLight("#fff4e0", 2.2);
sun.position.set(-120, 200, 140);
sun.castShadow = true;
sun.shadow.mapSize.set(COARSE ? 1024 : 2048, COARSE ? 1024 : 2048);
var sc = sun.shadow.camera; sc.left = -170; sc.right = 170; sc.top = 170; sc.bottom = -170; sc.near = 50; sc.far = 600;
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.4;
scene.add(sun); scene.add(sun.target);

// ---------- 벽 그림 ----------
// 벽 그림 한 장 = 창문 4칸 × 건물 전체 높이(층마다 64px, 맨 위 난간 24px). 건물마다 창문 칸 수를 정해 그 수만큼 딱 맞게 반복함.
// 같은 자리에 밤 불빛 그림(창문만 노랗게, 몇 개는 꺼짐)도 함께 그림. 폭탄으로 부술 때 블록 색도 이 그림에서 뽑음
var PX = 64, PAR = 24, PARM = PAR / PX * FH;
function lam(c, extra){ var o = {color: c}; for (var k in extra) o[k] = extra[k]; return new T.MeshLambertMaterial(o); }
function brick(g, x, y, w, h, c, plain){
  g.fillStyle = c; g.fillRect(x, y, w, h);
  if (plain) return;
  g.fillStyle = "rgba(0,0,0,.08)"; for (var yy = y + 3; yy < y + h; yy += 5) g.fillRect(x, yy, w, 1);
  g.fillStyle = "rgba(255,255,255,.05)"; for (var i = 0; i < w * h / 60; i++) g.fillRect(x + Math.random() * w, y + Math.random() * h, 4, 2);
}
// 창문: 테두리, 유리, 창살(n개), 하늘 반사, 창턱. L 은 밤 불빛 그림
function win(g, L, x, y, w, h, glass, frame, n, on){
  g.fillStyle = frame; g.fillRect(x - 2, y - 2, w + 4, h + 4);
  g.fillStyle = glass; g.fillRect(x, y, w, h);
  g.fillStyle = "rgba(255,255,255,.22)"; g.fillRect(x, y, w, h * .3);
  g.fillStyle = frame; for (var i = 1; i <= n; i++) g.fillRect(x + w * i / (n + 1) - 1, y, 2, h);
  g.fillStyle = "rgba(255,255,255,.75)"; g.fillRect(x - 3, y + h + 1, w + 6, 2);
  if (L && on){ L.fillStyle = Math.random() < .5 ? "#ffd27a" : "#fff1c9"; L.fillRect(x, y, w, h); }
}
var STYLE = {
  main: function(g, L, x, y, f, b, on){
    if (f === 0){ brick(g, x, y, PX, PX, "#e7e4dd", 1); win(g, L, x + 5, y + 18, 54, 30, "#4f6b86", "#f6f6f3", 3, on); g.fillStyle = "#cfcac0"; g.fillRect(x, y, PX, 3); return; }
    brick(g, x, y, PX, PX, "#bb8a60");
    g.fillStyle = "#a9bfd8"; g.fillRect(x + 8, y + 2, 48, 60);
    win(g, L, x + 12, y + 14, 40, 30, "#58728f", "#eef2f6", 2, on);
  },
  mainsolid: function(g, L, x, y, f, b, on){
    if (f === 0){ STYLE.main(g, L, x, y, f, b, on); return; }
    brick(g, x, y, PX, PX, "#b98760");
    if (b === 1 || b === 3) win(g, L, x + 14, y + 16, 36, 28, "#58728f", "#f2efe8", 2, on);
  },
  lab: function(g, L, x, y, f, b, on){
    if (f === 0){ brick(g, x, y, PX, PX, "#d4b38c"); win(g, L, x + 3, y + 16, 58, 36, "#7f9cb6", "#e9ecef", 3, on); return; }
    brick(g, x, y, PX, PX, "#f1f1ec", 1);
    win(g, L, x + 18, y + 10, 30, 44, "#4d6680", "#ffffff", 1, on);
    g.fillStyle = "#ffffff"; g.fillRect(x + 6, y, 6, PX); g.fillStyle = "rgba(0,0,0,.1)"; g.fillRect(x + 12, y, 3, PX);
    g.fillStyle = "#e0e0da"; g.fillRect(x, y + PX - 4, PX, 4);
  },
  tan: function(g, L, x, y, f, b, on){
    brick(g, x, y, PX, PX, "#c08f63");
    win(g, L, x + 11, y + 16, 42, 30, "#566d86", "#f2efe8", 2, on);
  },
  dorm: function(g, L, x, y, f, b, on){
    brick(g, x, y, PX, PX, "#c69a6c");
    win(g, L, x + 17, y + 16, 30, 28, "#55697f", "#f2efe8", 1, on);
  },
  gym: function(g, L, x, y, f, b, on){ brick(g, x, y, PX, PX, "#97523c"); },
  // 탐구동 서쪽 날개: 벽돌 기둥 사이 청록 유리 띠창(사진)
  teal: function(g, L, x, y, f, b, on){
    brick(g, x, y, PX, PX, "#c08f63");
    g.fillStyle = "#dfe3e4"; g.fillRect(x, y + 12, PX, 34);
    g.fillStyle = "#3f8c88"; g.fillRect(x + 1, y + 14, PX - 2, 30); g.fillStyle = "rgba(255,255,255,.2)"; g.fillRect(x + 1, y + 14, PX - 2, 8);
    g.fillStyle = "#dfe3e4"; g.fillRect(x + 21, y + 14, 2, 30); g.fillRect(x + 42, y + 14, 2, 30);
    if (L && on){ L.fillStyle = "#ffe3a0"; L.fillRect(x + 1, y + 14, PX - 2, 30); }
  },
  bluecor: function(g, L, x, y, f, b, on){
    brick(g, x, y, PX, PX, "#a3b9d4", 1);
    win(g, L, x + 2, y + 18, 60, 28, "#56718e", "#eef2f6", 3, on);
  },
  glass: function(g, L, x, y, f, b, on){
    brick(g, x, y, PX, PX, "#88a7c6", 1); g.fillStyle = "rgba(255,255,255,.25)"; g.fillRect(x, y, PX, 20);
    g.fillStyle = "#e9eef3"; g.fillRect(x, y, 2, PX); g.fillRect(x, y + PX - 3, PX, 3); g.fillRect(x + 31, y, 2, PX);
    if (L && on){ L.fillStyle = "#ffe3a0"; L.fillRect(x + 2, y, PX - 4, PX - 3); }
  },
  gray: function(g, L, x, y, f, b, on){ brick(g, x, y, PX, PX, "#bcb9b1", 1); win(g, L, x + 18, y + 18, 28, 24, "#58687a", "#e6e4de", 1, on); },
  white: function(g, L, x, y, f, b, on){ brick(g, x, y, PX, PX, "#eeede8", 1); win(g, L, x + 16, y + 18, 32, 26, "#5c7088", "#ffffff", 1, on); }
};
var PARC = {teal: "#c08f63", main: "#bb8a60", mainsolid: "#b98760", lab: "#f4f4f0", tan: "#c08f63", dorm: "#c69a6c", gym: "#97523c", bluecor: "#a3b9d4", glass: "#d9e2ea", gray: "#bcb9b1", white: "#eeede8"};
var FAC = {};
function facade(style, fl, f0){
  f0 = f0 || 0;   // 2층부터 시작하는 상자(아래가 뚫린 곳)는 그림도 2층부터
  var key = style + fl + "_" + f0;
  if (FAC[key]) return FAC[key];
  var W = PX * 4, H = fl * PX + PAR, c = document.createElement("canvas"), lc = document.createElement("canvas");
  c.width = lc.width = W; c.height = lc.height = H;
  var g = c.getContext("2d", {willReadFrequently: true}), L = lc.getContext("2d");
  L.fillStyle = "#000"; L.fillRect(0, 0, W, H);
  brick(g, 0, 0, W, PAR, PARC[style] || "#ccc", style === "lab" || style === "glass");
  g.fillStyle = "rgba(255,255,255,.85)"; g.fillRect(0, 0, W, 3);
  for (var f = 0; f < fl; f++) for (var b = 0; b < 4; b++){
    var y = PAR + (fl - 1 - f) * PX;
    (STYLE[style] || STYLE.gray)(g, L, b * PX, y, f + f0, b, Math.random() < .68);
  }
  if (style === "gym") for (var b2 = 0; b2 < 4; b2++){   // 체육관: 바닥부터 위까지 긴 세로 창
    win(g, L, b2 * PX + 26, PAR + 14, 12, H - PAR - 30, "#3e5266", "#7a3d2c", 0, Math.random() < .7);
  }
  function tex(cv){ var t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.wrapS = T.RepeatWrapping; t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy()); return t; }
  var map = tex(c), lit = tex(lc);
  return FAC[key] = {mat: lam("#ffffff", {map: map}), lit: lit, data: g.getImageData(0, 0, W, H).data, W: W, H: H};
}
function canvasTex(w, h, draw){
  var c = document.createElement("canvas"); c.width = w; c.height = h;
  var g = c.getContext("2d"); draw(g, w, h);
  var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping;
  t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  return t;
}
function noise(g, w, h, a, n){
  for (var i = 0; i < n; i++){ g.fillStyle = "rgba(" + (Math.random() < .5 ? "0,0,0," : "255,255,255,") + (Math.random() * a) + ")"; g.fillRect(Math.random() * w, Math.random() * h, 3 + Math.random() * 5, 2); }
}
var MAT = {white: facade("white", 1).mat};
var ROOFC = {gray: "#8f959b", light: "#c9ccce", dark: "#6d7378", mint: "#86c9a8", green: "#3f8a64", slate: "#5d7a6e"};
var ROOF = {}; for (var k in ROOFC) ROOF[k] = lam(ROOFC[k]);

// 상자: 앞뒤 면(x 방향)은 창문 nx 칸, 옆면(z 방향)은 nz 칸이 딱 맞게 들어가도록 uv 를 고침. 위아래는 그냥 지붕색
function boxGeo(w, h, d, nx, nz){
  var g = new T.BoxGeometry(w, h, d), uv = g.attributes.uv, pos = g.attributes.position, nrm = g.attributes.normal;
  nx = nx || Math.max(1, Math.round(w / 3.6)); nz = nz || Math.max(1, Math.round(d / 3.6));
  for (var i = 0; i < uv.count; i++){
    var ax = nrm.getX(i), ay = nrm.getY(i), x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (Math.abs(ay) > .5) uv.setXY(i, x / 8, z / 8);
    else if (Math.abs(ax) > .5) uv.setXY(i, (z + d / 2) / d * nz / 4, (y + h / 2) / h);
    else uv.setXY(i, (x + w / 2) / w * nx / 4, (y + h / 2) / h);
  }
  return g;
}

// ---------- 땅 ----------
// 땅 높이: 학교는 평평하고, 북쪽(뒤)과 서쪽은 산으로 올라감, 동쪽은 낮은 언덕
function hgt(x, z){
  var dn = Math.max(0, -150 - z), dw = Math.max(0, -135 - x), de = Math.max(0, x - 300), ds = Math.max(0, z - 330);
  var hn = 240 * (1 - Math.exp(-dn / 260)) * (.8 + .25 * Math.sin(x * .009 + 1) + .12 * Math.sin(x * .031));
  var hw = 160 * (1 - Math.exp(-dw / 210)) * (.85 + .2 * Math.sin(z * .011));
  var he = 45 * (1 - Math.exp(-de / 160)), hs = 25 * (1 - Math.exp(-ds / 200));
  return Math.max(hn, hw, he, hs) + (dn || dw ? 6 * Math.sin(x * .05) * Math.sin(z * .045) * Math.min(1, (dn + dw) / 60) : 0);
}
var gg = new T.PlaneGeometry(2600, 2600, COARSE ? 90 : 140, COARSE ? 90 : 140); gg.rotateX(-Math.PI / 2);
(function(){ var p = gg.attributes.position; for (var i = 0; i < p.count; i++) p.setY(i, hgt(p.getX(i), p.getZ(i))); gg.computeVertexNormals(); })();
var ground = new T.Mesh(gg, lam("#5f8446"));
ground.receiveShadow = true; scene.add(ground);
var PICKABLE = [], PICK_OF = new Map(), BOXES = [];
function flat(x1, y1, x2, y2, color, lift, pick, mat){
  var w = (x2 - x1) * S, d = (y2 - y1) * S;
  var m = new T.Mesh(new T.PlaneGeometry(w, d), mat || lam(color));
  m.rotation.x = -Math.PI / 2; m.position.set(wx((x1 + x2) / 2), lift || 0.03, wz((y1 + y2) / 2));
  m.receiveShadow = true; scene.add(m);
  if (pick){ m.userData.pick = pick; PICKABLE.push(m); }
  return m;
}
// 학교 땅(밝은 흙빛), 길, 광장, 주차장
flat(250, 20, 1340, 1300, "#a6a48f", 0.02);
flat(300, 325, 340, 1300, "#5d6166", 0.04);            // 서쪽 길
flat(300, 1268, 990, 1300, "#5d6166", 0.04);           // 남쪽 길
flat(1176, 60, 1214, 640, "#62666b", 0.04);            // 기숙사 뒤 길
flat(268, 328, 562, 612, "#666a6f", 0.05, "주차장");   // 주차장
flat(262, 287, 610, 328, "#cfc6b6", 0.05);             // 실험동 앞마당
flat(560, 470, 1192, 670, "#b8705e", 0.06);            // 붉은 벽돌 광장
flat(866, 384, 965, 470, "#b8705e", 0.06);
flat(1080, 410, 1142, 668, "#b8705e", 0.06);
flat(340, 662, 452, 1185, "#b8705e", 0.06);            // 서쪽 산책길
// 동쪽 주차장·코트 옆 길(위성 사진): 주차장 남동쪽 끝은 비스듬한 산비탈(도동신리로 쪽)을 따라 잘림
function poly(pts, color, lift){
  var sh = new T.Shape(); pts.forEach(function(p, i){ var x = wx(p[0]), y = -wz(p[1]); if (i) sh.lineTo(x, y); else sh.moveTo(x, y); });
  var m = new T.Mesh(new T.ShapeGeometry(sh), lam(color)); m.rotation.x = -Math.PI / 2; m.position.y = lift; m.receiveShadow = true; scene.add(m); return m;
}
// 굵은 선(길): 점들을 잇는 폭 w(칸) 띠
function ribbon(pts, w, color, lift){
  var pos = [], idx = [], h = w * S / 2;
  pts.forEach(function(p, i){
    var a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], dx = wx(b[0]) - wx(a[0]), dz = wz(b[1]) - wz(a[1]), l = Math.hypot(dx, dz);
    var nx = -dz / l * h, nz = dx / l * h, x = wx(p[0]), z = wz(p[1]);
    pos.push(x + nx, lift, z + nz, x - nx, lift, z - nz);
    if (i) idx.push(2 * i - 2, 2 * i - 1, 2 * i, 2 * i - 1, 2 * i + 1, 2 * i);
  });
  var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  var m = new T.Mesh(g, lam(color, {side: T.DoubleSide})); m.receiveShadow = true; scene.add(m); return m;
}
var EROAD = [[1172, 846], [1120, 930], [1082, 996], [1038, 1106], [990, 1190], [962, 1272]];   // 주차장에서 코트 동쪽을 따라 남서쪽으로 내려가는 길
poly([[1137, 618], [1340, 618], [1340, 705], [1192, 874], [1137, 874]], "#686c71", 0.05);
ribbon(EROAD, 36, "#62666b", 0.055);
flat(938, 697, 962, 899, "#7a7d80", 0.05);              // 풋살장 서쪽 좁은 길
flat(938, 988, 962, 1268, "#7a7d80", 0.05);             // 농구장 아래로 이어지는 길
flat(1080, 900, 1122, 942, "#686c71", 0.05);            // 농구장 동쪽 작은 주차 자리
poly([[965, 992], [1072, 992], [1036, 1100], [1000, 1162], [965, 1162]], "#6d8f4c", 0.045);   // 농구장 아래 풀밭
(function(){   // 주차 칸 흰 선
  var lm = lam("#eef0f2"), L = [];
  for (var x = 1152; x <= 1232; x += 12) L.push([x, 697, x, 727]);
  for (var x = 1137; x <= 1190; x += 12) L.push([x, 756, x, 784]);
  for (var y = 905; y <= 940; y += 11) L.push([1084, y, 1112, y]);
  L.forEach(function(l){ var w = Math.max(.12, (l[2] - l[0]) * S), d = Math.max(.12, (l[3] - l[1]) * S); var m = new T.Mesh(new T.PlaneGeometry(w, d), lm); m.rotation.x = -Math.PI / 2; m.position.set(wx((l[0] + l[2]) / 2), .07, wz((l[1] + l[3]) / 2)); scene.add(m); });
})();
flat(1338, 470, 1440, 650, "#7a5a3c", 0.05, "텃밭");
for (var i = 0; i < 6; i++) flat(1346, 482 + i * 28, 1432, 494 + i * 28, "#5f8a3c", 0.07);
var garden = flat(690, 488, 882, 628, "#6d9a4f", 0.08, "노벨공원");
[[735, 558], [785, 558], [835, 558]].forEach(function(p){
  var r = new T.Mesh(new T.CircleGeometry(4.2, 28), lam("#c98b6f")); r.rotation.x = -Math.PI / 2; r.position.set(wx(p[0]), 0.11, wz(p[1])); r.receiveShadow = true; scene.add(r);
});
// 운동장·코트 (선은 그림으로)
function courtTex(bg, kind, turn){
  var tex = canvasTex(512, 512, function(g, w, h){
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    if (kind === "dirt"){ noise(g, w, h, .07, 2500); g.strokeStyle = "rgba(255,255,255,.55)"; g.lineWidth = 3; g.strokeRect(40, 40, w - 80, h - 80); g.beginPath(); g.moveTo(40, h / 2); g.lineTo(w - 40, h / 2); g.stroke(); g.beginPath(); g.arc(w / 2, h / 2, 52, 0, 7); g.stroke(); g.strokeRect(w / 2 - 90, 40, 180, 70); g.strokeRect(w / 2 - 90, h - 110, 180, 70); return; }
    g.strokeStyle = "#f4f7fb"; g.lineWidth = 5; g.strokeRect(20, 20, w - 40, h - 40);
    g.beginPath(); g.moveTo(20, h / 2); g.lineTo(w - 20, h / 2); g.stroke();
    g.beginPath(); g.arc(w / 2, h / 2, 60, 0, 7); g.stroke();
    g.beginPath(); g.arc(w / 2, 20, 150, 0, Math.PI); g.stroke(); g.beginPath(); g.arc(w / 2, h - 20, 150, Math.PI, 2 * Math.PI); g.stroke();
  });
  if (turn){ tex.center.set(.5, .5); tex.rotation = Math.PI / 2; }   // 긴 쪽이 동서(가로)인 코트: 선 그림을 90도 돌림
  return tex;
}
flat(455, 712, 918, 1178, null, 0.07, "축구장", lam("#fff", {map: courtTex("#d8c4a2", "dirt", 1)}));
flat(965, 700, 1132, 888, null, 0.08, "풋살장", lam("#fff", {map: courtTex("#3f76c4")}));
var bk = flat(942, 898, 1080, 988, null, 0.08, "농구장", lam("#fff", {map: courtTex("#4a88d6", "", 1)}));
// 코트 둘레 초록 그물(울타리)
function fence(x1, y1, x2, y2, h){
  var m = lam("#3f9a63", {transparent: true, opacity: .35, side: T.DoubleSide, depthWrite: false});
  [[x1, y1, x2, y1], [x1, y2, x2, y2], [x1, y1, x1, y2], [x2, y1, x2, y2]].forEach(function(s){
    var len = Math.hypot((s[2] - s[0]) * S, (s[3] - s[1]) * S);
    var p = new T.Mesh(new T.PlaneGeometry(len, h), m);
    p.position.set(wx((s[0] + s[2]) / 2), h / 2, wz((s[1] + s[3]) / 2));
    if (s[0] === s[2]) p.rotation.y = Math.PI / 2;
    scene.add(p);
  });
}
fence(962, 697, 1135, 891, 4); fence(939, 895, 1083, 991, 4);
// 골대·농구대
function goal(px, py, rot){
  var g = new T.Group(), m = lam("#f5f5f5");
  [-3.6, 3.6].forEach(function(x){ var p = new T.Mesh(new T.BoxGeometry(.15, 2.4, .15), m); p.position.set(x, 1.2, 0); g.add(p); });
  var bar = new T.Mesh(new T.BoxGeometry(7.4, .15, .15), m); bar.position.y = 2.4; g.add(bar);
  g.position.set(wx(px), 0, wz(py)); g.rotation.y = rot || 0; scene.add(g);
}
// 축구 골대는 서쪽·동쪽 끝(동쪽 골대가 풋살장·농구장을 봄), 농구대도 서쪽·동쪽 끝(서쪽 농구대가 축구장을 봄)
goal(491, 945, Math.PI / 2); goal(882, 945, Math.PI / 2);
[[946, 943], [1076, 943]].forEach(function(p, k){
  var g = new T.Group(), pole = new T.Mesh(new T.CylinderGeometry(.12, .12, 3.4, 6), lam("#e9e9e9")); pole.position.y = 1.7; g.add(pole);
  var bd = new T.Mesh(new T.BoxGeometry(1.8, 1.1, .08), lam("#ffffff")); bd.position.set(0, 3.3, k ? -.4 : .4); g.add(bd);
  g.position.set(wx(p[0]), 0, wz(p[1])); g.rotation.y = Math.PI / 2; scene.add(g);
});

// ---------- 건물 ----------
var BLD_MESH = {}, EXTRA = {};
function own(id, m){ (EXTRA[id] = EXTRA[id] || []).push(m); return m; }
function addBox(id, x1, y1, x2, y2, fl, st, roof, base, bays, gable){
  var floors = fl < 0 ? Math.max(1, Math.round(-fl / FH)) : fl;
  var h = fl < 0 ? -fl : fl * FH + PARM, w = (x2 - x1) * S, d = (y2 - y1) * S, y0 = (base || 0) * FH;
  var long = Math.max(w, d), nL = bays || Math.max(1, Math.round(long / 3.6)), bw = long / nL, nS = Math.max(1, Math.round(Math.min(w, d) / bw));
  var nx = w >= d ? nL : nS, nz = w >= d ? nS : nL;
  var fac = facade(st, floors, base || 0), r = ROOF[roof] || ROOF.gray, wall = fac.mat;
  var m = new T.Mesh(boxGeo(w, h, d, nx, nz), [wall, wall, r, r, wall, wall]);
  m.position.set(wx((x1 + x2) / 2), y0 + h / 2, wz((y1 + y2) / 2));
  m.castShadow = m.receiveShadow = true;
  m.userData.pick = id; scene.add(m); PICKABLE.push(m);
  (BLD_MESH[id] = BLD_MESH[id] || []).push(m);
  var gh = gable ? Math.min(w, d) * .26 : 0;
  m.userData.spec = {w: w, h: h, d: d, nx: nx, nz: nz, fac: fac, roof: ROOFC[roof] || ROOFC.gray, base: base || 0, gable: gh};
  if ((base || 0) <= 1 && h > 2){   // 걷기 때 못 들어가는 곳(통로 위에 걸친 건물은 통로 북쪽까지만)
    var bb = [wx(x1) - .4, wz(y1) - .4, wx(x2) + .4, wz(y2) + .4];
    if (base === 1 && bb[0] < PASS.x2 && bb[2] > PASS.x1 && bb[1] < PASS.z1 && bb[3] > PASS.z1) bb[3] = PASS.z1;   // 통로 위에 걸친 건물은 통로 북쪽까지만
    BOXES.push(bb);
  }
  if (gable){
    // 경사 지붕(기숙사): 긴 쪽을 따라 용마루
    var hw = Math.min(w, d) / 2 + .4, L2 = long / 2 + .4, pts = w >= d
      ? [[-L2, 0, -hw], [L2, 0, -hw], [L2, gh, 0], [-L2, gh, 0], [-L2, 0, hw], [L2, 0, hw]]
      : [[-hw, 0, -L2], [-hw, 0, L2], [0, gh, L2], [0, gh, -L2], [hw, 0, -L2], [hw, 0, L2]];
    var tri = [0, 3, 2, 0, 2, 1, 4, 5, 2, 4, 2, 3, 0, 4, 3, 1, 2, 5], arr = [];
    tri.forEach(function(i){ arr.push(pts[i][0], pts[i][1], pts[i][2]); });
    var gg2 = new T.BufferGeometry(); gg2.setAttribute("position", new T.Float32BufferAttribute(arr, 3)); gg2.computeVertexNormals();
    var rf = new T.Mesh(gg2, lam(ROOFC[roof] || ROOFC.gray, {side: T.DoubleSide}));
    rf.position.set(m.position.x, y0 + h, m.position.z); rf.castShadow = true; rf.userData.pick = id; scene.add(rf); PICKABLE.push(rf); own(id, rf);
  } else {
    // 옥상 난간 위 흰 띠
    var pm = lam("#ecebe6"), t = .3, ph = .25;
    [[w + t, t, 0, -d / 2], [w + t, t, 0, d / 2], [t, d, -w / 2, 0], [t, d, w / 2, 0]].forEach(function(p){
      var e = new T.Mesh(new T.BoxGeometry(p[0], ph, p[1]), pm); e.position.set(m.position.x + p[2], y0 + h + ph / 2, m.position.z + p[3]); scene.add(e); own(id, e);
    });
  }
  return m;
}
BUILDINGS.forEach(function(b){ addBox(b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10]); });

// 실험동: 가운데 파란 유리 띠(3~5층), 옥상 기계실·태양광
(function(){
  // 3~5층 발코니(사진의 파란 부분): 벽이 안으로 들어간 어두운 자리 + 흰 바닥판·옆 벽 + 유리 난간
  var BX = wx(438), BZ = wz(287), BW = 8.4, inner = lam("#39414d"), white = lam("#f4f4f0"), rail = new T.MeshLambertMaterial({color: "#bfe3f2", transparent: true, opacity: .45, depthWrite: false});
  for (var i = 2; i < 5; i++){
    var y0 = i * FH;
    var back = new T.Mesh(new T.BoxGeometry(BW, FH - .3, .12), inner); back.position.set(BX, y0 + FH / 2, BZ + .07); scene.add(back); own("실험동", back);
    var door = new T.Mesh(new T.BoxGeometry(BW * .8, FH * .7, .05), lam("#6f8fae")); door.position.set(BX, y0 + FH * .4, BZ + .15); scene.add(door); own("실험동", door);
    var slab = new T.Mesh(new T.BoxGeometry(BW + .6, .3, 1.9), white); slab.position.set(BX, y0 + .15, BZ + .95); slab.castShadow = true; slab.userData.pick = "실험동"; scene.add(slab); PICKABLE.push(slab); own("실험동", slab);
    [-1, 1].forEach(function(sd){ var w = new T.Mesh(new T.BoxGeometry(.3, FH, 1.9), white); w.position.set(BX + sd * (BW / 2 + .15), y0 + FH / 2, BZ + .95); w.castShadow = true; scene.add(w); own("실험동", w); });
    var gr = new T.Mesh(new T.BoxGeometry(BW, 1.1, .06), rail); gr.position.set(BX, y0 + .3 + .55, BZ + 1.85); scene.add(gr); own("실험동", gr);
    var hr = new T.Mesh(new T.BoxGeometry(BW, .08, .1), white); hr.position.set(BX, y0 + 1.42, BZ + 1.85); scene.add(hr); own("실험동", hr);
  }
  var cap = new T.Mesh(new T.BoxGeometry(BW + .6, .3, 1.9), white); cap.position.set(BX, 5 * FH + .15, BZ + .95); cap.castShadow = true; scene.add(cap); own("실험동", cap);
  var hut = new T.Mesh(boxGeo(9, 3.2, 6, 2, 2), [facade("white", 1).mat, facade("white", 1).mat, ROOF.light, ROOF.light, facade("white", 1).mat, facade("white", 1).mat]);
  hut.position.set(wx(330), 5 * FH + PARM + 1.6, wz(215)); hut.castShadow = true; scene.add(hut); own("실험동", hut);
  var pm = lam("#22345a");
  for (var k = 0; k < 5; k++){ var p = new T.Mesh(new T.BoxGeometry(9, .2, 4), pm); p.position.set(wx(380 + k * 34), 5 * FH + PARM + .6, wz(240)); p.rotation.x = -.25; scene.add(p); own("실험동", p); }
})();

// 실험동과 탐구동·본관 사이 바깥 계단: 광장에서 2층 높이 테라스로 올라가는 넓은 계단, 옆은 꽃밭 비탈, 테라스 위 그늘막
// (1층 평면도의 실험동 로비 옆 점선 테라스와 계단, 2층 평면도의 탐구동 서쪽 방풍현관 계단)
// 한 층 높은 땅(언덕): 옹벽(콘크리트·벽돌)과 위 바닥, 가운데 화단. 탐구동 서쪽 날개 남쪽 끝 1층은 뚫린 통로(PASS)
(function(){
  var wallM = lam("#b9b2a5"), topM = lam("#a9a691"), gardenM = lam("#6d9a4f");
  PLAT.forEach(function(r){
    var w = r.x2 - r.x1, d = r.z2 - r.z1;
    var m = new T.Mesh(new T.BoxGeometry(w, FH, d), [wallM, wallM, topM, topM, wallM, wallM]);
    m.position.set((r.x1 + r.x2) / 2, FH / 2, (r.z1 + r.z2) / 2); m.receiveShadow = true; m.castShadow = true; scene.add(m);
    BOXES.push([r.x1, r.z1, r.x2, r.z2]); BOXES[BOXES.length - 1].terrace = true;
  });
  [[1180, 200, 1300, 255], [1180, 322, 1300, 392]].forEach(function(b){   // 화단(2층 평면도)
    var gm = new T.Mesh(new T.PlaneGeometry((b[2] - b[0]) * S, (b[3] - b[1]) * S), gardenM); gm.rotation.x = -Math.PI / 2; gm.position.set(wx((b[0] + b[2]) / 2), walkH(wx((b[0] + b[2]) / 2), wz((b[1] + b[3]) / 2)) + .06, wz((b[1] + b[3]) / 2)); gm.receiveShadow = true; scene.add(gm);
  });
  // 공터 북쪽 비탈 잔디밭(계단 서쪽): 언덕 끝에서 공터 바닥까지 기울어진 풀밭
  (function(){
    var w = BANK.x2 - BANK.x1, len = BANK.z2 - BANK.z1;
    var sh = new T.Shape(); sh.moveTo(0, 0); sh.lineTo(len, 0); sh.lineTo(0, FH); sh.lineTo(0, 0);
    var eg = new T.ExtrudeGeometry(sh, {depth: w, bevelEnabled: false}); eg.rotateY(-Math.PI / 2);
    var m = new T.Mesh(eg, [lam("#b9b2a5"), gardenM]); m.position.set(BANK.x2, 0, BANK.z1); m.receiveShadow = true; scene.add(m);
  })();
  // 공터 북쪽: 언덕에서 내려오는 계단 16단(잔디 비탈과 같은 길이) + 양옆 손잡이, 언덕 끝 난간, 파란 복도 아래 뚫린 통로(기둥·천장)
  var stM = lam("#d3cdc3"), noM = lam("#a9a298"), rlM = lam("#e8e8e4");
  var sw2 = STAIR2.x2 - STAIR2.x1, sl = STAIR2.z2 - STAIR2.z1, scx = (STAIR2.x1 + STAIR2.x2) / 2;
  for (var k = 0; k < 16; k++){
    var hh = FH / 16 * (k + 1), zz = STAIR2.z2 - sl / 16 * (k + .5);
    var sb = new T.Mesh(new T.BoxGeometry(sw2, hh, sl / 16), stM); sb.position.set(scx, hh / 2, zz); sb.castShadow = sb.receiveShadow = true; scene.add(sb);
    var nb = new T.Mesh(new T.BoxGeometry(sw2, .05, .12), noM); nb.position.set(scx, hh + .02, zz + sl / 32 - .06); scene.add(nb);
  }
  [STAIR2.x1 + .25, STAIR2.x2 - .25].forEach(function(x){
    var len = Math.hypot(sl, FH), r = new T.Mesh(new T.BoxGeometry(.08, .08, len), rlM); r.position.set(x, FH / 2 + 1, (STAIR2.z1 + STAIR2.z2) / 2); r.rotation.x = Math.atan2(FH, sl); scene.add(r);
    [0, .33, .66, 1].forEach(function(t){ var q = new T.Mesh(new T.BoxGeometry(.07, 1, .07), rlM); q.position.set(x, FH * (1 - t) + .5, STAIR2.z1 + sl * t); scene.add(q); });
  });
  [[wx(872), STAIR2.x1], [STAIR2.x2, wx(955)]].forEach(function(r){   // 언덕 끝 난간(계단 양옆)
    var len = r[1] - r[0], cx = (r[0] + r[1]) / 2, z = wz(283) + .15;
    var top = new T.Mesh(new T.BoxGeometry(len, .08, .08), rlM); top.position.set(cx, FH + 1.05, z); scene.add(top);
    for (var x = r[0]; x <= r[1] + .01; x += 1.2){ var q = new T.Mesh(new T.BoxGeometry(.06, 1.05, .06), rlM); q.position.set(Math.min(x, r[1]), FH + .52, z); scene.add(q); }
  });
  BOXES.push([wx(872), wz(283) - .2, STAIR2.x1, wz(283) + .4]); BOXES.push([STAIR2.x2, wz(283) - .2, wx(955), wz(283) + .4]);
  (function(){   // 파란 복도(866~955) 아래 2층 높이 통로
    var x1 = wx(872), x2 = wx(955), z1 = wz(248), z2 = wz(276), cm2 = lam("#f1efea");
    var ce = new T.Mesh(new T.PlaneGeometry(x2 - x1, z2 - z1), lam("#e4e1da")); ce.rotation.x = Math.PI / 2; ce.position.set((x1 + x2) / 2, 2 * FH - .03, (z1 + z2) / 2); scene.add(ce); own("창의동", ce);
    for (var x = x1 + .4; x < x2; x += (x2 - x1 - .8) / 5) [z1 + .4, z2 - .4].forEach(function(z){ var c = new T.Mesh(new T.BoxGeometry(.5, FH, .5), cm2); c.position.set(x, FH * 1.5, z); c.castShadow = true; scene.add(c); own("창의동", c); });
  })();
  // 공터(본관동·탐구동 사이, 땅 높이) 바닥
  var lot = new T.Mesh(new T.PlaneGeometry((955 - 668) * S, (384 - 283) * S), lam("#bdb6a3")); lot.rotation.x = -Math.PI / 2; lot.position.set(wx((668 + 955) / 2), .03, wz((283 + 384) / 2)); lot.receiveShadow = true; scene.add(lot);
  // 뚫린 통로(탐구동 서쪽 날개 남쪽 끝 1층, 평평): 바닥, 천장, 양쪽 입구의 흰 기둥
  var pm = lam("#cfc9bf"), cm = lam("#f1efea"), ceilM = lam("#e4e1da");
  var pw = PASS.x2 - PASS.x1, pd = PASS.z2 - PASS.z1, pcx = (PASS.x1 + PASS.x2) / 2, pcz = (PASS.z1 + PASS.z2) / 2;
  var pf = new T.Mesh(new T.PlaneGeometry(pw, pd), pm); pf.rotation.x = -Math.PI / 2; pf.position.set(pcx, .05, pcz); pf.receiveShadow = true; scene.add(pf); own("탐구동", pf);
  var ce = new T.Mesh(new T.PlaneGeometry(pw, pd), ceilM); ce.rotation.x = Math.PI / 2; ce.position.set(pcx, FH - .03, pcz); scene.add(ce); own("탐구동", ce);
  [PASS.x1 + .5, PASS.x2 - .5].forEach(function(x){ [PASS.z1 + .6, pcz, PASS.z2 - .6].forEach(function(z){
    var c = new T.Mesh(new T.BoxGeometry(.5, FH, .5), cm); c.position.set(x, FH / 2, z); c.castShadow = true; scene.add(c); own("탐구동", c);
  }); });
})();

(function(){
  var g = new T.Group(); scene.add(g);
  function add(m){ m.castShadow = m.receiveShadow = true; m.userData.pick = "계단"; PICKABLE.push(m); g.add(m); return m; }
  var wallM = facade("tan", 1).mat, paveM = lam("#b8705e"), stepM = lam("#d3cdc3"), noseM = lam("#a9a298"), grassM = lam("#6c9a4b"), brickM = lam("#a45c45");
  // 테라스(속이 찬 상자, 위는 벽돌 바닥)
  var tw = TERR.x2 - TERR.x1, td = TERR.z2 - TERR.z1;
  var t = add(new T.Mesh(boxGeo(tw, FH, td, 4, 3), [brickM, brickM, paveM, paveM, brickM, brickM])); t.position.set((TERR.x1 + TERR.x2) / 2, FH / 2, (TERR.z1 + TERR.z2) / 2);
  // 계단 12단
  var n = 12, sw = STAIR.x2 - STAIR.x1, run = (STAIR.z2 - STAIR.z1) / n, rise = FH / n;
  for (var i = 0; i < n; i++){
    var h = rise * (i + 1), z = STAIR.z2 - run * (i + .5);
    var st = add(new T.Mesh(new T.BoxGeometry(sw, h, run), stepM)); st.position.set((STAIR.x1 + STAIR.x2) / 2, h / 2, z);
    var no = new T.Mesh(new T.BoxGeometry(sw, .05, .12), noseM); no.position.set((STAIR.x1 + STAIR.x2) / 2, h + .02, z + run / 2 - .06); g.add(no);
  }
  // 계단 가운데 쉼 난간과 양옆 손잡이
  var rm = lam("#e8e8e4");
  [STAIR.x1 + .3, (STAIR.x1 + STAIR.x2) / 2, STAIR.x2 - .3].forEach(function(x){
    var len = Math.hypot(STAIR.z2 - STAIR.z1, FH), r = new T.Mesh(new T.BoxGeometry(.08, .08, len), rm);
    r.position.set(x, FH / 2 + 1, (STAIR.z1 + STAIR.z2) / 2); r.rotation.x = Math.atan2(FH, STAIR.z2 - STAIR.z1); g.add(r);
    [0, .5, 1].forEach(function(k){ var p = new T.Mesh(new T.BoxGeometry(.07, 1, .07), rm); p.position.set(x, FH * (1 - k) + .5, STAIR.z1 + (STAIR.z2 - STAIR.z1) * k); g.add(p); });
  });
  // 양옆 꽃밭 비탈(벽돌 옹벽 위 풀)
  [[TERR.x1, STAIR.x1], [STAIR.x2, TERR.x2]].forEach(function(r){
    var w = r[1] - r[0], len = STAIR.z2 - STAIR.z1;
    var sh = new T.Shape(); sh.moveTo(0, 0); sh.lineTo(len, 0); sh.lineTo(0, FH); sh.lineTo(0, 0);
    var eg = new T.ExtrudeGeometry(sh, {depth: w, bevelEnabled: false}); eg.rotateY(-Math.PI / 2);
    var m = add(new T.Mesh(eg, [brickM, grassM])); m.position.set(r[1], 0, STAIR.z1);
    for (var k = 0; k < 3; k++){ var b = new T.Mesh(new T.SphereGeometry(1, 8, 6), lam(k % 2 ? "#4f8a3f" : "#5f9a46")); var kk = (k + .5) / 3; b.position.set(r[0] + w / 2, FH * (1 - kk) + .6, STAIR.z1 + len * kk); b.scale.set(w * .35, .7, 1.4); g.add(b); }
  });
  // 테라스 위 그늘막(사진의 흰 지붕)
  var cm = lam("#f0efea");
  var roof = new T.Mesh(new T.BoxGeometry(12, .25, 6), cm); roof.position.set(wx(600), FH + 3.3, wz(262)); roof.castShadow = true; g.add(roof);
  [[-5.6, -2.6], [5.6, -2.6], [-5.6, 2.6], [5.6, 2.6]].forEach(function(o){ var p = new T.Mesh(new T.CylinderGeometry(.12, .12, 3.3, 6), cm); p.position.set(wx(600) + o[0], FH + 1.65, wz(262) + o[1]); g.add(p); });
  BOXES.push([TERR.x1, TERR.z1, TERR.x2, TERR.z2].map(function(v, i){ return v; }));
  BOXES[BOXES.length - 1].terrace = true;
})();

// 본관 둥근 탑(천체관측실): 하늘색 타일, 층마다 파란 띠, 흰 날개 달린 작은 창, 앞쪽 큰 유리벽, 짙은 회색 처마, 흰 돔
(function(){
  var x = wx(648), z = wz(468), FL = 5, H = FL * FH + 1, R = 7.6;
  var c = document.createElement("canvas"), lc = document.createElement("canvas"), W = 512, HH = FL * PX + 16;
  c.width = lc.width = W; c.height = lc.height = HH;
  var g = c.getContext("2d", {willReadFrequently: true}), L = lc.getContext("2d");
  L.fillStyle = "#000"; L.fillRect(0, 0, W, HH);
  g.fillStyle = "#b3c3d9"; g.fillRect(0, 0, W, HH);
  g.fillStyle = "rgba(90,110,140,.25)"; for (var i = 0; i < W; i += 16) g.fillRect(i, 0, 1, HH); for (var j = 0; j < HH; j += 12) g.fillRect(0, j, W, 1);
  for (var f = 0; f < FL; f++){
    var y = 16 + (FL - 1 - f) * PX;
    g.fillStyle = "#3d5c96"; g.fillRect(0, y + PX - 5, W, 4);
    // 사진: 층마다 흰 테 가로 창이 탑을 빙 둘러 있음(앞쪽 큰 유리벽 자리는 빼고), 1층은 유리로 한 바퀴
    if (f === 0){ for (var xx = 0; xx < W; xx += 20){ g.fillStyle = "#6d8aa6"; g.fillRect(xx + 1, y + 10, 18, 48); g.fillStyle = "rgba(255,255,255,.25)"; g.fillRect(xx + 1, y + 10, 18, 12); g.fillStyle = "#eef2f6"; g.fillRect(xx, y + 10, 2, 48); if (Math.random() < .7){ L.fillStyle = "#ffe3a0"; L.fillRect(xx + 2, y + 10, 17, 48); } } }
    else for (var u = 92; u < 470; u += 42){ g.fillStyle = "#f6f7f8"; g.fillRect(u - 3, y + 15, 36, 30); win(g, L, u, y + 18, 30, 24, "#4a627f", "#f6f7f8", 1, Math.random() < .7); }
  }
  // 앞(남쪽) 큰 유리벽: 1~3층, u 0.0~0.13 과 0.95~1.0
  function curtain(x0, x1){ for (var yy = 16 + 2 * PX; yy < 16 + 5 * PX - 4; yy += 22) for (var xx = x0; xx < x1; xx += 18){ g.fillStyle = "#566f8c"; g.fillRect(xx, yy, 16, 20); g.fillStyle = "rgba(255,255,255,.2)"; g.fillRect(xx, yy, 16, 6); if (Math.random() < .7){ L.fillStyle = "#ffe3a0"; L.fillRect(xx, yy, 16, 20); } } }
  g.fillStyle = "#e9edf2"; g.fillRect(0, 16 + 2 * PX - 4, 70, 3 * PX); g.fillRect(482, 16 + 2 * PX - 4, 30, 3 * PX);
  curtain(2, 66); curtain(486, 510);
  g.fillStyle = "#5b636e"; g.fillRect(0, 0, W, 16);
  var map = new T.CanvasTexture(c); map.colorSpace = T.SRGBColorSpace;
  var lit = new T.CanvasTexture(lc); lit.colorSpace = T.SRGBColorSpace;
  var mat = lam("#fff", {map: map});
  FAC.tower = {mat: mat, lit: lit, data: g.getImageData(0, 0, W, HH).data, W: W, H: HH};
  var body = new T.Mesh(new T.CylinderGeometry(R, R, H, 48, 1, false), [mat, ROOF.light, ROOF.light]);
  body.position.set(x, H / 2, z); body.castShadow = body.receiveShadow = true; body.userData.pick = "천체관측실"; scene.add(body); PICKABLE.push(body);
  body.userData.spec = {cyl: true, r: R, h: H, fac: FAC.tower, roof: "#d5d9dd", base: 0, dome: 4.8};
  BLD_MESH["천체관측실"] = [body];
  var ring = new T.Mesh(new T.CylinderGeometry(R + .7, R + .7, 1.3, 48), lam("#5b636e")); ring.position.set(x, H + .2, z); ring.castShadow = true; scene.add(ring); own("천체관측실", ring);
  var dome = new T.Mesh(new T.SphereGeometry(4.8, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), lam("#f2f2f0"));
  dome.position.set(x, H + .8, z); dome.castShadow = true; dome.userData.pick = "천체관측실"; scene.add(dome); PICKABLE.push(dome); own("천체관측실", dome);
  var slit = new T.Mesh(new T.BoxGeometry(1.1, 4.9, 4.9), lam("#3b4b5c")); slit.position.set(x, H + 1.6, z); slit.scale.set(1, .55, 1); scene.add(slit); own("천체관측실", slit);
  // 탑 앞 파란 입구 지붕과 붉은 문틀, ULSAN SCIENCE HIGH SCHOOL
  // 주출입구: 평면도처럼 탑 바로 앞(남쪽, 정면)으로 나온 현관
  var porch = new T.Group(); porch.position.set(x, 0, z); porch.rotation.y = 0; scene.add(porch); own("천체관측실", porch);
  var cano = new T.Mesh(new T.BoxGeometry(6.5, .6, 9), lam("#2f4f86")); cano.position.set(0, 4.4, R + 3.6); cano.castShadow = true; porch.add(cano);
  var lip = new T.Mesh(new T.BoxGeometry(7.2, .9, .5), lam("#3d63a3")); lip.position.set(0, 4.3, R + 8.2); porch.add(lip);
  var vest = new T.Mesh(new T.BoxGeometry(4.2, 3.2, 2.6), new T.MeshLambertMaterial({color: "#9cc0dc", transparent: true, opacity: .7})); vest.position.set(0, 1.6, R + .6); porch.add(vest);   // 방풍현관(유리)
  var dr = new T.Mesh(new T.BoxGeometry(2.2, 2.6, .1), lam("#3b5674")); dr.position.set(0, 1.3, R + 1.95); porch.add(dr);
  var red = lam("#8b2f2f");
  [-3.4, 3.4].forEach(function(dx){ var p = new T.Mesh(new T.BoxGeometry(.35, 6.4, .35), red); p.position.set(dx, 3.2, R + 7.8); p.castShadow = true; porch.add(p); });
  var beam = new T.Mesh(new T.BoxGeometry(7.2, .35, .35), red); beam.position.set(0, 6.4, R + 7.8); porch.add(beam);
  var st = lam("#cfc9c0"); for (var q = 0; q < 3; q++){ var step = new T.Mesh(new T.BoxGeometry(7 + q * 1.2, .16, 1), st); step.position.set(0, .08 + (2 - q) * .16, R + 4 + q * .9); step.receiveShadow = true; porch.add(step); }
  var sg = sign("ULSAN SCIENCE HIGH SCHOOL", 0, 4.3, R + 8.48, 6.4, .8, "#ffffff"); scene.remove(sg); porch.add(sg);
  porch.traverse(function(o){ if (o.isMesh){ o.userData.pick = "본관동"; PICKABLE.push(o); } });
  BOXES.push([x - 8, z - 8, x + 8, z + 8]);
})();

// 건물 벽의 글자
function sign(text, x, y, z, w, h, color, rotY){
  var tex = canvasTex(1024, 128, function(g, cw, ch){
    g.clearRect(0, 0, cw, ch); g.fillStyle = color;
    // 글씨가 길면 그림 폭에 다 들어가도록 글자 크기를 줄임(잘리지 않게)
    var fs = 88, font = function(n){ return "800 " + n + "px 'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',sans-serif"; };
    g.font = font(fs); var tw = g.measureText(text).width; if (tw > cw * .94){ fs = Math.floor(fs * cw * .94 / tw); g.font = font(fs); }
    g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, cw / 2, ch / 2 + 4);
  });
  tex.wrapS = tex.wrapT = 1001;
  var m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false}));
  m.position.set(x, y, z); m.rotation.y = rotY || 0; scene.add(m);
  return m;
}
own("본관동", sign("울 산 과 학 고 등 학 교", wx(878), 4 * FH + .62, wz(470) + .06, 27, 1.25, "#2c5aa8"));
// '학교' 아래 뚫린 통로: 흰 기둥 3개, 바닥, 천장 불빛
(function(){
  var cm = lam("#f1efea");
  [930, 949, 968].forEach(function(px){ var c = new T.Mesh(new T.CylinderGeometry(.35, .35, FH, 12), cm); c.position.set(wx(px), FH / 2, wz(468)); c.castShadow = true; scene.add(c); own("본관동", c); });
  var fl = new T.Mesh(new T.PlaneGeometry((972 - 926) * S, (470 - 432) * S), lam("#cfc9bf")); fl.rotation.x = -Math.PI / 2; fl.position.set(wx(949), .12, wz(451)); fl.receiveShadow = true; scene.add(fl); own("본관동", fl);
  BOXES.push([wx(926), wz(384), wx(972), wz(432)]);
})();
own("실험동", sign("실 험 동", wx(476), 1 * FH + 1.2, wz(287) + .06, 9, 1.3, "#c8a24a"));

// ---------- 주차장 지붕(태양광), 그늘막, 정문 ----------
function canopy(x1, y1, x2, y2, h, mat, tilt){
  var w = (x2 - x1) * S, d = (y2 - y1) * S;
  var top = new T.Mesh(new T.BoxGeometry(w, .3, d), mat); top.position.set(wx((x1 + x2) / 2), h, wz((y1 + y2) / 2)); top.rotation.x = tilt || 0; top.castShadow = true; top.receiveShadow = true; scene.add(top);
  var pm = lam("#d7d7d2");
  for (var i = 0; i <= Math.floor(w / 8); i++){
    var p = new T.Mesh(new T.CylinderGeometry(.15, .15, h, 6), pm); p.position.set(wx(x1) + 1 + i * 8, h / 2, wz((y1 + y2) / 2)); scene.add(p);
  }
  top.userData.pick = "주차장"; PICKABLE.push(top);
}
var solarTex = canvasTex(64, 64, function(g, w, h){ g.fillStyle = "#1d2f55"; g.fillRect(0, 0, w, h); g.strokeStyle = "#5a77a8"; g.lineWidth = 2; for (var i = 0; i <= 4; i++){ g.beginPath(); g.moveTo(i * 16, 0); g.lineTo(i * 16, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 16); g.lineTo(w, i * 16); g.stroke(); } });
solarTex.repeat.set(10, 2);
var SOLAR = lam("#fff", {map: solarTex}), WHITE_ROOF = lam("#e8e6e0");
canopy(345, 352, 542, 402, 3.4, SOLAR, -.12);
canopy(345, 482, 542, 536, 3.4, SOLAR, -.12);
canopy(274, 338, 336, 352, 2.8, WHITE_ROOF);
canopy(274, 425, 542, 450, 2.8, WHITE_ROOF);
canopy(274, 585, 542, 610, 2.8, WHITE_ROOF);
// 운동장 가 흰 줄무늬 그늘막(벤치)
var stripeTex = canvasTex(64, 16, function(g, w, h){ for (var i = 0; i < 8; i++){ g.fillStyle = i % 2 ? "#f3efe8" : "#c96d4f"; g.fillRect(i * 8, 0, 8, h); } });
stripeTex.repeat.set(3, 1);
var STRIPE = lam("#fff", {map: stripeTex});
[[480, 690, 540, 708], [560, 690, 620, 708], [652, 676, 722, 712], [750, 690, 810, 708], [830, 690, 890, 708]].forEach(function(b){
  var w = (b[2] - b[0]) * S, d = (b[3] - b[1]) * S, g = new T.Group();
  var roof = new T.Mesh(new T.CylinderGeometry(d / 2, d / 2, w, 12, 1, true, 0, Math.PI), STRIPE); roof.rotation.z = Math.PI / 2; roof.position.y = 2.6; roof.material.side = T.DoubleSide; roof.castShadow = true; g.add(roof);
  var bench = new T.Mesh(new T.BoxGeometry(w * .9, .45, .6), lam("#8a6a4a")); bench.position.y = .45; g.add(bench);
  g.position.set(wx((b[0] + b[2]) / 2), 0, wz((b[1] + b[3]) / 2)); scene.add(g);
});
// 정문 기둥과 차단기
(function(){
  var m = lam("#d9d6cf");
  [[300, 1300], [342, 1300]].forEach(function(p){ var c = new T.Mesh(new T.BoxGeometry(1.4, 3.2, 1.4), m); c.position.set(wx(p[0]), 1.6, wz(p[1])); c.castShadow = true; c.userData.pick = "정문"; scene.add(c); PICKABLE.push(c); });
  var bar = new T.Mesh(new T.BoxGeometry(6, .15, .15), lam("#e8c43a")); bar.position.set(wx(321), 1.1, wz(1300)); scene.add(bar);
  sign("울산과학고등학교", wx(300), 2.4, wz(1300) + .75, 3.2, .45, "#2a3f6b");
})();
// 쓰레기장·충전소 같은 작은 것
[[1288, 562, 1306, 576, "#4e7a4e", "전기차충전소"], [1272, 690, 1292, 710, "#5f6a72", "전기차충전소"], [1290, 662, 1310, 676, "#3f6e8a", "전기차충전소"], [1180, 70, 1235, 108, "#8a8f94", "재활용 쓰레기장"]].forEach(function(b){
  var m = new T.Mesh(new T.BoxGeometry((b[2] - b[0]) * S, 2.2, (b[3] - b[1]) * S), lam(b[4])); m.position.set(wx((b[0] + b[2]) / 2), 1.1 + walkH(wx((b[0] + b[2]) / 2), wz((b[1] + b[3]) / 2)), wz((b[1] + b[3]) / 2)); m.castShadow = true; m.userData.pick = b[5]; scene.add(m); PICKABLE.push(m);
});

// ---------- 나무 (한 번에 많이 그리기) ----------
var TREES = {ginkgo: [], round: [], pine: []}, TREEMESH = [];
function rowY(x, y1, y2, step, kind){ for (var y = y1; y <= y2; y += step) TREES[kind].push([x, y]); }
function rowX(y, x1, x2, step, kind){ for (var x = x1; x <= x2; x += step) TREES[kind].push([x, y]); }
rowY(352, 620, 1250, 24, "ginkgo"); rowY(291, 640, 1250, 24, "ginkgo"); rowY(448, 620, 1185, 24, "ginkgo"); rowX(1238, 352, 935, 24, "ginkgo");
rowX(682, 470, 640, 30, "round"); rowX(682, 740, 900, 30, "round");
rowY(560, 370, 610, 30, "round");
[[700, 498], [870, 498], [700, 618], [870, 618], [760, 505], [810, 505], [760, 612], [810, 612], [720, 535], [850, 535], [720, 585], [850, 585]].forEach(function(p){ TREES.round.push(p); });
[[1180, 640], [1165, 680], [1230, 660], [1110, 680], [940, 680], [1000, 680], [700, 300], [1200, 230], [1260, 230], [1200, 360], [1270, 360]].forEach(function(p){ TREES.round.push(p); });
// 숲: 학교 둘레 (산과 맞닿은 서쪽·북쪽, 동쪽 비탈)
var seed = 7; function rnd(){ seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
function forest(x1, y1, x2, y2, n){ for (var i = 0; i < n; i++) TREES.pine.push([x1 + rnd() * (x2 - x1), y1 + rnd() * (y2 - y1), .8 + rnd() * .7]); }
forest(-700, -200, 240, 1150, COARSE ? 380 : 600);
forest(-300, -900, 1700, 25, COARSE ? 420 : 700);
forest(1345, 30, 1700, 460, COARSE ? 90 : 150);
// 코트 동쪽 길과 산비탈 사이 숲(길 위엔 나무 없음)
(function(){
  function eastOfRoad(x, y){ for (var i = 1; i < EROAD.length; i++){ var a = EROAD[i - 1], b = EROAD[i]; if (y >= a[1] && y <= b[1]){ var t = (y - a[1]) / (b[1] - a[1]); return x > a[0] + (b[0] - a[0]) * t + 26; } } return false; }
  for (var i = 0, n = 0; i < 900 && n < (COARSE ? 70 : 110); i++){
    var x = 940 + rnd() * 480, y = 846 + rnd() * 440;
    if (!eastOfRoad(x, y) || y < 874) continue;
    TREES.pine.push([x, y, .7 + rnd() * .6]); n++;
  }
  [[985, 1030], [1000, 1080], [975, 1130], [1030, 1010]].forEach(function(p){ TREES.round.push(p); });
})();
forest(1500, 300, 1900, 1400, COARSE ? 80 : 140);
forest(-300, 1310, 1100, 1700, COARSE ? 60 : 110);
(function(){
  var dummy = new T.Object3D();
  function inst(geo, mat, list, place){
    var m = new T.InstancedMesh(geo, mat, list.length);
    list.forEach(function(p, i){ place(dummy, p); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix); });
    m.castShadow = true; m.receiveShadow = false; scene.add(m);
    // 폭탄 놀이용: 나무마다 자리와 처음 모양을 기억해 둠(되돌리기)
    var wpos = new Float32Array(list.length * 2), orig = [];
    list.forEach(function(p, i){ wpos[i * 2] = wx(p[0]); wpos[i * 2 + 1] = wz(p[1]); var mm = new T.Matrix4(); m.getMatrixAt(i, mm); orig.push(mm); });
    TREEMESH.push({mesh: m, list: list, wpos: wpos, orig: orig, gone: new Uint8Array(list.length)});
    return m;
  }
  var trunk = new T.CylinderGeometry(.25, .35, 1, 5); trunk.translate(0, .5, 0);
  var all = TREES.ginkgo.concat(TREES.round);
  inst(trunk, lam("#6b4b33"), all, function(d, p){ d.position.set(wx(p[0]), walkH(wx(p[0]), wz(p[1])), wz(p[1])); d.scale.set(1, 2.6, 1); d.rotation.set(0, 0, 0); });
  var gk = new T.ConeGeometry(1.7, 5.6, 7); gk.translate(0, 5.2, 0);
  inst(gk, lam("#e2b93b"), TREES.ginkgo, function(d, p){ d.position.set(wx(p[0]), walkH(wx(p[0]), wz(p[1])), wz(p[1])); d.scale.setScalar(.9 + (p[1] % 7) / 30); });
  var rd = new T.SphereGeometry(2.6, 8, 6); rd.translate(0, 4.4, 0);
  inst(rd, lam("#4f8a3f"), TREES.round, function(d, p){ d.position.set(wx(p[0]), walkH(wx(p[0]), wz(p[1])), wz(p[1])); d.scale.set(1, .85, 1); });
  var pn = new T.ConeGeometry(3.4, 10, 6); pn.translate(0, 5, 0);
  inst(pn, lam("#2f5e35"), TREES.pine, function(d, p){ var x = wx(p[0]), z = wz(p[1]); d.position.set(x, hgt(x, z) - .5, z); d.scale.setScalar(p[2]); d.rotation.y = p[0]; });
})();

// ---------- 뒷산 ----------
(function(){
  // 멀리 보이는 아파트(남동쪽)
  var am = lam("#d8d5cf");
  for (var i = 0; i < 6; i++){ var fl = 16 + (i % 3) * 4, ah = fl * FH + PARM, am2 = facade("white", fl).mat, a = new T.Mesh(boxGeo(18, ah, 14, 5, 4), [am2, am2, ROOF.light, ROOF.light, am2, am2]); a.position.set(330 + i * 34, ah / 2, 200 + i * 22); scene.add(a); }
})();

// ---------- 밤 불빛 ----------
var night = false;
function setNight(on){
  night = on;
  scene.background.copy(on ? NIGHT : SKY); scene.fog.color.copy(on ? NIGHT : SKY);
  hemi.intensity = on ? .35 : 1.25; sun.intensity = on ? .25 : 2.2; sun.color.set(on ? "#9fb6ff" : "#fff4e0");
  for (var k in FAC){ var m = FAC[k].mat; m.emissive.set(on ? "#ffffff" : "#000000"); m.emissiveMap = on ? FAC[k].lit : null; m.emissiveIntensity = on ? 1 : 0; m.needsUpdate = true; }
  $("bTime").textContent = on ? "☀️ 낮" : "🌙 밤";
  ask();
}

// ---------- 카메라 ----------
var controls = new T.OrbitControls(camera, cv);
controls.target.set(10, 0, -25);
controls.enableDamping = true; controls.dampingFactor = .09;
controls.maxPolarAngle = Math.PI * .47; controls.minDistance = 18; controls.maxDistance = 520;
controls.screenSpacePanning = false;
controls.touches = {ONE: 0, TWO: 2};  // 한 손가락 돌리기, 두 손가락 크게·옮기기
controls.update();
var VIEWS = [
  ["전체", [-40, 150, 230], [10, 0, -25]],
  ["정문에서", [wx(330), 9, wz(1340)], [wx(560), 6, wz(760)]],
  ["본관 앞", [wx(780), 22, wz(760)], [wx(760), 10, wz(420)]],
  ["위에서", [0.1, 330, 10], [0, 0, 0]],
  ["운동장", [wx(1000), 30, wz(1260)], [wx(690), 0, wz(900)]],
  ["실험동", [wx(330), 26, wz(470)], [wx(420), 8, wz(240)]],
  ["계단", [wx(520), 16, wz(430)], [wx(600), 3, wz(300)]],
  ["기숙사", [wx(1450), 40, wz(700)], [wx(1220), 8, wz(330)]],
  ["뒷산에서", [wx(800), 120, wz(-450)], [wx(800), 0, wz(500)]]
];
var fly = null;
function flyTo(pos, tgt, ms){
  var p1 = new T.Vector3().fromArray(pos), t1 = new T.Vector3().fromArray(tgt);
  if (camera.aspect < 1) p1.sub(t1).multiplyScalar(Math.min(1.3, 1 / camera.aspect * .6)).add(t1);   // 세로 화면은 조금 뒤로 물러나 건물이 잘리지 않게
  fly = {t0: performance.now(), ms: ms || 1100, p0: camera.position.clone(), t0v: controls.target.clone(), p1: p1, t1: t1};
  ask();
}
VIEWS.forEach(function(v){ var b = el("button", "", v[0]); b.onclick = function(){ if (walk) setWalk(false); flyTo(v[1], v[2]); }; $("views").appendChild(b); });

// ---------- 걷기 ----------
var walk = false, yaw = 0, pitch = 0, joy = {x: 0, y: 0, id: null}, look = null;
function setWalk(on){
  walk = on; controls.enabled = !on;
  $("bWalk").classList.toggle("on", on); $("bWalk").setAttribute("aria-pressed", on);
  $("joy").hidden = !on;
  if (on){
    closeSheet();
    camera.position.set(wx(321), 1.7, wz(1282)); yaw = 0; pitch = 0.02;   // 정문 안쪽에서 북쪽을 봄
    hint("왼쪽 동그라미로 걷고, 화면을 끌어 둘러보세요");
  } else {
    flyTo(VIEWS[0][1], VIEWS[0][2], 900);
  }
  ask();
}
function blocked(x, z){
  if (x < wx(250) || x > wx(1340) || z < wz(20) || z > wz(1300)) return true;
  for (var i = 0; i < BOXES.length; i++){ var b = BOXES[i]; if (b.terrace && Math.abs(walkH(x, z) - walkH(camera.position.x, camera.position.z)) < .8) continue; if (x > b[0] && x < b[2] && z > b[1] && z < b[3]) return true; }
  return false;
}
var joyEl = $("joy"), knob = joyEl.firstChild;
joyEl.addEventListener("pointerdown", function(e){ joy.id = e.pointerId; joyEl.setPointerCapture(e.pointerId); joyMove(e); e.preventDefault(); });
joyEl.addEventListener("pointermove", function(e){ if (e.pointerId === joy.id) joyMove(e); });
function joyEnd(e){ if (e.pointerId !== joy.id) return; joy.id = null; joy.x = joy.y = 0; knob.style.transform = ""; }
joyEl.addEventListener("pointerup", joyEnd); joyEl.addEventListener("pointercancel", joyEnd);
function joyMove(e){
  var r = joyEl.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), L = Math.hypot(dx, dy), M = r.width / 2 - 10;
  if (L > M){ dx *= M / L; dy *= M / L; }
  joy.x = dx / M; joy.y = dy / M; knob.style.transform = "translate(" + dx + "px," + dy + "px)"; ask();
}
var KEYS = {};
addEventListener("keydown", function(e){ KEYS[e.key.toLowerCase()] = 1; if (walk) ask(); });
addEventListener("keyup", function(e){ KEYS[e.key.toLowerCase()] = 0; });

// ---------- 누르기(건물 고르기) ----------
var ray = new T.Raycaster(), down = null;
cv.addEventListener("pointerdown", function(e){
  down = {x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId};
  if (walk){ look = {x: e.clientX, y: e.clientY, id: e.pointerId}; cv.setPointerCapture(e.pointerId); }
  hideHint();
});
cv.addEventListener("pointermove", function(e){
  if (walk && look && e.pointerId === look.id){
    yaw -= (e.clientX - look.x) * .005; pitch = Math.max(-1.2, Math.min(1.2, pitch - (e.clientY - look.y) * .004));
    look.x = e.clientX; look.y = e.clientY; ask();
  }
});
cv.addEventListener("pointerup", function(e){
  if (look && e.pointerId === look.id) look = null;
  if (!down || e.pointerId !== down.id) return;
  var moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t; down = null;
  if (moved > 8 || dt > 600) return;
  var r = cv.getBoundingClientRect();
  ray.setFromCamera(new T.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), camera);
  if (BOOM.on){ var hb2 = ray.intersectObjects(PICKABLE.concat([ground]), false)[0]; if (hb2) bombAt(hb2.point); ask(); return; }
  var hit = ray.intersectObjects(PICKABLE, false)[0];
  if (hit) openPick(hit.object.userData.pick); else closeSheet();
});
cv.addEventListener("dblclick", function(){ if (!walk) flyTo(VIEWS[0][1], VIEWS[0][2]); });

// ---------- 설명 칸 ----------
var ROOMS = null, selId = null, glow = [];
var GLOW = new T.MeshBasicMaterial({color: "#ff3fa8", transparent: true, opacity: .2, depthWrite: false});
var SLAB = new T.MeshBasicMaterial({color: "#ffd23f", transparent: true, opacity: .55, depthWrite: false});
function clearGlow(){ glow.forEach(function(m){ scene.remove(m); m.geometry.dispose(); }); glow = []; }
function showGlow(id, floor){
  clearGlow();
  (BLD_MESH[id] || []).forEach(function(m){
    var p = m.geometry.parameters, s = new T.Mesh(new T.BoxGeometry(p.width + .6, p.height + .6, p.depth + .6), GLOW);
    s.position.copy(m.position); scene.add(s); glow.push(s);
    var top = m.position.y + p.height / 2, bot = m.position.y - p.height / 2;
    if (floor){   // 고른 층 높이에 노란 띠
      var y = (floor - 1) * FH + FH / 2;
      if (y > bot && y < top){ var f = new T.Mesh(new T.BoxGeometry(p.width + 1.2, FH * .9, p.depth + 1.2), SLAB); f.position.set(m.position.x, y, m.position.z); scene.add(f); glow.push(f); }
    }
  });
  ask();
}
function bucket(t, fi, dormY){
  var n = t[4], b = t[6];
  if (/천체관측/.test(n)) return "천체관측실";
  if (b === "본관동" && /체육|GYM|탈의|무대|대기실|공조실/.test(n)) return "체육관";
  if (b === "" ) return "기숙사A";
  if (b === "기숙사"){
    var m = /^(?:외부인숙소\s*)?([ABC])\d{3}$/.exec(n);
    if (m) return "기숙사" + m[1];
    var best = "기숙사A", bd = 1e9;
    for (var k in dormY){ var d = Math.abs(dormY[k] - t[1]); if (d < bd){ bd = d; best = k; } }
    return best;
  }
  return b;
}
function loadRooms(){
  if (ROOMS) return Promise.resolve(ROOMS);
  return fetch("/api/map?v=2").then(function(r){ return r.json(); }).then(function(MAP){
    ROOMS = {};
    (MAP || []).forEach(function(f, fi){
      var fl = parseInt(f.n, 10) || fi + 1, dormY = {}, cnt = {};
      f.t.forEach(function(t){ var m = /^(?:외부인숙소\s*)?([ABC])\d{3}$/.exec(t[4]); if (t[6] === "기숙사" && m){ var k = "기숙사" + m[1]; dormY[k] = (dormY[k] || 0) + t[1]; cnt[k] = (cnt[k] || 0) + 1; } });
      for (var k in dormY) dormY[k] /= cnt[k];
      f.t.forEach(function(t, ti){
        if (!t[4]) return;
        var id = bucket(t, fi, dormY);
        var by = ROOMS[id] = ROOMS[id] || {};
        (by[fl] = by[fl] || []).push({name: t[4], num: t[5], href: "/#room=" + fi + "." + ti});
      });
    });
    return ROOMS;
  }).catch(function(){ ROOMS = null; return {}; });
}
function openPick(id){
  var info = INFO[id] || {sub: ""};
  if (info.same){ id = info.same; info = INFO[id]; }
  selId = id;
  $("shName").textContent = info.name || id; $("shSub").textContent = info.sub || "";
  $("shFl").textContent = ""; $("shRooms").textContent = "";
  $("sheet").classList.remove("hide"); $("views").style.transform = "translateY(200%)";
  markTag(id); showGlow(id, 0); lookAtPick(id);
  if (!info.map){ $("shRooms").appendChild(el("p", "", "건물이 아닌 곳이라 교실 목록이 없어요.")); return; }
  $("shRooms").appendChild(el("p", "", "교실을 불러오는 중…"));
  loadRooms().then(function(R){
    if (selId !== id) return;
    var by = R[id] || {}, fls = Object.keys(by).map(Number).sort(function(a, b){ return a - b; });
    $("shRooms").textContent = "";
    if (!fls.length){ $("shRooms").appendChild(el("p", "", "이 건물의 교실 정보가 아직 없어요.")); return; }
    fls.forEach(function(f, k){
      var b = el("button", "", f + "층"); b.onclick = function(){ pickFloor(id, by, f); };
      b.dataset.f = f; $("shFl").appendChild(b);
    });
    pickFloor(id, by, fls[0]);
  });
}
function pickFloor(id, by, f){
  [].forEach.call($("shFl").children, function(b){ b.classList.toggle("on", +b.dataset.f === f); });
  var box = $("shRooms"); box.textContent = "";
  (by[f] || []).forEach(function(r){
    var a = el("a"); a.href = r.href; a.appendChild(el("b", "", r.name)); a.appendChild(el("span", "", (r.num ? r.num + " · " : "") + "평면도 ⟩"));
    box.appendChild(a);
  });
  var g = el("a", "go2d", f + "층 평면도 열기"); g.href = (by[f] && by[f][0]) ? by[f][0].href : "/#s-map"; box.appendChild(g);
  showGlow(id, f);
}
// 고른 건물 쪽으로 카메라를 옮김. 아래 설명 칸에 가리지 않게 건물이 화면 위쪽에 오도록 목표점을 카메라 쪽으로 당김
function lookAtPick(id){
  if (walk) return;
  var ms = BLD_MESH[id], c = new T.Vector3(), n = 0;
  if (ms) ms.forEach(function(m){ c.add(m.position); n++; });
  else { var t = TAGS.find(function(t){ return t[0] === id; }); if (!t) return; c.set(wx(t[1]), 0, wz(t[2])); n = 1; }
  c.divideScalar(n); c.y = 6;
  var dir = camera.position.clone().sub(controls.target); dir.y = 0; if (dir.lengthSq() < 1) dir.set(0, 0, 1); dir.normalize();
  var dist = Math.min(130, Math.max(70, camera.position.distanceTo(controls.target)));
  var tgt = c.clone().addScaledVector(dir, innerWidth < 760 ? dist * .28 : 0);
  var pos = tgt.clone().addScaledVector(dir, dist * .75); pos.y = dist * .6;
  fly = {t0: performance.now(), ms: 900, p0: camera.position.clone(), t0v: controls.target.clone(), p1: pos, t1: tgt}; ask();
}
function closeSheet(){ selId = null; $("sheet").classList.add("hide"); $("views").style.transform = ""; markTag(null); clearGlow(); }
$("shX").onclick = closeSheet;
addEventListener("keydown", function(e){ if (e.key === "Escape") closeSheet(); });

// ---------- 이름표 ----------
var tagEls = TAGS.map(function(t){
  var d = el("div", "tag" + (t[4] ? " small" : ""), (INFO[t[0]] && INFO[t[0]].name) || t[0]);
  d.onclick = function(){ openPick(t[0]); };
  $("tags").appendChild(d);
  return {el: d, id: t[0], v: new T.Vector3(wx(t[1]), t[3], wz(t[2])), small: !!t[4]};
});
function markTag(id){ tagEls.forEach(function(t){ t.el.classList.toggle("sel", t.id === id); }); }
var tmp = new T.Vector3();
function placeTags(){
  if ($("tags").classList.contains("off")) return;
  var w = cv.clientWidth, h = cv.clientHeight;
  tagEls.forEach(function(t){
    tmp.copy(t.v).project(camera);
    var dist = camera.position.distanceTo(t.v);
    var show = tmp.z < 1 && tmp.x > -1.1 && tmp.x < 1.1 && tmp.y > -1.1 && tmp.y < 1.2 && dist < (t.small ? 260 : 700) && (!walk || dist < 120);
    t.el.style.display = show ? "" : "none";
    if (show) t.el.style.transform = "translate(" + ((tmp.x + 1) / 2 * w).toFixed(1) + "px," + ((1 - tmp.y) / 2 * h).toFixed(1) + "px) translate(-50%,-100%)";
  });
}
$("bTag").onclick = function(){ var off = $("tags").classList.toggle("off"); this.classList.toggle("on", !off); this.setAttribute("aria-pressed", !off); ask(); };
$("bWalk").onclick = function(){ setWalk(!walk); };
$("bTime").onclick = function(){ setNight(!night); };

// ---------- 안내 ----------
var hintT = null;
function hint(s){ var h = $("hint"); h.textContent = s; h.style.opacity = 1; clearTimeout(hintT); hintT = setTimeout(hideHint, 5000); }
function hideHint(){ $("hint").style.opacity = 0; }
hintT = setTimeout(hideHint, 6000);

// ---------- 💣 폭탄 놀이 ----------
// 폭탄이 떨어진 둘레의 건물을 작은 블록(약 2.2m)으로 바꿔서, 가까운 블록은 날아가고 그 위 블록은 무너져 내림. 사람은 없음.
// '되돌리기'를 누르면 처음 모습으로 돌아감. 소리는 브라우저에서 바로 만듦(파일 없음)
var BOOM = {on: false, kind: "small", groups: {}, list: [], bombs: [], fx: [], scorch: [], broken: 0, shake: 0, sound: true, planes: []};
var VB = 2.2, vgeo = new T.BoxGeometry(1, 1, 1), DEB = new Map(), dmy = new T.Object3D();
var FLASH = new T.PointLight("#ffb057", 0, 160, 2); scene.add(FLASH);
function ckey(x, z){ return Math.floor(x / VB) + "," + Math.floor(z / VB); }
function facColor(fac, u, v){
  u = u - Math.floor(u); v = Math.min(.999, Math.max(0, v));
  var px = Math.floor(u * fac.W), py = Math.floor((1 - v) * fac.H), i = (py * fac.W + px) * 4, d = fac.data;
  return [d[i] / 255, d[i + 1] / 255, d[i + 2] / 255];
}
var tmpC = new T.Color();
function hexRGB(h){ return [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255]; }
function voxelize(id){
  if (BOOM.groups[id]) return BOOM.groups[id];
  var ms = BLD_MESH[id]; if (!ms) return null;
  var P = [], SC = [], CO = [], COL = [], LV = [], cols = [];
  ms.forEach(function(m){
    var sp = m.userData.spec; if (!sp) return;
    var cx = m.position.x, cy = m.position.y, cz = m.position.z;
    function put(x, y, z, sx, sy, sz, c, col, lv){ P.push(x, y, z); SC.push(sx, sy, sz); CO.push(c[0], c[1], c[2]); COL.push(col); LV.push(lv); }
    var gray = [.6, .58, .55];
    if (sp.cyl){
      var n = Math.max(2, Math.round(sp.r * 2 / VB)), s = sp.r * 2 / n, ny = Math.max(1, Math.round(sp.h / VB)), sy = sp.h / ny;
      for (var ix = 0; ix < n; ix++) for (var iz = 0; iz < n; iz++){
        var lx = -sp.r + s * (ix + .5), lz = -sp.r + s * (iz + .5), rr = Math.hypot(lx, lz);
        if (rr > sp.r) continue;
        var col = cols.length; cols.push([]);
        var outer = rr > sp.r - s * 1.1, u = Math.atan2(lx, lz) / (Math.PI * 2);
        for (var iy = 0; iy < ny; iy++){
          var ly = -sp.h / 2 + sy * (iy + .5), c = iy === ny - 1 ? [.84, .85, .87] : outer ? facColor(sp.fac, u, (ly + sp.h / 2) / sp.h) : gray;
          put(cx + lx, cy + ly, cz + lz, s, sy, s, c, col, iy);
        }
        if (rr < sp.dome) for (var k = 0, hh = Math.sqrt(sp.dome * sp.dome - rr * rr); k * VB < hh; k++) put(cx + lx, cy + sp.h / 2 + 1 + VB * (k + .5), cz + lz, s, VB, s, [.95, .95, .94], col, ny + k);
      }
      return;
    }
    var nx = Math.max(1, Math.round(sp.w / VB)), ny2 = Math.max(1, Math.round(sp.h / VB)), nz = Math.max(1, Math.round(sp.d / VB));
    var sx = sp.w / nx, sy2 = sp.h / ny2, sz = sp.d / nz, rc = hexRGB(sp.roof);
    for (var ix2 = 0; ix2 < nx; ix2++) for (var iz2 = 0; iz2 < nz; iz2++){
      var col2 = cols.length; cols.push([]);
      var lx2 = -sp.w / 2 + sx * (ix2 + .5), lz2 = -sp.d / 2 + sz * (iz2 + .5);
      for (var iy2 = 0; iy2 < ny2; iy2++){
        var ly2 = -sp.h / 2 + sy2 * (iy2 + .5), v = (ly2 + sp.h / 2) / sp.h, c2;
        if (iy2 === ny2 - 1 && !sp.gable) c2 = rc;
        else if (iz2 === nz - 1) c2 = facColor(sp.fac, (lx2 + sp.w / 2) / sp.w * sp.nx / 4, v);
        else if (iz2 === 0) c2 = facColor(sp.fac, (sp.w / 2 - lx2) / sp.w * sp.nx / 4, v);
        else if (ix2 === nx - 1) c2 = facColor(sp.fac, (sp.d / 2 - lz2) / sp.d * sp.nz / 4, v);
        else if (ix2 === 0) c2 = facColor(sp.fac, (lz2 + sp.d / 2) / sp.d * sp.nz / 4, v);
        else c2 = iy2 === ny2 - 1 ? rc : gray;
        put(cx + lx2, cy + ly2, cz + lz2, sx, sy2, sz, c2, col2, iy2);
      }
      if (sp.gable){   // 경사 지붕도 블록으로 몇 줄
        var half = (sp.w >= sp.d ? sp.d : sp.w) / 2, off = Math.abs(sp.w >= sp.d ? lz2 : lx2), top = sp.gable * (1 - off / half);
        for (var k2 = 0; k2 * sy2 < top - .3; k2++) put(cx + lx2, cy + sp.h / 2 + sy2 * (k2 + .5), cz + lz2, sx, sy2, sz, rc, col2, ny2 + k2);
      }
    }
  });
  var n = LV.length; if (!n) return null;
  var mesh = new T.InstancedMesh(vgeo, lam("#ffffff"), n);
  var G = {id: id, mesh: mesh, n: n, p: new Float32Array(P), s: new Float32Array(SC), v: new Float32Array(n * 3), r: new Float32Array(n * 3), w: new Float32Array(n * 3), st: new Uint8Array(n), col: COL, lv: LV, cols: cols};
  for (var i = 0; i < n; i++){ cols[COL[i]].push(i); mesh.setColorAt(i, tmpC.setRGB(CO[i * 3], CO[i * 3 + 1], CO[i * 3 + 2], T.SRGBColorSpace)); setM(G, i); }
  cols.forEach(function(c){ c.sort(function(a, b){ return LV[a] - LV[b]; }); });
  mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.userData.pick = id; mesh.instanceMatrix.setUsage(35048);
  scene.add(mesh); PICKABLE.push(mesh);
  ms.concat(EXTRA[id] || []).forEach(function(m){ m.visible = false; });
  PICKABLE = PICKABLE.filter(function(m){ return m.visible || m === mesh; });
  BOOM.groups[id] = G; BOOM.list.push(G);
  return G;
}
function setM(G, i){
  if (G.st[i] === 3){ dmy.scale.set(0, 0, 0); }
  else dmy.scale.set(G.s[i * 3] * .97, G.s[i * 3 + 1] * .97, G.s[i * 3 + 2] * .97);
  dmy.position.set(G.p[i * 3], G.p[i * 3 + 1], G.p[i * 3 + 2]);
  dmy.rotation.set(G.r[i * 3], G.r[i * 3 + 1], G.r[i * 3 + 2]);
  dmy.updateMatrix(); G.mesh.setMatrixAt(i, dmy.matrix);
}
var tv = new T.Vector3();
function boxDist(m, c){
  var sp = m.userData.spec; if (!sp) return 1e9;
  if (sp.cyl) return Math.max(0, Math.hypot(c.x - m.position.x, c.z - m.position.z) - sp.r, c.y - m.position.y - sp.h / 2 - 6);
  var dx = Math.max(0, Math.abs(c.x - m.position.x) - sp.w / 2), dy = Math.max(0, Math.abs(c.y - m.position.y) - sp.h / 2 - sp.gable), dz = Math.max(0, Math.abs(c.z - m.position.z) - sp.d / 2);
  return Math.hypot(dx, dy, dz);
}
function explode(c, R){
  for (var id in BLD_MESH){ if (BLD_MESH[id].some(function(m){ return boxDist(m, c) < R; })) voxelize(id); }
  var hitN = 0;
  BOOM.list.forEach(function(G){
    var touched = false;
    for (var i = 0; i < G.n; i++){
      if (G.st[i] === 3) continue;
      var dx = G.p[i * 3] - c.x, dy = G.p[i * 3 + 1] - c.y, dz = G.p[i * 3 + 2] - c.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d > R) continue;
      touched = true; hitN++;
      if (d < R * .38){ G.st[i] = 3; BOOM.broken++; setM(G, i); continue; }
      var k = (R / Math.max(d, 1)) * (9 + Math.random() * 9), inv = 1 / Math.max(d, .1);
      G.st[i] = 1;
      G.v[i * 3] = dx * inv * k + (Math.random() - .5) * 6; G.v[i * 3 + 1] = Math.abs(dy * inv) * k * .6 + 8 + Math.random() * 12; G.v[i * 3 + 2] = dz * inv * k + (Math.random() - .5) * 6;
      G.w[i * 3] = (Math.random() - .5) * 10; G.w[i * 3 + 1] = (Math.random() - .5) * 10; G.w[i * 3 + 2] = (Math.random() - .5) * 10;
      BOOM.broken++;
    }
    if (touched) collapse(G);
  });
  // 나무: 둘레 나무는 쓰러져 사라짐
  TREEMESH.forEach(function(t){
    var changed = false;
    t.list.forEach(function(p, i){
      if (t.gone[i]) return;
      var x = t.wpos[i * 2], z = t.wpos[i * 2 + 1];
      if (Math.hypot(x - c.x, z - c.z) < R * 1.05){ t.gone[i] = 1; dmy.position.set(0, -999, 0); dmy.scale.set(0, 0, 0); dmy.rotation.set(0, 0, 0); dmy.updateMatrix(); t.mesh.setMatrixAt(i, dmy.matrix); changed = true; }
    });
    if (changed) t.mesh.instanceMatrix.needsUpdate = true;
  });
  BOOM.list.forEach(function(G){ G.mesh.instanceMatrix.needsUpdate = true; G.mesh.boundingSphere = null; });
  fxBoom(c, R);
  $("bCount").textContent = "부순 블록 " + BOOM.broken.toLocaleString();
}
// 받침이 사라진 블록은 그 위 블록까지 모두 무너져 내림 (기둥마다 아래에서 위로 살핌)
function collapse(G){
  G.cols.forEach(function(col){
    var ok = true;
    for (var j = 0; j < col.length; j++){
      var i = col[j];
      if (G.st[i] !== 0){ ok = false; continue; }
      if (!ok){ G.st[i] = 1; G.v[i * 3] = (Math.random() - .5) * 2; G.v[i * 3 + 1] = -Math.random() * 2; G.v[i * 3 + 2] = (Math.random() - .5) * 2; G.w[i * 3] = (Math.random() - .5) * 3; G.w[i * 3 + 2] = (Math.random() - .5) * 3; }
    }
  });
}
function physics(dt){
  var moving = 0;
  BOOM.list.forEach(function(G){
    var any = false;
    for (var i = 0; i < G.n; i++){
      if (G.st[i] !== 1) continue;
      any = true; moving++;
      var j = i * 3;
      G.v[j + 1] -= 26 * dt;
      G.p[j] += G.v[j] * dt; G.p[j + 1] += G.v[j + 1] * dt; G.p[j + 2] += G.v[j + 2] * dt;
      G.r[j] += G.w[j] * dt; G.r[j + 1] += G.w[j + 1] * dt; G.r[j + 2] += G.w[j + 2] * dt;
      var key = ckey(G.p[j], G.p[j + 2]), top = DEB.has(key) ? DEB.get(key) : walkH(G.p[j], G.p[j + 2]), hh = G.s[j + 1] / 2;
      if (G.v[j + 1] < 0 && G.p[j + 1] - hh <= top){
        if (G.v[j + 1] < -7){ G.p[j + 1] = top + hh; G.v[j + 1] *= -.22; G.v[j] *= .45; G.v[j + 2] *= .45; G.w[j] *= .5; G.w[j + 2] *= .5; }
        else { G.p[j + 1] = top + hh; G.st[i] = 2; G.r[j] = Math.round(G.r[j] / 1.57) * 1.57 + (Math.random() - .5) * .3; G.r[j + 2] = Math.round(G.r[j + 2] / 1.57) * 1.57 + (Math.random() - .5) * .3; DEB.set(key, top + Math.min(G.s[j + 1], VB) * .8); }
      }
      setM(G, i);
    }
    if (any) G.mesh.instanceMatrix.needsUpdate = true;
  });
  return moving;
}
// ---- 불꽃·연기·충격파·그을림 ----
var fireM = new T.MeshBasicMaterial({color: "#ff8a2a", transparent: true, depthWrite: false, fog: false});
var coreM = new T.MeshBasicMaterial({color: "#fff3c4", transparent: true, depthWrite: false, fog: false, blending: 2});
var smokeG = new T.SphereGeometry(1, 10, 8), ballG = new T.SphereGeometry(1, 20, 14);
var ringG = new T.RingGeometry(.85, 1, 48); ringG.rotateX(-Math.PI / 2);
var scorchTex = canvasTex(128, 128, function(g, w, h){ var r = g.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, "rgba(20,16,12,.95)"); r.addColorStop(.55, "rgba(30,24,18,.7)"); r.addColorStop(1, "rgba(30,24,18,0)"); g.fillStyle = r; g.fillRect(0, 0, w, h); });
var scorchM = new T.MeshBasicMaterial({map: scorchTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2});
function fxBoom(c, R){
  var f = new T.Mesh(ballG, fireM.clone()); f.position.copy(c); scene.add(f);
  var k = new T.Mesh(ballG, coreM.clone()); k.position.copy(c); scene.add(k);
  var ring = new T.Mesh(ringG, new T.MeshBasicMaterial({color: "#fff1d6", transparent: true, depthWrite: false, side: T.DoubleSide})); ring.position.set(c.x, .4, c.z); scene.add(ring);
  BOOM.fx.push({t: 0, T: .6, R: R, fire: f, core: k, ring: ring});
  // 불덩이 여러 개: 노랑 → 주황 → 빨강으로 바뀌며 커지다 사라짐
  for (var q = 0; q < (COARSE ? 6 : 9); q++){
    var pf = new T.Mesh(ballG, fireM.clone());
    pf.position.set(c.x + (Math.random() - .5) * R * .7, Math.max(1, c.y) + Math.random() * R * .45, c.z + (Math.random() - .5) * R * .7);
    BOOM.fx.push({t: -Math.random() * .15, T: .7 + Math.random() * .5, R: R, puff: pf, s0: .25 + Math.random() * .25}); pf.scale.setScalar(.01); scene.add(pf);
  }
  for (var i = 0; i < (COARSE ? 8 : 14); i++){
    var s = new T.Mesh(smokeG, lam(i % 3 ? "#7a746d" : "#55504b", {transparent: true, opacity: .0, depthWrite: false}));
    s.position.set(c.x + (Math.random() - .5) * R * .6, Math.max(1, c.y) + Math.random() * R * .3, c.z + (Math.random() - .5) * R * .6);
    s.scale.setScalar(R * .15); scene.add(s);
    BOOM.fx.push({t: -.25 - Math.random() * .35, T: 2.6 + Math.random() * 1.6, R: R, smoke: s, vy: 4 + Math.random() * 6, vx: (Math.random() - .5) * 3, vz: (Math.random() - .5) * 3});
  }
  if (c.y < 3){
    var sc = new T.Mesh(new T.PlaneGeometry(R * 1.9, R * 1.9), scorchM); sc.rotation.x = -Math.PI / 2; sc.position.set(c.x, .13 + BOOM.scorch.length * .002, c.z); scene.add(sc); BOOM.scorch.push(sc);
    if (BOOM.scorch.length > 40) scene.remove(BOOM.scorch.shift());
  }
  FLASH.position.set(c.x, c.y + 6, c.z); FLASH.intensity = R * R * 350;
  BOOM.shake = Math.min(1.6, R / 9) * Math.max(.25, 1 - camera.position.distanceTo(c) / 400);
  sndBoom(R > 12);
}
function fxStep(dt){
  FLASH.intensity *= Math.pow(.02, dt);
  if (FLASH.intensity < 1) FLASH.intensity = 0;
  BOOM.shake *= Math.pow(.03, dt); if (BOOM.shake < .01) BOOM.shake = 0;
  BOOM.fx = BOOM.fx.filter(function(e){
    e.t += dt; if (e.t < 0) return true;
    var k = e.t / e.T;
    if (e.fire){
      var s = e.R * (.25 + .6 * Math.min(1, e.t / .2));
      e.fire.scale.setScalar(s); e.fire.material.opacity = Math.max(0, .5 - k * .8); e.fire.material.color.setHSL(.09 - k * .06, 1, .55 - k * .2);
      e.core.scale.setScalar(s * .35 * Math.max(0, 1 - k * 2.5)); e.core.material.opacity = Math.max(0, 1 - k * 2.5);
      e.ring.scale.setScalar(e.R * (.5 + k * 2.6)); e.ring.material.opacity = Math.max(0, .9 - k);
      if (k >= 1){ [e.fire, e.core, e.ring].forEach(function(m){ scene.remove(m); m.material.dispose(); }); e.ring.geometry !== ringG && e.ring.geometry.dispose(); return false; }
      return true;
    }
    if (e.puff){
      e.puff.position.y += 5 * dt;
      e.puff.scale.setScalar(e.R * (e.s0 + .35 * Math.sqrt(k)));
      e.puff.material.color.setHSL(.1 - k * .09, 1, .5 - k * .25); e.puff.material.opacity = Math.max(0, .7 * (1 - k));
      if (k >= 1){ scene.remove(e.puff); e.puff.material.dispose(); return false; }
      return true;
    }
    e.smoke.position.y += e.vy * dt; e.smoke.position.x += e.vx * dt; e.smoke.position.z += e.vz * dt; e.vy *= Math.pow(.6, dt);
    e.smoke.scale.setScalar(e.R * (.15 + .5 * Math.sqrt(k)));
    e.smoke.material.opacity = .65 * Math.min(1, k * 6) * (1 - k);
    if (k >= 1){ scene.remove(e.smoke); e.smoke.material.dispose(); return false; }
    return true;
  });
}
// ---- 폭탄·폭격기 ----
var bombG = new T.Group();
(function(){
  var body = new T.Mesh(new T.SphereGeometry(.8, 14, 10), lam("#2b2f36")); body.scale.set(1, 1.9, 1); bombG.add(body);
  var fm = lam("#3a3f48"); [0, Math.PI / 2].forEach(function(r){ var f = new T.Mesh(new T.BoxGeometry(1.8, 1, .08), fm); f.position.y = 1.6; f.rotation.y = r; bombG.add(f); });
  var band = new T.Mesh(new T.CylinderGeometry(.82, .82, .25, 14), lam("#d4a017")); band.position.y = .5; bombG.add(band);
  bombG.traverse(function(o){ o.castShadow = true; });
})();
var planeG = new T.Group();
(function(){
  var m = lam("#6b7480"), d = lam("#4b535d");
  var body = new T.Mesh(new T.CylinderGeometry(1.1, .7, 16, 12), m); body.rotation.x = Math.PI / 2; planeG.add(body);
  var nose = new T.Mesh(new T.SphereGeometry(1.1, 12, 8), m); nose.position.z = -8; planeG.add(nose);
  var wing = new T.Mesh(new T.BoxGeometry(22, .35, 3.2), d); wing.position.z = -1; planeG.add(wing);
  var tail = new T.Mesh(new T.BoxGeometry(7, .3, 1.8), d); tail.position.z = 7; planeG.add(tail);
  var fin = new T.Mesh(new T.BoxGeometry(.3, 3, 2), d); fin.position.set(0, 1.5, 7.2); planeG.add(fin);
  [-6, 6].forEach(function(x){ var e = new T.Mesh(new T.CylinderGeometry(.6, .6, 3, 10), d); e.rotation.x = Math.PI / 2; e.position.set(x, -.5, -1.5); planeG.add(e); });
  planeG.traverse(function(o){ o.castShadow = true; });
})();
function drop(pt, R, delay, from){
  BOOM.bombs.push({pt: pt.clone(), R: R, t: -(delay || 0), T: 1.15, from: from ? from.clone() : null, mesh: null});
}
function bombAt(pt){
  var k = BOOM.kind;
  if (k === "small") drop(pt, 11, 0);
  else if (k === "big") drop(pt, 22, 0);
  else {
    // 폭격기: 카메라가 보는 방향으로 날아가며 폭탄 7개를 줄지어 떨어뜨림
    var dir = new T.Vector3(); camera.getWorldDirection(dir); dir.y = 0; if (dir.lengthSq() < .01) dir.set(0, 0, -1); dir.normalize();
    var start = pt.clone().addScaledVector(dir, -260); start.y = 70;
    var p = planeG.clone(); p.position.copy(start); p.lookAt(start.clone().sub(dir)); scene.add(p);
    BOOM.planes.push({mesh: p, dir: dir, t: 0, T: 5.2, start: start});
    for (var i = 0; i < 7; i++){
      var off = (i - 3) * 13, at = pt.clone().addScaledVector(dir, off);
      var ray2 = new T.Raycaster(new T.Vector3(at.x, 200, at.z), new T.Vector3(0, -1, 0));
      var h = ray2.intersectObjects(PICKABLE.concat([ground]), false)[0]; if (h) at.copy(h.point);
      var rel = (260 + off) / 100 - 1.0;
      var from = at.clone(); from.y = 70;
      drop(at, 12, Math.max(0, rel), from);
    }
    sndPlane();
  }
}
function bombStep(dt){
  BOOM.planes = BOOM.planes.filter(function(pl){
    pl.t += dt; pl.mesh.position.copy(pl.start).addScaledVector(pl.dir, pl.t * 100);
    if (pl.t > pl.T){ scene.remove(pl.mesh); return false; }
    return true;
  });
  BOOM.bombs = BOOM.bombs.filter(function(b){
    b.t += dt; if (b.t < 0) return true;
    if (!b.mesh){ b.mesh = bombG.clone(); scene.add(b.mesh); sndWhistle(b.T); }
    var k = Math.min(1, b.t / b.T), top = b.from ? b.from.y : b.pt.y + 95;
    var sx = b.from ? b.from.x : b.pt.x, sz = b.from ? b.from.z : b.pt.z;
    b.mesh.position.set(sx + (b.pt.x - sx) * k, top + (b.pt.y - top) * k * k, sz + (b.pt.z - sz) * k);
    if (k >= 1){ scene.remove(b.mesh); explode(b.pt, b.R); return false; }
    return true;
  });
}
function resetBoom(){
  BOOM.list.forEach(function(G){ scene.remove(G.mesh); G.mesh.dispose(); });
  PICKABLE = PICKABLE.filter(function(m){ return !m.isInstancedMesh; });
  for (var id in BOOM.groups){ BLD_MESH[id].concat(EXTRA[id] || []).forEach(function(m){ m.visible = true; if (m.userData.pick && PICKABLE.indexOf(m) < 0) PICKABLE.push(m); }); }
  BOOM.groups = {}; BOOM.list = []; DEB.clear(); BOOM.broken = 0;
  BOOM.scorch.forEach(function(s){ scene.remove(s); s.geometry.dispose(); }); BOOM.scorch = [];
  TREEMESH.forEach(function(t){ for (var i = 0; i < t.gone.length; i++) if (t.gone[i]){ t.gone[i] = 0; t.mesh.setMatrixAt(i, t.orig[i]); } t.mesh.instanceMatrix.needsUpdate = true; });
  $("bCount").textContent = "부순 블록 0"; ask();
}
// ---- 소리 ----
var AC = null;
function actx(){ if (!BOOM.sound) return null; if (!AC){ try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return null; } } if (AC.state === "suspended") AC.resume(); return AC; }
function sndBoom(big){
  var a = actx(); if (!a) return;
  var t = a.currentTime, len = Math.floor(a.sampleRate * (big ? 2.4 : 1.5)), buf = a.createBuffer(1, len, a.sampleRate), d = buf.getChannelData(0);
  for (var i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, big ? 2 : 3);
  var src = a.createBufferSource(); src.buffer = buf;
  var lp = a.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.setValueAtTime(big ? 1000 : 1600, t); lp.frequency.exponentialRampToValueAtTime(90, t + (big ? 1.8 : 1.1));
  var gn = a.createGain(); gn.gain.setValueAtTime(big ? .9 : .7, t); gn.gain.exponentialRampToValueAtTime(.001, t + (big ? 2.3 : 1.4));
  src.connect(lp); lp.connect(gn); gn.connect(a.destination); src.start(t);
  var o = a.createOscillator(), og = a.createGain(); o.type = "sine"; o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(28, t + .7);
  og.gain.setValueAtTime(big ? .9 : .6, t); og.gain.exponentialRampToValueAtTime(.001, t + .8); o.connect(og); og.connect(a.destination); o.start(t); o.stop(t + .85);
}
function sndWhistle(dur){
  var a = actx(); if (!a) return;
  var t = a.currentTime, o = a.createOscillator(), g = a.createGain();
  o.type = "sine"; o.frequency.setValueAtTime(1500, t); o.frequency.exponentialRampToValueAtTime(380, t + dur);
  g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.06, t + .15); g.gain.setValueAtTime(.06, t + dur - .08); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g); g.connect(a.destination); o.start(t); o.stop(t + dur + .02);
}
function sndPlane(){
  var a = actx(); if (!a) return;
  var t = a.currentTime, o = a.createOscillator(), g = a.createGain(), lp = a.createBiquadFilter();
  o.type = "sawtooth"; o.frequency.setValueAtTime(70, t); o.frequency.linearRampToValueAtTime(95, t + 2.6); o.frequency.linearRampToValueAtTime(60, t + 5);
  lp.type = "lowpass"; lp.frequency.value = 400;
  g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.12, t + 2.4); g.gain.exponentialRampToValueAtTime(.0001, t + 5);
  o.connect(lp); lp.connect(g); g.connect(a.destination); o.start(t); o.stop(t + 5.1);
}
// ---- 단추 ----
function setBomb(on){
  BOOM.on = on;
  document.body.classList.toggle("boom", on);
  $("bBomb").classList.toggle("on", on); $("bBomb").setAttribute("aria-pressed", on);
  $("bbar").hidden = !on; $("views").hidden = on;
  if (on){ closeSheet(); hint("부수고 싶은 곳을 눌러 보세요 💥"); }
}
[["kSmall", "small"], ["kBig", "big"], ["kPlane", "plane"]].forEach(function(b){
  $(b[0]).onclick = function(){ BOOM.kind = b[1]; ["kSmall", "kBig", "kPlane"].forEach(function(k){ $(k).classList.toggle("on", k === b[0]); }); actx(); };
});
$("kReset").onclick = resetBoom;
$("kSnd").onclick = function(){ BOOM.sound = !BOOM.sound; this.textContent = BOOM.sound ? "🔊" : "🔇"; };
$("bBomb").onclick = function(){ setBomb(!BOOM.on); actx(); };

// ---------- 그리기 (움직일 때만 그려서 배터리 아낌) ----------
var need = true, last = performance.now();
function ask(){ need = true; }
controls.addEventListener("change", ask);
function resize(){
  var w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w < h ? 62 : 50; camera.updateProjectionMatrix(); ask();
}
addEventListener("resize", resize); resize();
var fwd = new T.Vector3();
function frame(now){
  requestAnimationFrame(frame);
  var dt = Math.min(.05, (now - last) / 1000); last = now;
  if (fly){
    var k = Math.min(1, (now - fly.t0) / fly.ms), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    camera.position.lerpVectors(fly.p0, fly.p1, e); controls.target.lerpVectors(fly.t0v, fly.t1, e);
    if (k >= 1) fly = null;
    need = true;
  }
  if (walk){
    var mx = joy.x + (KEYS.d || KEYS.arrowright ? 1 : 0) - (KEYS.a || KEYS.arrowleft ? 1 : 0);
    var mz = joy.y + (KEYS.s || KEYS.arrowdown ? 1 : 0) - (KEYS.w || KEYS.arrowup ? 1 : 0);
    if (mx || mz){
      var sp = 7 * dt, sx = Math.sin(yaw), cz = Math.cos(yaw);
      var nx = camera.position.x + (-sx * -mz + cz * mx) * sp, nz = camera.position.z + (-cz * -mz - sx * mx) * sp;
      if (!blocked(nx, camera.position.z)) camera.position.x = nx;
      if (!blocked(camera.position.x, nz)) camera.position.z = nz;
      camera.position.y = 1.7 + walkH(camera.position.x, camera.position.z);   // 계단·테라스에선 올라감
      need = true;
    }
    fwd.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
    camera.lookAt(camera.position.x + fwd.x, camera.position.y + fwd.y, camera.position.z + fwd.z);
  } else if (controls.update()) need = true;
  if (BOOM.bombs.length || BOOM.planes.length) { bombStep(dt); need = true; }
  if (BOOM.list.length && physics(dt)) need = true;
  if (BOOM.fx.length || FLASH.intensity || BOOM.shake){ fxStep(dt); need = true; }
  if (!need) return;
  need = false;
  var sh = BOOM.shake, ox = (Math.random() - .5) * sh, oy = (Math.random() - .5) * sh, oz = (Math.random() - .5) * sh;
  camera.position.x += ox; camera.position.y += oy; camera.position.z += oz;
  renderer.render(scene, camera);
  camera.position.x -= ox; camera.position.y -= oy; camera.position.z -= oz;
  placeTags();
}
flyTo(VIEWS[0][1], VIEWS[0][2], 1);
requestAnimationFrame(frame);
$("load").hidden = true;
// 앱의 지도에서 '3D' 로 들어올 때 #b=건물 이면 그 건물을 열어 줌
var hb = decodeURIComponent((location.hash.match(/b=([^&]+)/) || [])[1] || "");
if (hb && INFO[hb]) openPick(hb);
addEventListener("hashchange", function(){ var b = decodeURIComponent((location.hash.match(/b=([^&]+)/) || [])[1] || ""); if (INFO[b]) openPick(b); });
</script>
</body>
</html>
"""
