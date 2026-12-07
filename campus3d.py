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
<link rel="modulepreload" href="/3d/three.js?v=187">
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
import * as T from "/3d/three.js?v=187";

var $ = function(id){ return document.getElementById(id); };
function el(tag, cls, txt){ var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

// ---------- 자리 ----------
// 위성 사진(가로 1500칸)의 칸 → 미터. x 는 동쪽(오른쪽), z 는 남쪽(아래쪽)
var S = 0.2, CX = 780, CY = 650, FH = 3.6;
function wx(px){ return (px - CX) * S; }
function wz(py){ return (py - CY) * S; }

// 건물: [이름표 id, x1, y1, x2, y2, 층 수 또는 높이(m, 음수), 모양, 지붕, 바닥 높이(층)]
// 모양: brick 붉은 벽돌, buff 밝은 벽돌(본관), lab 실험동(흰 판·유리), dorm 기숙사, gym 체육관, gray 회색, link 연결다리
var BUILDINGS = [
  ["실험동", 262, 195, 556, 287, 5, "lab", "light"],
  ["실험동", 556, 214, 614, 246, 2, "link", "gray", 2],
  ["탐구동", 612, 228, 866, 283, 5, "brick", "gray"],
  ["탐구동", 627, 283, 668, 384, 5, "brick", "gray"],
  ["창의동", 840, 112, 1022, 190, 4, "brick", "gray"],
  ["창의동", 840, 190, 872, 252, 4, "brick", "gray"],
  ["창의동", 1022, 62, 1090, 215, 3, "buff", "light"],
  ["창의동", 866, 248, 1142, 276, 4, "brick", "gray"],
  ["흡연실", 1026, 32, 1086, 60, 1, "gray", "light"],
  ["본관동", 628, 384, 972, 470, 5, "buff", "gray"],
  ["본관동", 955, 276, 1082, 414, 4, "brick", "dark"],
  ["본관동", 872, 283, 955, 384, 3, "brick", "dark"],
  ["체육관", 965, 414, 1080, 618, -13, "gym", "mint"],
  ["기숙사C", 1140, 133, 1302, 192, 5, "dorm", "mint"],
  ["기숙사B", 1140, 260, 1302, 316, 5, "dorm", "mint"],
  ["기숙사A", 1140, 398, 1302, 446, 5, "dorm", "mint"],
  ["기숙사A", 1246, 446, 1302, 602, 5, "dorm", "mint"],
  ["기숙사A", 1140, 446, 1246, 522, 2, "dorm", "green"],
  ["기숙사A", 1140, 522, 1246, 602, 2, "gray", "dark"],
  ["기숙사", 1118, 118, 1150, 420, 5, "dorm", "mint"],
  ["기숙사", 1150, 192, 1176, 262, 5, "dorm", "mint"],
  ["경비실", 283, 1240, 306, 1268, 1, "white", "dark"]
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
  "경비실": {sub: "정문 옆 경비실", same: "정문"}
};
// 이름표 자리 [id, x, y(위성 사진 칸), 높이(m), 작은 글씨?]
var TAGS = [
  ["본관동", 800, 430, 20], ["탐구동", 740, 255, 20], ["창의동", 930, 150, 16], ["실험동", 400, 240, 20],
  ["체육관", 1022, 515, 15], ["천체관측실", 648, 468, 27], ["기숙사A", 1220, 420, 20], ["기숙사B", 1220, 288, 20], ["기숙사C", 1220, 162, 20],
  ["축구장", 685, 945, 2, 1], ["풋살장", 1047, 792, 2, 1], ["농구장", 1011, 942, 2, 1], ["주차장", 440, 470, 5, 1], ["노벨공원", 785, 560, 4, 1],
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

// ---------- 그림(텍스처) ----------
function canvasTex(w, h, draw, rx, ry){
  var c = document.createElement("canvas"); c.width = w; c.height = h;
  var g = c.getContext("2d"); draw(g, w, h);
  var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping;
  t.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  return t;
}
function noise(g, w, h, a, n){
  for (var i = 0; i < n; i++){ g.fillStyle = "rgba(" + (Math.random() < .5 ? "0,0,0," : "255,255,255,") + (Math.random() * a) + ")"; g.fillRect(Math.random() * w, Math.random() * h, 3 + Math.random() * 5, 2); }
}
// 벽 한 칸 = 가로 4m × 한 층 3.6m. 창문·띠를 그림
function wallTex(base, win, band, kind){
  return canvasTex(128, 116, function(g, w, h){
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    if (kind !== "glass") noise(g, w, h, .09, 260);
    if (kind === "gym"){
      g.fillStyle = win; g.fillRect(56, 14, 16, 70);
      g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(56, 14, 16, 3);
      return;
    }
    if (band){ g.fillStyle = band; g.fillRect(0, h - 12, w, 12); }
    g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(14, 24, 100, 62);
    g.fillStyle = win; g.fillRect(16, 26, 96, 58);
    g.fillStyle = "rgba(255,255,255,.28)"; g.fillRect(16, 26, 96, 10);
    g.fillStyle = "rgba(240,240,240,.9)"; g.fillRect(62, 26, 4, 58); g.fillRect(16, 54, 96, 3);
    if (kind === "lab"){ g.fillStyle = "rgba(255,255,255,.55)"; g.fillRect(0, 0, 6, h); }
  });
}
var TEX = {
  brick: wallTex("#9a5a42", "#4c6077", "#e8e2d8"),
  buff:  wallTex("#b47e5c", "#53687e", "#f0ebe2"),
  lab:   wallTex("#e9e9e4", "#5e7d9c", "#cfd2d4", "lab"),
  dorm:  wallTex("#8d4f3c", "#4a5d70", "#e3ddd2"),
  gym:   wallTex("#92533c", "#3e5266", null, "gym"),
  gray:  wallTex("#b9b6ae", "#58687a", "#dcdad4"),
  white: wallTex("#ecebe6", "#5c7088", null),
  link:  wallTex("#d9dcdf", "#6c8aa8", "#bfc3c6")
};
// 밤에 켜지는 창문 불빛(창문 자리만 노랗고 나머지는 검정). 칸마다 조금씩 다르게 보이도록 4칸×3층을 한 장에 그림
function litTex(kind){
  return canvasTex(512, 348, function(g, w, h){
    g.fillStyle = "#000"; g.fillRect(0, 0, w, h);
    for (var i = 0; i < 4; i++) for (var j = 0; j < 3; j++){
      if (Math.random() < .35) continue;
      g.fillStyle = Math.random() < .5 ? "#ffd27a" : "#fff0c2";
      if (kind === "gym") g.fillRect(i * 128 + 56, j * 116 + 14, 16, 70); else g.fillRect(i * 128 + 16, j * 116 + 26, 96, 58);
    }
  }, 0, 0);
}
var MAT = {}, LIT = {};
function lam(c, extra){ var o = {color: c}; for (var k in extra) o[k] = extra[k]; return new T.MeshLambertMaterial(o); }
for (var k in TEX){ MAT[k] = lam("#ffffff", {map: TEX[k]}); LIT[k] = litTex(k); LIT[k].repeat.set(.25, 1 / 3); }
var ROOF = {gray: lam("#8f959b"), light: lam("#c9ccce"), dark: lam("#6d7378"), mint: lam("#86c9a8"), green: lam("#3f8a64")};

// 모든 면의 무늬가 실제 크기(4m × 3.6m)로 반복되게 상자의 uv 를 고침
function boxGeo(w, h, d, bay){
  var g = new T.BoxGeometry(w, h, d), uv = g.attributes.uv, pos = g.attributes.position, nrm = g.attributes.normal;
  bay = bay || 4;
  for (var i = 0; i < uv.count; i++){
    var nx = nrm.getX(i), ny = nrm.getY(i), x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    if (Math.abs(ny) > .5) uv.setXY(i, x / 8, z / 8);
    else if (Math.abs(nx) > .5) uv.setXY(i, (z + d / 2) / bay, (y + h / 2) / FH);
    else uv.setXY(i, (x + w / 2) / bay, (y + h / 2) / FH);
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
flat(866, 283, 965, 470, "#b8705e", 0.06);
flat(1080, 410, 1142, 668, "#b8705e", 0.06);
flat(340, 662, 452, 1185, "#b8705e", 0.06);            // 서쪽 산책길
flat(1135, 620, 1330, 790, "#686c71", 0.05);           // 동쪽 주차장
flat(1338, 470, 1440, 650, "#7a5a3c", 0.05, "텃밭");
for (var i = 0; i < 6; i++) flat(1346, 482 + i * 28, 1432, 494 + i * 28, "#5f8a3c", 0.07);
var garden = flat(690, 488, 882, 628, "#6d9a4f", 0.08, "노벨공원");
[[735, 558], [785, 558], [835, 558]].forEach(function(p){
  var r = new T.Mesh(new T.CircleGeometry(4.2, 28), lam("#c98b6f")); r.rotation.x = -Math.PI / 2; r.position.set(wx(p[0]), 0.11, wz(p[1])); r.receiveShadow = true; scene.add(r);
});
// 운동장·코트 (선은 그림으로)
function courtTex(bg, kind){
  return canvasTex(512, 512, function(g, w, h){
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    if (kind === "dirt"){ noise(g, w, h, .07, 2500); g.strokeStyle = "rgba(255,255,255,.55)"; g.lineWidth = 3; g.strokeRect(40, 40, w - 80, h - 80); g.beginPath(); g.moveTo(40, h / 2); g.lineTo(w - 40, h / 2); g.stroke(); g.beginPath(); g.arc(w / 2, h / 2, 52, 0, 7); g.stroke(); g.strokeRect(w / 2 - 90, 40, 180, 70); g.strokeRect(w / 2 - 90, h - 110, 180, 70); return; }
    g.strokeStyle = "#f4f7fb"; g.lineWidth = 5; g.strokeRect(20, 20, w - 40, h - 40);
    g.beginPath(); g.moveTo(20, h / 2); g.lineTo(w - 20, h / 2); g.stroke();
    g.beginPath(); g.arc(w / 2, h / 2, 60, 0, 7); g.stroke();
    g.beginPath(); g.arc(w / 2, 20, 150, 0, Math.PI); g.stroke(); g.beginPath(); g.arc(w / 2, h - 20, 150, Math.PI, 2 * Math.PI); g.stroke();
  });
}
flat(455, 712, 918, 1178, null, 0.07, "축구장", lam("#fff", {map: courtTex("#d8c4a2", "dirt")}));
flat(965, 700, 1132, 888, null, 0.08, "풋살장", lam("#fff", {map: courtTex("#3f76c4")}));
var bk = flat(942, 898, 1080, 988, null, 0.08, "농구장", lam("#fff", {map: courtTex("#4a88d6")}));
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
goal(686, 722); goal(686, 1168);
[[1011, 902], [1011, 984]].forEach(function(p, k){
  var g = new T.Group(), pole = new T.Mesh(new T.CylinderGeometry(.12, .12, 3.4, 6), lam("#e9e9e9")); pole.position.y = 1.7; g.add(pole);
  var bd = new T.Mesh(new T.BoxGeometry(1.8, 1.1, .08), lam("#ffffff")); bd.position.set(0, 3.3, k ? -.4 : .4); g.add(bd);
  g.position.set(wx(p[0]), 0, wz(p[1])); scene.add(g);
});

// ---------- 건물 ----------
var BLD_MESH = {};
function addBox(id, x1, y1, x2, y2, fl, st, roof, base){
  var h = fl < 0 ? -fl : fl * FH, w = (x2 - x1) * S, d = (y2 - y1) * S, y0 = (base || 0) * FH;
  var wall = MAT[st] || MAT.gray, r = ROOF[roof] || ROOF.gray;
  var m = new T.Mesh(boxGeo(w, h, d), [wall, wall, r, r, wall, wall]);
  m.position.set(wx((x1 + x2) / 2), y0 + h / 2, wz((y1 + y2) / 2));
  m.castShadow = m.receiveShadow = true;
  m.userData.pick = id; scene.add(m); PICKABLE.push(m);
  (BLD_MESH[id] = BLD_MESH[id] || []).push(m);
  if (!base) BOXES.push([wx(x1) - .4, wz(y1) - .4, wx(x2) + .4, wz(y2) + .4]);   // 걷기 때 못 들어가는 곳
  // 옥상 난간(얇은 테두리)
  var pm = lam("#e4e1da"), t = .35, ph = .9;
  [[w + t, t, 0, -d / 2], [w + t, t, 0, d / 2], [t, d, -w / 2, 0], [t, d, w / 2, 0]].forEach(function(p){
    var e = new T.Mesh(new T.BoxGeometry(p[0], ph, p[1]), pm); e.position.set(m.position.x + p[2], y0 + h + ph / 2, m.position.z + p[3]); e.castShadow = true; scene.add(e);
  });
  return m;
}
BUILDINGS.forEach(function(b){ addBox(b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8]); });

// 실험동 가운데 파란 유리 벽, 옥상 태양광
(function(){
  var glass = new T.Mesh(new T.BoxGeometry(9, 5 * FH + 1.2, 1.2), lam("#2f4d86"));
  glass.position.set(wx(418), (5 * FH + 1.2) / 2, wz(287) + .2); glass.castShadow = true; glass.userData.pick = "실험동"; scene.add(glass); PICKABLE.push(glass);
  var pm = lam("#22345a");
  for (var i = 0; i < 6; i++){ var p = new T.Mesh(new T.BoxGeometry(10, .2, 4), pm); p.position.set(wx(300 + i * 40), 5 * FH + .6, wz(232)); p.rotation.x = -.25; scene.add(p); }
})();

// 본관 둥근 탑(천체관측실) + 흰 돔
(function(){
  var x = wx(648), z = wz(468), H = 6 * FH;
  var tex = canvasTex(256, 116, function(g, w, h){
    g.fillStyle = "#93a7bf"; g.fillRect(0, 0, w, h); noise(g, w, h, .05, 200);
    g.fillStyle = "#c7d3e0"; g.fillRect(0, h - 14, w, 14);
    g.fillStyle = "#43586f"; for (var i = 0; i < 4; i++) g.fillRect(14 + i * 62, 30, 30, 50);
  });
  tex.repeat.set(4, 6);
  var body = new T.Mesh(new T.CylinderGeometry(7.6, 7.6, H, 40, 1, false), [lam("#fff", {map: tex}), ROOF.light, ROOF.light]);
  body.position.set(x, H / 2, z); body.castShadow = body.receiveShadow = true; body.userData.pick = "천체관측실"; scene.add(body); PICKABLE.push(body);
  var ring = new T.Mesh(new T.CylinderGeometry(8.4, 8.4, .8, 40), lam("#e6e9ec")); ring.position.set(x, H + .4, z); scene.add(ring);
  var dome = new T.Mesh(new T.SphereGeometry(4.8, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), lam("#f2f2f0"));
  dome.position.set(x, H + .8, z); dome.castShadow = true; dome.userData.pick = "천체관측실"; scene.add(dome); PICKABLE.push(dome);
  var slit = new T.Mesh(new T.BoxGeometry(1.1, 4.9, 4.9), lam("#3b4b5c")); slit.position.set(x, H + 1.6, z); slit.scale.set(1, .55, 1); scene.add(slit);
  // 탑 아래 파란 입구 지붕
  var cano = new T.Mesh(new T.BoxGeometry(9, .5, 4), lam("#3a5f9a")); cano.position.set(x + 2, 4.2, z + 9.2); cano.castShadow = true; scene.add(cano);
  BOXES.push([x - 8, z - 8, x + 8, z + 8]);
})();

// 건물 벽의 글자
function sign(text, x, y, z, w, h, color, rotY){
  var tex = canvasTex(1024, 128, function(g, cw, ch){
    g.clearRect(0, 0, cw, ch); g.fillStyle = color; g.font = "800 88px 'Noto Sans KR','Malgun Gothic','Apple SD Gothic Neo',sans-serif";
    g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, cw / 2, ch / 2 + 4);
  });
  tex.wrapS = tex.wrapT = 1001;
  var m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false}));
  m.position.set(x, y, z); m.rotation.y = rotY || 0; scene.add(m);
}
sign("울산과학고등학교", wx(820), 4 * FH + 1.6, wz(470) + .06, 26, 3.2, "#3b2c20");
sign("실 험 동", wx(470), 2 * FH + 1.6, wz(287) + .06, 12, 1.6, "#c8a24a");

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
  var m = new T.Mesh(new T.BoxGeometry((b[2] - b[0]) * S, 2.2, (b[3] - b[1]) * S), lam(b[4])); m.position.set(wx((b[0] + b[2]) / 2), 1.1, wz((b[1] + b[3]) / 2)); m.castShadow = true; m.userData.pick = b[5]; scene.add(m); PICKABLE.push(m);
});

// ---------- 나무 (한 번에 많이 그리기) ----------
var TREES = {ginkgo: [], round: [], pine: []};
function rowY(x, y1, y2, step, kind){ for (var y = y1; y <= y2; y += step) TREES[kind].push([x, y]); }
function rowX(y, x1, x2, step, kind){ for (var x = x1; x <= x2; x += step) TREES[kind].push([x, y]); }
rowY(352, 620, 1250, 24, "ginkgo"); rowY(291, 640, 1250, 24, "ginkgo"); rowY(448, 620, 1185, 24, "ginkgo"); rowX(1238, 352, 935, 24, "ginkgo");
rowX(682, 470, 640, 30, "round"); rowX(682, 740, 900, 30, "round");
rowY(560, 330, 610, 30, "round");
[[700, 498], [870, 498], [700, 618], [870, 618], [760, 505], [810, 505], [760, 612], [810, 612], [720, 535], [850, 535], [720, 585], [850, 585]].forEach(function(p){ TREES.round.push(p); });
[[1180, 640], [1165, 680], [1230, 660], [1110, 680], [940, 680], [1000, 680], [600, 300], [700, 300], [1200, 230], [1260, 230], [1200, 360], [1270, 360]].forEach(function(p){ TREES.round.push(p); });
// 숲: 학교 둘레 (산과 맞닿은 서쪽·북쪽, 동쪽 비탈)
var seed = 7; function rnd(){ seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
function forest(x1, y1, x2, y2, n){ for (var i = 0; i < n; i++) TREES.pine.push([x1 + rnd() * (x2 - x1), y1 + rnd() * (y2 - y1), .8 + rnd() * .7]); }
forest(-700, -200, 240, 1150, COARSE ? 380 : 600);
forest(-300, -900, 1700, 25, COARSE ? 420 : 700);
forest(1345, 30, 1700, 460, COARSE ? 90 : 150);
forest(960, 1000, 1250, 1250, 40);
forest(1500, 300, 1900, 1400, COARSE ? 80 : 140);
forest(-300, 1310, 1100, 1700, COARSE ? 60 : 110);
(function(){
  var dummy = new T.Object3D();
  function inst(geo, mat, list, place){
    var m = new T.InstancedMesh(geo, mat, list.length);
    list.forEach(function(p, i){ place(dummy, p); dummy.updateMatrix(); m.setMatrixAt(i, dummy.matrix); });
    m.castShadow = true; m.receiveShadow = false; scene.add(m); return m;
  }
  var trunk = new T.CylinderGeometry(.25, .35, 1, 5); trunk.translate(0, .5, 0);
  var all = TREES.ginkgo.concat(TREES.round);
  inst(trunk, lam("#6b4b33"), all, function(d, p){ d.position.set(wx(p[0]), 0, wz(p[1])); d.scale.set(1, 2.6, 1); d.rotation.set(0, 0, 0); });
  var gk = new T.ConeGeometry(1.7, 5.6, 7); gk.translate(0, 5.2, 0);
  window.GINKGO = inst(gk, lam("#e2b93b"), TREES.ginkgo, function(d, p){ d.position.set(wx(p[0]), 0, wz(p[1])); d.scale.setScalar(.9 + (p[1] % 7) / 30); });
  var rd = new T.SphereGeometry(2.6, 8, 6); rd.translate(0, 4.4, 0);
  inst(rd, lam("#4f8a3f"), TREES.round, function(d, p){ d.position.set(wx(p[0]), 0, wz(p[1])); d.scale.set(1, .85, 1); });
  var pn = new T.ConeGeometry(3.4, 10, 6); pn.translate(0, 5, 0);
  inst(pn, lam("#2f5e35"), TREES.pine, function(d, p){ var x = wx(p[0]), z = wz(p[1]); d.position.set(x, hgt(x, z) - .5, z); d.scale.setScalar(p[2]); d.rotation.y = p[0]; });
})();

// ---------- 뒷산 ----------
(function(){
  // 멀리 보이는 아파트(남동쪽)
  var am = lam("#d8d5cf");
  for (var i = 0; i < 6; i++){ var a = new T.Mesh(boxGeo(18, 60 + (i % 3) * 15, 14), MAT.white); a.position.set(330 + i * 34, (60 + (i % 3) * 15) / 2, 200 + i * 22); scene.add(a); }
})();

// ---------- 밤 불빛 ----------
var night = false;
function setNight(on){
  night = on;
  scene.background.copy(on ? NIGHT : SKY); scene.fog.color.copy(on ? NIGHT : SKY);
  hemi.intensity = on ? .35 : 1.25; sun.intensity = on ? .25 : 2.2; sun.color.set(on ? "#9fb6ff" : "#fff4e0");
  for (var k in MAT){ MAT[k].emissive.set(on ? "#ffffff" : "#000000"); MAT[k].emissiveMap = on ? LIT[k] : null; MAT[k].emissiveIntensity = on ? 1 : 0; MAT[k].needsUpdate = true; }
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
  for (var i = 0; i < BOXES.length; i++){ var b = BOXES[i]; if (x > b[0] && x < b[2] && z > b[1] && z < b[3]) return true; }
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
      need = true;
    }
    fwd.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
    camera.lookAt(camera.position.x + fwd.x, camera.position.y + fwd.y, camera.position.z + fwd.z);
  } else if (controls.update()) need = true;
  if (!need) return;
  need = false;
  renderer.render(scene, camera);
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
