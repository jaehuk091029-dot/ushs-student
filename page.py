# -*- coding: utf-8 -*-
# 앱 화면(HTML)과 아이콘. 내용을 바꿀 때는 이 파일이 아니라 app.py 의 "설정"을 고치면 됨.

PAGE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>__SCHOOL__</title>
<link rel="manifest" href="/manifest.json">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="icon" href="/icon.png?v=2">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="__SHORT__">
<meta name="theme-color" content="#e9963c">
<style>
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
[hidden]{display:none !important}
html,body{margin:0; background:#fff; color:#222}
body{font-family:"Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",-apple-system,sans-serif; font-size:16px; line-height:1.5; word-break:keep-all}
a{color:inherit; text-decoration:none}
button{font:inherit; cursor:pointer}
.wrap{max-width:1000px; margin:0 auto}

.top{background:#e9963c; text-align:center; padding:calc(env(safe-area-inset-top) + 18px) 16px 16px}
.top img{width:46px; height:46px; border-radius:50%; vertical-align:middle; margin-right:10px}
.top .nm{display:inline-block; vertical-align:middle; text-align:left}
.top b{display:block; font-size:25px; font-weight:800; letter-spacing:-.03em; color:#2a221b}
.top small{display:block; font-size:10.5px; letter-spacing:.06em; color:#7a5a36; font-weight:700; margin-top:-2px}
.bar{background:#6a5f53; color:#fff}
.bar .wrap{display:flex; align-items:stretch; justify-content:space-between}
.bar nav{display:flex; overflow-x:auto}
.bar nav a{padding:12px 13px; font-size:15px; font-weight:700; white-space:nowrap}
.bar nav a:first-child{background:#2b2520}
.bar span{padding:12px 13px; font-size:14px; color:#e6dfd6; white-space:nowrap}

.meal{background:#6a5f53; color:#fff; border-top:1px solid #7b7064}
.meal .wrap{padding:18px 16px 16px}
.mhead{display:flex; justify-content:space-between; align-items:baseline; gap:10px}
.mhead h2{font-size:22px; font-weight:800; margin:0; letter-spacing:-.02em}
.mhead span{font-size:14.5px; color:#e6dfd6}
.meal ul{list-style:none; margin:12px 0 0; padding:0}
.meal li{font-size:18px; padding:3px 0 3px 18px; position:relative}
.meal li:before{content:""; position:absolute; left:2px; top:14px; width:5px; height:5px; background:#3a332c}
.meal .cal{font-size:13px; color:#d8cfc4; margin:8px 0 0}
.meal .empty{font-size:15.5px; color:#e6dfd6; margin:12px 0 0}
.meal .retry{margin-top:8px; background:#fff; border:1px solid #333; padding:5px 12px; font-size:14px}
.mbar{display:flex; gap:6px; margin-top:14px}
.mbar button{background:#fff; color:#333; border:1px solid #4a4138; padding:7px 0; font-size:14.5px; font-weight:700}
.mbar .nav{width:42px}
.tabs{flex:1; display:flex; gap:6px}
.tabs button{flex:1}
.tabs button[aria-selected="true"]{background:#2b2520; color:#fff; border-color:#2b2520}
.tabs button:disabled{opacity:.45; cursor:default}
.row .d{white-space:pre-line}
.noti{margin-top:12px; font-size:14px; color:#e6dfd6; display:flex; flex-wrap:wrap; gap:6px 10px; align-items:center}
.noti button{background:#fff; color:#333; border:1px solid #4a4138; padding:6px 12px; font-size:14px; font-weight:700}
.noti ol{margin:4px 0 0; padding-left:20px; flex-basis:100%; line-height:1.7}
.noti ol li{font-size:14px; padding:0}
.noti ol li:before{display:none}
.noti b{color:#fff}
.noti button.on{background:#2b2520; color:#fff; border-color:#2b2520}
.noti button.nhelp{background:none; border:0; color:#fff; padding:0; font-size:13.5px; font-weight:400; text-decoration:underline}
.noti button:disabled{opacity:.6; cursor:default}
.noti .npick{flex-basis:100%; display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin-bottom:2px}
.noti .npick .cap{flex-basis:100%; font-size:13.5px; color:#e6dfd6}
.noti .npick button{flex:1 1 0; min-width:0; max-width:132px; display:inline-flex; align-items:center; justify-content:center; gap:6px; background:none; color:#e6dfd6; border:1px solid #8f8478; padding:6px 4px; white-space:nowrap}
.noti .npick button:before{content:""; flex:none; box-sizing:border-box; width:15px; height:15px; border:1.5px solid #e6dfd6; font-size:12px; line-height:12px; font-weight:800; text-align:center}
.noti .npick button[aria-pressed="true"]{color:#fff; border-color:#e6dfd6; background:#5b5147}
.noti .npick button[aria-pressed="true"]:before{content:"✓"; background:#fff; border-color:#fff; color:#2b2520}
.today{display:none; margin-top:10px; background:none; border:0; color:#fff; font-size:14px; text-decoration:underline; padding:0}
.today.on{display:inline-block}

.body{padding-bottom:calc(env(safe-area-inset-bottom) + 30px)}
section{padding:22px 16px 18px; border-bottom:1px solid #d9d9d9}
.shead{display:flex; justify-content:space-between; align-items:baseline; margin-bottom:8px}
.shead h3{font-size:22px; font-weight:800; letter-spacing:-.03em; margin:0}
.shead h3 i{font-style:normal; color:#e0a04a}
.shead a{font-size:14.5px; color:#333}
.shead .shl{display:flex; gap:12px; align-items:baseline}
.shead .caled{color:#8a8178; font-size:13.5px; text-decoration:underline; text-underline-offset:2px}
.row{display:flex; gap:12px; align-items:baseline; padding:5px 0 5px 18px; position:relative; font-size:17px}
.row:before{content:""; position:absolute; left:2px; top:16px; width:5px; height:5px; background:#333}
.row .body2{flex:1; min-width:0}
.row .t{display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap}
.row .d{display:block; font-size:13.5px; color:#777; white-space:pre-line}
.row .side{font-size:16px; color:#444; white-space:nowrap; font-variant-numeric:tabular-nums}
.row .tag{color:#b9772a; font-weight:700; margin-right:6px}
.row img{width:54px; height:54px; object-fit:cover; flex:none; align-self:center}
a.row:hover .t, .links a:hover{text-decoration:underline}
.muted{color:#777; font-size:15px; padding:4px 0}
.grp{font-size:15px; font-weight:800; color:#6a5f53; margin:14px 0 2px}
.grp:first-child{margin-top:0}
.links{display:grid; grid-template-columns:1fr 1fr; column-gap:14px}
.links a{position:relative; padding:4px 0 4px 18px; font-size:16px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap}
.links a:before{content:""; position:absolute; left:2px; top:15px; width:5px; height:5px; background:#333}
.cbtn{background:#fff; color:#333; border:1px solid #4a4138; padding:8px 16px; font-size:15.5px; font-weight:700}
.chips{display:flex; flex-wrap:wrap; gap:6px; margin:12px 0 6px}
.chips button{background:#fff; color:#333; border:1px solid #4a4138; padding:6px 12px; font-size:14.5px; font-weight:700}
.chips button[aria-pressed="true"]{background:#2b2520; color:#fff; border-color:#2b2520}
.chips.sub{margin-top:0}
.chips.sub button{font-size:13.5px; padding:4px 10px; border-color:#8a8076; font-weight:400}
.chips.sub button[aria-pressed="true"]{background:#6a5f53; border-color:#6a5f53; font-weight:700}
.sub{font-size:13.5px; font-weight:700; color:#b9772a; margin:10px 0 0}
.sgrp .sub:first-child{margin-top:4px}
.sgrp:not(.open) .x2{display:none}
.morebtn{margin-top:10px; background:#fff; color:#333; border:1px solid #4a4138; padding:7px 14px; font-size:14.5px; font-weight:700}
.mtabs{display:flex; gap:4px; margin:2px 0 10px}
.mtabs button{flex:1; min-width:0; background:#fff; color:#333; border:1px solid #4a4138; padding:6px 0; font-size:14.5px; font-weight:700; white-space:nowrap}
.mtabs button[aria-pressed="true"]{background:#2b2520; color:#fff; border-color:#2b2520}
.thead{display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:6px}
.thead b{font-size:17px}
.thead .cbtn{padding:6px 14px; font-size:14.5px}
.cal5{display:grid; grid-template-columns:repeat(5, minmax(0, 1fr)); border-top:1px solid #8a8076; border-left:1px solid #d9d9d9; margin:4px 0 12px}
.cal5 > div{border-right:1px solid #d9d9d9; border-bottom:1px solid #d9d9d9; min-width:0}
.cal5 .wd{background:#6a5f53; color:#fff; text-align:center; font-size:13.5px; font-weight:700; padding:3px 0}
.cal5 .day{min-height:58px; padding:3px 3px 5px; background:#fff}
.cal5 .day b{display:inline-block; min-width:20px; padding:0 3px; font-size:13.5px; font-variant-numeric:tabular-nums; text-align:center}
.cal5 .day span{display:block; font-size:11.5px; line-height:1.3; margin-top:2px; color:#333; overflow-wrap:anywhere}
.cal5 .day.out{background:#f3f1ee}
.cal5 .day.out b, .cal5 .day.out span{color:#999}
.cal5 .day.hol b, .cal5 .day span.hol{color:#c62f24}
.cal5 .day span.exam{background:#f4dfbd; font-weight:700; padding:1px 2px}
.cal5 .day.now b{background:#2b2520; color:#fff}
.cal5 .day.out span.hol{color:#d99a94}
.cal5 .day.out span.exam{background:#eee6d8}
.srow .t{white-space:normal}
.srow.past, .srow.past .side{color:#999}
.srow.past:before{background:#bbb}
.pastbtn{display:block; width:100%; background:#fff; color:#555; border:1px dashed #b5aa9c; padding:7px 0; margin:2px 0 6px; font-size:14px; font-weight:700}
.srow.hol .t{color:#c62f24}
.srow.past.hol .t{color:#d99a94}
.srow.exam .t{font-weight:700}
.fav{width:18px; height:18px; flex:none; align-self:center; object-fit:contain}
.row.hasfav{padding-left:0}
.row.hasfav:before{display:none}
.links a.hasfav{padding-left:0; display:flex; align-items:center; gap:8px}
.links a.hasfav:before{display:none}
.links a.hasfav span{overflow:hidden; text-overflow:ellipsis}
.find{background:#f3f1ee; border-bottom:1px solid #d9d9d9}
.find .wrap{padding:10px 16px}
.find input{width:100%; border:1px solid #8a8076; padding:9px 11px; font:inherit; font-size:16px; background:#fff; color:#222; border-radius:0; -webkit-appearance:none}
#hits{margin-top:6px; background:#fff; border:1px solid #c9c4be; max-height:60vh; overflow:auto}
#hits .row{padding:8px 10px 8px 26px; border-bottom:1px solid #eee; cursor:pointer}
#hits .row:before{left:11px; top:19px}
#hits .row:last-child{border-bottom:0}
#hits .muted{padding:8px 10px}
.ftabs{display:flex; gap:6px; margin-bottom:10px}
.msearch{display:flex; margin-bottom:8px}
.msearch input{flex:1; min-width:0; border:1px solid #8a8076; border-right:0; padding:8px 11px; font:inherit; font-size:16px; background:#fff; color:#222; border-radius:0; -webkit-appearance:none}
.msearch input:focus{outline:2px solid #2b2520; outline-offset:-2px}
.msearch button{background:#2b2520; color:#fff; border:0; padding:0 14px; font-size:14.5px; font-weight:700; white-space:nowrap}
.mquick{display:flex; flex-wrap:wrap; gap:5px; margin:0 0 8px}
.mquick button{background:#fff; color:#333; border:1px solid #c9c4be; padding:3px 10px; font-size:13.5px}
.mhits{border:1px solid #c9c4be; background:#fff; margin:0 0 10px; max-height:168px; overflow:auto}
.mhits button{display:flex; width:100%; gap:8px; align-items:baseline; text-align:left; background:#fff; border:0; border-bottom:1px solid #eee; padding:7px 10px; font-size:14.5px; color:#222}
.mhits button:last-child{border-bottom:0}
.mhits button b{font-weight:700}
.mhits button .no{color:#a0651f; font-weight:700; font-size:13.5px}
.mhits button span:last-child{margin-left:auto; color:#666; font-size:13px; white-space:nowrap}
.mhits button[aria-current="true"]{background:#fff0f8}
.mhits button[aria-current="true"] b{color:#d6007f}
.mhits .muted{padding:7px 10px; font-size:14px; color:#666}
.mcount{font-size:13px; color:#666; margin:-4px 0 6px}
.ftabs button sup{display:inline-block; margin-left:3px; min-width:17px; padding:0 4px; font-size:11px; line-height:16px; vertical-align:2px; background:#d6007f; color:#fff; font-weight:700}
.ftabs button[aria-selected="true"] sup{background:#fff; color:#d6007f}
#mapbox svg.q text{opacity:.32}
#mapbox svg.q text.cap, #mapbox svg.q text.hit, #mapbox svg.q text.mt{opacity:1}
#mapbox text.mt{fill:#d6007f}
#mapbox text.mt tspan.no{fill:#d6007f}
#mapbox text.my{fill:#222}
#mapbox svg.q text.my{opacity:1}
.ftabs button{flex:1; max-width:90px; background:#fff; color:#333; border:1px solid #4a4138; padding:7px 0; font-size:15px; font-weight:800}
.ftabs button[aria-selected="true"]{background:#2b2520; color:#fff}
#mapbox{border:1px solid #d9d9d9; background:#fff; overflow:auto; -webkit-overflow-scrolling:touch}
.ftabs .zm{max-width:44px; margin-left:auto}
.ftabs .zm + .zm{margin-left:0}
.ftabs button:disabled{opacity:.4}
.mnote{font-size:13.5px; color:#555; margin:0; padding:8px 10px; border-top:1px solid #d9d9d9}
#mapbox g.pic{cursor:pointer}
#mapbox g.pic:hover > rect:first-child, #mapbox g.pic:focus > rect:first-child{fill:#0a7458; fill-opacity:.08}
#mapbox g.pic:focus{outline:none}
.picbg{position:fixed; inset:0; z-index:60; background:rgba(20,18,16,.6); display:flex; align-items:center; justify-content:center; padding:16px}
.picbox{background:#fff; width:100%; max-width:560px; max-height:88vh; overflow:auto; padding:14px 14px 16px; border-top:4px solid #6a5f53}
.pichead{display:flex; justify-content:space-between; align-items:center; gap:10px}
.pichead b{font-size:18px}
.picx{background:#fff; color:#333; border:1px solid #4a4138; padding:4px 12px; font-size:14px; font-weight:700}
.picd{margin:4px 0 10px; font-size:14.5px; color:#555}
.picbox img{display:block; width:100%; height:auto; margin-top:8px; background:#eee}
#mapbox svg{display:block; width:100%; height:auto}
#mapbox text{font-family:inherit; font-weight:700; fill:#222; text-anchor:middle}
#mapbox text.hit{fill:#d6007f}
#mapbox tspan.no{fill:#a0651f}
#mapbox text.hit tspan.no{fill:#d6007f}
#mapbox text.cap{fill:#8a8076; font-weight:800; letter-spacing:.08em}
.legend{display:flex; flex-wrap:wrap; gap:6px 16px; font-size:13.5px; color:#444; margin-top:8px; align-items:center}
.legend span{display:inline-flex; align-items:center; gap:5px}
.legend svg{width:18px; height:18px}
.legend i{font-style:normal; font-weight:700; color:#a0651f}
.conn b{display:block; font-size:18px}
.conn p{margin:2px 0 8px; font-size:14.5px; color:#555}
.copy{display:flex; gap:6px; margin-bottom:10px}
.copy input{flex:1; min-width:0; border:1px solid #999; padding:7px 9px; font:14px/1.3 Consolas,Menlo,monospace; color:#222; background:#f6f6f6}
.copy button{background:#6a5f53; color:#fff; border:0; padding:0 14px; font-size:14.5px; font-weight:700; white-space:nowrap}
.conn .how{font-size:14.5px; color:#333; padding-left:18px; position:relative; margin:3px 0}
.conn .how:before{content:""; position:absolute; left:2px; top:10px; width:5px; height:5px; background:#333}
.conn .ex{font-size:14px; color:#555; margin:8px 0 0}
.conn .note{font-size:14px; color:#b3261e; margin:8px 0 0}
.tthead{display:flex; justify-content:space-between; align-items:center; gap:8px; margin:2px 0 8px; flex-wrap:wrap}
.tthead b{font-size:16.5px}
.tthead .wk{display:flex; gap:4px}
.tthead .wk button{background:#fff; color:#333; border:1px solid #4a4138; padding:4px 10px; font-size:14px; font-weight:700}
.tthead .wk button:disabled{opacity:.4; cursor:default}
.shead .lnk{background:none; border:0; padding:0; font-size:14.5px; color:#333; text-decoration:underline}
.ttg{display:grid; grid-template-columns:30px repeat(5, minmax(0, 1fr)); border-top:1px solid #8a8076; border-left:1px solid #d9d9d9}
.ttg > div{border-right:1px solid #d9d9d9; border-bottom:1px solid #d9d9d9; min-width:0; padding:5px 2px; font-size:12.5px; line-height:1.3; text-align:center; overflow-wrap:break-word; display:flex; align-items:center; justify-content:center}
.ttg .wd{background:#6a5f53; color:#fff; font-weight:700; flex-direction:column; padding:3px 0}
.ttg .wd small{font-size:11.5px; font-weight:400; color:#e6dfd6}
.ttg .wd.now{background:#2b2520}
.ttg .wd.now small{color:#fff}
.ttg .pn{background:#f3f1ee; font-weight:700; color:#6a5f53; font-variant-numeric:tabular-nums}
.ttg .c{min-height:44px; background:#fff}
.ttg .c.now{background:#fbf0e1}
.ttg .c.x{color:#bbb}
.ttg .c.go{cursor:pointer; flex-direction:column}
.ttg .c small.rm{font-size:11px; color:#8a6a3c; line-height:1.2}
.ttg .c br{display:none}
.ttg .c.go:hover, .ttg .c.go:focus{background:#f3e7d6; outline:none; text-decoration:underline}
.ttg .c.off{color:#999; background:#f8f7f5; font-size:12px}
.ttnote{font-size:12.5px; color:#777; margin:6px 0 0}
#ttpick .cap{font-size:14.5px; color:#444; margin:0 0 2px}
#ttpick .chips{margin:6px 0 10px}
@media (min-width: 900px){ .ttg > div{font-size:14.5px; padding:7px 6px} .ttg{grid-template-columns:44px repeat(5, minmax(0, 1fr))} .ttg .c{min-height:48px} }
/* 폰 메뉴(세 막대) · 링크 모음 접기 · 바로가기 더보기 */
.burger{display:none; flex:none; width:52px; background:#2b2520; border:0; padding:0; position:relative; color:#fff}
.burger i{position:absolute; left:15px; width:22px; height:3px; background:#fff; transition:transform .15s, opacity .15s}
.burger i:nth-child(1){top:calc(50% - 9px)} .burger i:nth-child(2){top:calc(50% - 1.5px)} .burger i:nth-child(3){top:calc(50% + 6px)}
.burger.x i:nth-child(1){transform:translateY(7.5px) rotate(45deg)} .burger.x i:nth-child(2){opacity:0} .burger.x i:nth-child(3){transform:translateY(-7.5px) rotate(-45deg)}
.mmenu{background:#e7e5e2; border-bottom:1px solid #4a4138}
.mmenu .wrap > *{display:flex; align-items:center; justify-content:space-between; width:100%; background:none; border:0; border-bottom:1px solid #4a4138; padding:15px 20px; font-size:17px; color:#222; text-align:left}
.mmenu .wrap > *:last-child{border-bottom:0}
.mmenu .wrap > *:after{content:""; width:9px; height:9px; border-top:2.5px solid #3a332c; border-right:2.5px solid #3a332c; transform:rotate(45deg); margin-right:4px}
.mmenu .wrap > a:after{transform:none; border:0; width:auto; height:auto; content:"새 창"; font-size:12.5px; color:#6a5f53; margin:0}
.mmenu .mcap{display:block; padding:12px 20px 6px; font-size:13px; font-weight:700; color:#6a5f53; border-bottom:1px solid #4a4138}
.mmenu .mcap:after{display:none}
.vbar{background:#e7e5e2; border-bottom:1px solid #d9d9d9}
.vbar button{background:none; border:0; padding:11px 16px; font-size:15px; font-weight:700; color:#2b2520}
#s-more.fold #more{display:none}
#s-more.fold .shead{margin-bottom:0}
#linksxb{margin-top:8px}
@media (max-width: 899px){
  .burger{display:block}
  .bar nav a.pc{display:none}
  .bar nav a:first-child{background:none}
  .mpage{display:none !important}
  body.m .find, body.m .meal, body.m .body{display:none}
  body.v .find, body.v .meal{display:none}
  body.v .body > *:not(.on):not(#vbar):not(footer), body.v .cols > section:not(.on){display:none !important}
  body.v .mpage.on:not([hidden]){display:block !important}
  body.v #s-more.fold #more{display:block}
  body.v #s-more #moretg{display:none}
}
footer{padding:18px 16px 0; font-size:12.5px; color:#777; line-height:1.7}
footer a{text-decoration:underline}

@media (max-width: 520px){ .bar span{display:none} }
@media (min-width: 900px){
  .top b{font-size:30px}
  .meal .wrap{padding:24px 16px 22px}
  .meal ul{columns:2; column-gap:40px}
  .mbar{max-width:460px}
  .cols{columns:2; column-gap:36px}
  .cols section{padding-left:0; padding-right:0; break-inside:avoid}
  .cols{padding:0 16px}
  .links{grid-template-columns:1fr 1fr 1fr 1fr}
  .sgrp:not(.open) .links a.x2{display:flex}
  .sgrp:not(.open) .links a.x4{display:none}
  section.wide{padding-left:16px; padding-right:16px}
}
</style>
</head>
<body>
<div class="top"><div class="wrap"><img src="/icon.png?v=2" alt=""><span class="nm"><b>__SCHOOL__</b><small>ULSAN SCIENCE HIGH SCHOOL</small></span></div></div>
<div class="bar"><div class="wrap">
  <button class="burger" id="burger" aria-label="전체 메뉴" aria-expanded="false" aria-controls="mmenu"><i></i><i></i><i></i></button>
  <nav><a href="#meal">급식</a><a href="#s-tt">시간표</a><a href="https://ushs-board.ushs.workers.dev/" target="_blank" rel="noopener">게시판</a><a href="https://pf.kakao.com/_VGtxeX/chat" target="_blank" rel="noopener">챗봇</a><a href="#s-clubs" id="navclub" class="pc">동아리</a><a href="#s-links">바로가기</a><a href="#s-sched">일정</a><a href="#s-news" class="pc">기사</a><a href="#s-map">지도</a><a href="#s-conn" class="pc">AI</a><a href="#s-more" class="pc">링크</a></nav>
  <span id="clock"></span>
</div></div>

<nav class="mmenu" id="mmenu" aria-label="전체 메뉴" hidden><div class="wrap">
  <span class="mcap">이 화면에서 보기</span>
  <button data-go="meal">급식</button>
  <button data-go="s-tt">우리 반 시간표</button>
  <button data-go="s-links">바로가기</button>
  <button data-go="s-sched">학사일정</button>
  <button data-go="s-map">학교 지도</button>
  <span class="mcap">메뉴에서만 보기</span>
  <button data-view="s-clubs">동아리</button>
  <button data-view="s-news">학교 기사</button>
  <button data-view="s-conn">AI 커넥터</button>
  <button data-view="s-more">링크 모음</button>
  <span class="mcap">다른 곳으로</span>
  <a href="https://ushs-board.ushs.workers.dev/" target="_blank" rel="noopener">게시판</a>
  <a href="https://pf.kakao.com/_VGtxeX/chat" target="_blank" rel="noopener">챗봇</a>
</div></nav>

<div class="find"><div class="wrap">
  <input id="q" type="search" placeholder="검색: 교실 이름·호실 번호, 링크, 일정, 기사" autocomplete="off" aria-label="검색">
  <div id="hits" hidden></div>
</div></div>

<div class="meal" id="meal"><div class="wrap" aria-live="polite">
  <div class="mhead"><h2 id="title">급식</h2><span id="when"></span></div>
  <div id="menu"><p class="empty">불러오는 중…</p></div>
  <div class="mbar">
    <button class="nav" id="prev" aria-label="전날">◀</button>
    <div class="tabs" role="tablist" id="tabs"></div>
    <button class="nav" id="next" aria-label="다음 날">▶</button>
  </div>
  <button class="today" id="today">지금 급식으로 돌아가기</button>
  <div class="noti" id="noti" hidden><div class="npick" id="npick" role="group" aria-labelledby="npcap" hidden><span class="cap" id="npcap">알림 받을 끼니 고르기</span></div><button id="nbtn"></button><button id="ntest" hidden>알림 시험해 보기</button><button id="nopen" hidden></button><button id="ninst" hidden>홈 화면에 앱 설치</button><span id="nmsg"></span><button class="nhelp" id="nhelp" hidden>알림이 안 와요?</button><ol id="nsteps" hidden></ol><ol id="nhelpbox" hidden></ol></div>
</div></div>

<div class="wrap body">
  <div class="vbar" id="vbar" hidden><button id="vback">‹ 처음 화면으로</button></div>
  <section id="s-tt" class="wide"><div class="shead"><h3><i>우리 반</i> 시간표</h3><button class="lnk" id="ttchg" hidden>반 바꾸기</button></div>
    <div id="ttpick" hidden><p class="cap">학년과 반을 고르면 이 기기에 기억해 두고 다음부터 바로 보여 줘요.</p><div class="chips" id="ttg" role="group" aria-label="학년"></div><div class="chips" id="ttc" role="group" aria-label="반" hidden></div></div>
    <div id="ttbox"></div>
  </section>
  <div class="cols">
    <section id="s-links" hidden><div class="shead"><h3>바로가기</h3><a href="https://ushs-board.ushs.workers.dev/?go=links" target="_blank" rel="noopener">마스터 편집 ⟩</a></div><div id="links"></div><div id="linksx" hidden></div><button class="morebtn" id="linksxb" aria-expanded="false" hidden>더보기</button></section>
    <section id="s-clubs" class="mpage" hidden><div class="shead"><h3>동아리</h3></div><button id="cbtn" class="cbtn">동아리 살펴보기</button><div id="cpanel" hidden><div class="chips" id="ccat"></div><div class="chips sub" id="csub" hidden></div><div id="clubs"></div></div></section>
    <section id="s-sched"><div class="shead"><h3><i>학사</i>일정</h3><span class="shl"><a href="/cal/edit" class="caled">고치기</a><a id="homelink" hidden target="_blank" rel="noopener">학교 홈페이지 ⟩</a></span></div><div id="sched"><div class="muted">불러오는 중…</div></div></section>
    <section id="s-news" class="mpage" hidden><div class="shead"><h3><i>학교</i> 기사</h3><a href="https://news.google.com/search?q=%EC%9A%B8%EC%82%B0%EA%B3%BC%ED%95%99%EA%B3%A0&hl=ko&gl=KR&ceid=KR:ko" target="_blank" rel="noopener">더보기 ⟩</a></div><div id="news"></div></section>
    <section id="s-events" hidden><div class="shead"><h3>행사</h3></div><div id="events"></div></section>
    <section id="s-promo" hidden><div class="shead"><h3>소식</h3></div><div id="promo"></div></section>
  </div>
  <section id="s-map" class="wide" hidden><div class="shead"><h3><i>학교</i> 지도</h3><a href="/3d">🏫 3D로 보기 ⟩</a></div>
    <form class="msearch" id="msf" role="search"><input id="mq" type="search" placeholder="교실 이름·번호 (예: 물리, B301)" aria-label="지도에서 찾기" autocomplete="off"><button type="submit">찾기</button></form>
    <div class="mquick" id="mquick"></div>
    <div class="mhits" id="mhits" hidden></div>
    <div class="ftabs" id="ftabs" role="tablist"></div>
    <div id="mapbox"></div>
    <div class="legend">
      <span><svg viewBox="0 0 18 18"><rect x="3" y="1" width="12" height="16" fill="#2f6fe4"/></svg>남자화장실</span>
      <span><svg viewBox="0 0 18 18"><rect x="3" y="1" width="12" height="16" fill="#e0443c"/></svg>여자화장실</span>
      <span><svg viewBox="0 0 18 18"><circle cx="9" cy="9" r="7" fill="#fff" stroke="#222" stroke-width="2"/><circle cx="9" cy="9" r="2.5" fill="#222"/></svg>승강기</span>
      <span><svg viewBox="0 0 18 18"><rect x="2" y="3" width="14" height="12" fill="#fff" stroke="#222" stroke-width="1.5"/><path d="M5.5 3v12M9 3v12M12.5 3v12" stroke="#222" stroke-width="1.2"/></svg>계단</span>
      <span><i>B301</i>호실 번호 (A 본관동 · B 탐구동 · C 창의동 · D 실험동)</span>
      <span id="mapby"></span>
    </div>
  </section>
  <section id="s-conn" class="wide mpage" hidden><div class="shead"><h3><i>AI</i> 커넥터</h3></div><div id="conn"></div></section>
  <section id="s-more" class="wide fold" hidden><div class="shead"><h3>링크 모음</h3><button class="lnk" id="moretg" aria-expanded="false" aria-controls="more">펼치기</button></div><div id="more"></div></section>
  <footer>학생들이 편하게 쓰도록 만든 안내 페이지이며, 학교 공식 홈페이지가 아닙니다.<br>급식·시간표: 나이스 교육정보 개방 포털 · 학사일정: 학교 학사일정표, 나이스 · 기사: 구글 뉴스</footer>
</div>

<script>
(function(){
  var $ = function(id){ return document.getElementById(id); };
  var NICK = {"1":"아침", "2":"점심", "3":"저녁"};
  var KINDS = ["1","2","3"];
  var state = {data:null, kind:"", manual:false};
  // 서버가 페이지에 미리 넣어 준 첫 화면 내용(급식·학사일정). 한 번 쓰고 버림 (다시 열 때는 예전처럼 서버에 물음)
  var BOOT = window.__BOOT || {};
  try { delete window.__BOOT; } catch (e) { window.__BOOT = undefined; }

  function el(tag, cls, text){
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function getJSON(url){
    return fetch(url, {cache:"no-store"}).then(function(r){ return r.json(); });
  }

  // ----- 급식 -----
  function drawMeal(){
    var d = state.data, menu = $("menu");
    menu.textContent = "";
    var by = {};
    (d.meals || []).forEach(function(m){ by[m.code] = m; });
    if (!by[state.kind]) state.kind = KINDS.filter(function(k){ return by[k]; })[0] || state.kind;
    var m = by[state.kind];

    $("title").textContent = (d.rel ? d.rel + " " : "") + (NICK[state.kind] || "급식");
    $("when").textContent = d.label || "";

    var tabs = $("tabs"); tabs.textContent = "";
    KINDS.forEach(function(k){
      var b = el("button", "", NICK[k]);
      b.setAttribute("role", "tab");
      b.setAttribute("aria-selected", k === state.kind ? "true" : "false");
      b.disabled = !by[k];
      b.onclick = function(){ state.kind = k; state.manual = true; drawMeal(); };
      tabs.appendChild(b);
    });
    $("today").classList.toggle("on", state.manual);

    if (!m){
      menu.appendChild(el("p", "empty", d.error ? "급식을 불러오지 못했어요." : "급식 정보가 없어요. 주말·공휴일이거나 아직 식단이 올라오지 않았을 수 있어요."));
      if (d.error){
        var r = el("button", "retry", "다시 시도");
        r.onclick = function(){ loadMeal(d.date === "" ? "" : d.date); };
        menu.appendChild(r);
      }
      return;
    }
    var ul = el("ul");
    m.menu.forEach(function(x){ ul.appendChild(el("li", "", x)); });
    menu.appendChild(ul);
    if (m.cal) menu.appendChild(el("p", "cal", m.cal));
  }

  function loadMeal(ymd){
    var pre = !ymd && BOOT.meal ? Promise.resolve(BOOT.meal) : null;
    if (!ymd) BOOT.meal = null;
    return (pre || getJSON("/api/meal" + (ymd ? "?d=" + ymd : ""))).then(function(d){
      state.data = d;
      if (!ymd){ state.kind = d.focus; state.manual = false; }
      drawMeal();
    }).catch(function(){
      state.data = {date: ymd || "", label: "", rel: "", meals: [], error: true, prev: "", next: ""};
      drawMeal();
    });
  }
  $("prev").onclick = function(){ if (state.data && state.data.prev){ state.manual = true; loadMeal(state.data.prev); } };
  $("next").onclick = function(){ if (state.data && state.data.next){ state.manual = true; loadMeal(state.data.next); } };
  $("today").onclick = function(){ loadMeal(""); };

  // ----- 아래 목록들 -----
  function fav(url){
    var i = el("img", "fav"), host = "";
    try { host = new URL(url).hostname; } catch (e) {}
    i.alt = ""; i.loading = "lazy"; i.referrerPolicy = "no-referrer";
    i.onerror = function(){ i.style.visibility = "hidden"; };
    i.src = "https://www.google.com/s2/favicons?sz=64&domain=" + encodeURIComponent(host);
    return i;
  }
  function row(o){
    var r = el(o.url ? "a" : "div", "row");
    if (o.url){ r.href = o.url; r.target = "_blank"; r.rel = "noopener"; }
    if (o.fav && o.url){ r.classList.add("hasfav"); r.appendChild(fav(o.url)); }
    if (o.image){ var i = el("img"); i.src = o.image; i.alt = ""; i.loading = "lazy"; r.appendChild(i); }
    var b = el("span", "body2");
    var t = el("span", "t");
    if (o.tag) t.appendChild(el("span", "tag", o.tag));
    t.appendChild(document.createTextNode(o.title || ""));
    b.appendChild(t);
    if (o.desc) b.appendChild(el("span", "d", o.desc));
    r.appendChild(b);
    if (o.side) r.appendChild(el("span", "side", o.side));
    return r;
  }
  function fill(sec, box, items, map){
    var s = $(sec), b = $(box);
    b.textContent = "";
    if (!items || !items.length){ s.hidden = true; return; }
    items.forEach(function(x){ b.appendChild(row(map(x))); });
    s.hidden = false;
  }
  function loadInfo(){
    var pre = BOOT.info ? Promise.resolve(BOOT.info) : null;
    BOOT.info = null;
    return (pre || getJSON("/api/info")).then(function(d){
      fill("s-links", "links", d.links, function(x){ return {title:x.title, desc:[x.desc, x.by].filter(Boolean).join("\n"), url:x.url}; });
      // 교직원 위치 찾기·교무실별 교직원 검색은 '더보기'를 눌러야 보임 (이름은 게시판에서 바뀔 수 있어 글자로 찾음)
      var lk = $("links"), lx = $("linksx"), rows = [].slice.call(lk.children);
      lx.textContent = "";
      (d.links || []).forEach(function(x, i){ if (/교직원|교무실/.test(x.title || "") && rows[i]) lx.appendChild(rows[i]); });
      $("linksxb").hidden = !lx.children.length; linksx(LXOPEN);
      INFO = d; $("mapby").textContent = d.mapBy || ""; 
      fill("s-events", "events", d.events, function(x){ return {title:x.title, desc:x.desc, url:x.url, side:x.day}; });
      fill("s-promo", "promo", d.promo, function(x){ return {title:x.title, desc:x.desc, url:x.url, image:x.image}; });
      CLUBS = d.clubs || []; $("s-clubs").hidden = !CLUBS.length; if (!$("cpanel").hidden) drawClubs();
      var mo = $("more"), groups = {}, order = [];
      mo.textContent = "";
      (d.more || []).forEach(function(x){
        if (!groups[x.group]){ groups[x.group] = []; order.push(x.group); }
        groups[x.group].push(x);
        if (x.title === "학교 홈페이지"){ $("homelink").href = x.url; $("homelink").hidden = false; }
      });
      var linkA = function(x){ var a = el("a", "hasfav"); a.href = x.url; a.target = "_blank"; a.rel = "noopener"; a.appendChild(fav(x.url)); a.appendChild(el("span", "", x.title)); return a; };
      order.forEach(function(g){
        mo.appendChild(el("div", "grp", g));
        var subs = {}, sorder = [];
        groups[g].forEach(function(x){ var s = x.sub || ""; if (!subs[s]){ subs[s] = []; sorder.push(s); } subs[s].push(x); });
        if (sorder.length === 1 && !sorder[0]){
          var c = el("div", "links");
          groups[g].forEach(function(x){ c.appendChild(linkA(x)); });
          mo.appendChild(c);
          return;
        }
        // 갈래(과목·기능)마다 앞쪽 몇 개만 먼저 보여 주고, "더 알아보기"를 누르면 나머지가 펼쳐진다
        var wrap = el("div", "sgrp" + (OPENG[g] ? " open" : "")), hidden = 0;
        sorder.forEach(function(s){
          if (s) wrap.appendChild(el("div", "sub", s));
          var c = el("div", "links");
          subs[s].forEach(function(x, k){ var a = linkA(x); if (k >= 2){ a.classList.add("x2"); hidden++; } if (k >= 4) a.classList.add("x4"); c.appendChild(a); });
          wrap.appendChild(c);
        });
        mo.appendChild(wrap);
        if (!hidden) return;
        var mb = el("button", "morebtn");
        var label = function(){ mb.textContent = OPENG[g] ? g + " 접기" : g + " 더 알아보기 (" + groups[g].length + "개)"; mb.setAttribute("aria-expanded", OPENG[g] ? "true" : "false"); };
        mb.onclick = function(){ OPENG[g] = !OPENG[g]; wrap.classList.toggle("open", !!OPENG[g]); label(); };
        label(); mo.appendChild(mb);
      });
      $("s-more").hidden = !order.length;
      if (order.length) hashGo("s-more");
      var cn = $("conn"); cn.textContent = "";
      (d.connectors || []).forEach(function(c){
        var box = el("div", "conn");
        box.appendChild(el("b", "", c.title));
        box.appendChild(el("p", "", c.desc + " 아래 주소는 사이트가 아니라 AI 설정에 붙여 넣는 주소예요." + (c.by ? " (" + c.by + ")" : "")));
        var cp = el("div", "copy"), inp = el("input"), bt = el("button", "", "주소 복사");
        inp.readOnly = true; inp.value = c.url; inp.setAttribute("aria-label", c.title + " 커넥터 주소");
        inp.onfocus = function(){ inp.select(); };
        bt.onclick = function(){
          var done = function(){ bt.textContent = "복사됨"; setTimeout(function(){ bt.textContent = "주소 복사"; }, 1500); };
          if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(c.url).then(done, function(){ inp.select(); });
          else { inp.select(); try { document.execCommand("copy"); done(); } catch (e) {} }
        };
        cp.appendChild(inp); cp.appendChild(bt); box.appendChild(cp);
        (c.how || []).forEach(function(h){ box.appendChild(el("div", "how", h)); });
        if (c.examples && c.examples.length) box.appendChild(el("div", "ex", "이렇게 물어보세요: " + c.examples.join(" / ")));
        if (c.note) box.appendChild(el("div", "note", c.note));
        cn.appendChild(box);
      });
      $("s-conn").hidden = !(d.connectors || []).length;
      var sc = $("sched"); sc.textContent = "";
      if (d.term && d.term.items && d.term.items.length){ drawTerm(); return; }
      if (d.schedule === null) sc.appendChild(el("div", "muted", "학사일정을 불러오지 못했어요."));
      else if (!d.schedule.length) sc.appendChild(el("div", "muted", "앞으로 " + d.days + "일 동안 등록된 일정이 없어요."));
      else d.schedule.forEach(function(x){ sc.appendChild(row({title:x.name, side:x.day + " · " + x.dday})); });
    }).catch(function(){
      $("sched").textContent = "";
      $("sched").appendChild(el("div", "muted", "학사일정을 불러오지 못했어요."));
    });
  }
  // ----- 학기 학사일정표: 월별 목록 + 달력 -----
  var WD = "일월화수목금토", termMonth = "", calOpen = false, pastOpen = false;
  function ymd(s){ var p = s.split("-"); return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])); }
  function iso(d){ return d.toISOString().slice(0, 10); }
  function plus(d, n){ return new Date(d.getTime() + n * 86400000); }
  function md(s, noMonth){ var d = ymd(s); return (noMonth ? "" : (d.getUTCMonth() + 1) + "/") + d.getUTCDate() + "(" + WD[d.getUTCDay()] + ")"; }
  function termSpan(x){ return x.s === x.e ? md(x.s) : md(x.s) + "~" + md(x.e, x.s.slice(0, 7) === x.e.slice(0, 7)); }
  function termDday(x, today){
    if (x.e < today) return "";
    if (x.s <= today) return x.s === x.e ? "오늘" : "진행 중";
    var n = Math.round((ymd(x.s) - ymd(today)) / 86400000);
    return n === 1 ? "내일" : "D-" + n;
  }
  function kindCls(k){ return k === "휴일" ? "hol" : (k === "시험" ? "exam" : ""); }
  function drawCal(T, ym){
    var first = ymd(ym + "-01"), last = plus(new Date(Date.UTC(first.getUTCFullYear(), first.getUTCMonth() + 1, 1)), -1);
    var a = first.getUTCDay(), z = last.getUTCDay();
    var from = plus(first, a === 6 ? 2 : (a === 0 ? 1 : 1 - a));   // 그 달 첫 평일이 든 주의 월요일
    var to = plus(last, z === 6 ? -1 : (z === 0 ? -2 : 5 - z));    // 그 달 마지막 평일이 든 주의 금요일
    var gFrom = iso(from), mFrom = iso(first), mTo = iso(last), labels = {};
    function put(day, text, cls){ (labels[day] = labels[day] || []).push([text, cls]); }
    T.items.forEach(function(x){
      if (x.e < gFrom || x.s > iso(to)) return;
      var cls = kindCls(x.kind);
      if (x.s === x.e){ put(x.s, x.name, cls); return; }
      if (x.kind === "휴일"){ for (var d = ymd(x.s); iso(d) <= x.e; d = plus(d, 1)) put(iso(d), x.name, cls); return; }
      // 여러 날 이어지는 일정은 시작한 날(앞 달에 시작했으면 이 달 첫 평일)에 한 번만 적고 끝나는 날을 붙임
      var at = x.s;
      if (at < gFrom){ at = mFrom; while ([0, 6].indexOf(ymd(at).getUTCDay()) >= 0) at = iso(plus(ymd(at), 1)); }
      put(at, x.name + " (~" + md(x.e).replace(/\(.\)$/, "") + ")", cls);
    });
    var g = el("div", "cal5");
    g.setAttribute("role", "group"); g.setAttribute("aria-label", (+ym.slice(5)) + "월 달력 (월~금)");
    "월화수목금".split("").forEach(function(w){ g.appendChild(el("div", "wd", w)); });
    for (var d = from; d <= to; d = plus(d, 1)){
      var w = d.getUTCDay(), k = iso(d);
      if (w === 0 || w === 6) continue;
      var c = el("div", "day"), ls = labels[k] || [];
      if (k < mFrom || k > mTo) c.classList.add("out");
      if (k === T.today) c.classList.add("now");
      if (ls.some(function(l){ return l[1] === "hol"; })) c.classList.add("hol");
      c.appendChild(el("b", "", d.getUTCDate() === 1 || k === gFrom ? (d.getUTCMonth() + 1) + "/" + d.getUTCDate() : String(d.getUTCDate())));
      ls.forEach(function(l){ c.appendChild(el("span", l[1], l[0])); });
      g.appendChild(c);
    }
    return g;
  }
  function drawTerm(){
    var T = INFO.term, sc = $("sched");
    if (!T) return;
    sc.textContent = "";
    if (T.months.indexOf(termMonth) < 0){
      var cur = T.today.slice(0, 7);
      termMonth = T.months.indexOf(cur) >= 0 ? cur : (cur < T.months[0] ? T.months[0] : T.months[T.months.length - 1]);
    }
    var tabs = el("div", "mtabs");
    T.months.forEach(function(m){
      var b = el("button", "", (+m.slice(5)) + "월");
      b.setAttribute("aria-pressed", m === termMonth ? "true" : "false");
      b.onclick = function(){ termMonth = m; drawTerm(); };
      tabs.appendChild(b);
    });
    sc.appendChild(tabs);
    var head = el("div", "thead");
    head.appendChild(el("b", "", termMonth.slice(0, 4) + "년 " + (+termMonth.slice(5)) + "월"));
    var tg = el("button", "cbtn", calOpen ? "달력 숨기기" : "달력 보기");
    tg.setAttribute("aria-expanded", calOpen ? "true" : "false");
    tg.onclick = function(){ calOpen = !calOpen; drawTerm(); };
    head.appendChild(tg);
    sc.appendChild(head);
    if (calOpen) sc.appendChild(drawCal(T, termMonth));
    var lo = termMonth + "-01", hi = termMonth + "-31";
    var list = T.items.filter(function(x){ return x.s <= hi && x.e >= lo; });
    if (!list.length) sc.appendChild(el("div", "muted", "이 달에는 등록된 일정이 없어요."));
    // 이번 달은 이미 끝난 일정을 '지난 활동 더보기' 뒤에 접어 둠 (12/17 요청). 다른 달은 모두 보여 줌
    var isNow = termMonth === T.today.slice(0, 7);
    var past = isNow ? list.filter(function(x){ return !termDday(x, T.today); }) : [];
    if (past.length){
      var pb = el("button", "pastbtn", pastOpen ? "지난 활동 접기" : "지난 활동 더보기 (" + past.length + ")");
      pb.setAttribute("aria-expanded", pastOpen ? "true" : "false");
      pb.onclick = function(){ pastOpen = !pastOpen; drawTerm(); };
      sc.appendChild(pb);
    }
    list.forEach(function(x){
      var dd = termDday(x, T.today);
      if (!dd && isNow && !pastOpen) return;
      var r = row({title: x.name, side: termSpan(x) + (dd ? " · " + dd : "")});
      r.classList.add("srow");
      if (!dd) r.classList.add("past");
      if (kindCls(x.kind)) r.classList.add(kindCls(x.kind));
      sc.appendChild(r);
    });
    if (past.length && past.length === list.length && !pastOpen) sc.appendChild(el("div", "muted", "이 달에 남은 일정은 없어요."));
  }
  function loadNews(){
    return getJSON("/api/news").then(function(d){
      NEWS = d.items || [];
      fill("s-news", "news", d.items, function(x){ return {title:x.title, desc:x.source, url:x.url, side:(x.day || "").slice(2)}; });
    }).catch(function(){ $("s-news").hidden = true; });
  }

  // ----- 동아리 살펴보기 -----
  // 위쪽 버튼(전체·창체·학술·자율·유네스코)을 누르면 그 분류만 걸러서 보여 줌. 자율은 한 줄 더 나와서 예체능·학술·취미 등으로 다시 거름
  var CLUBS = [], ccat = "", csub = "";
  function uniq(list){ var o = []; list.forEach(function(x){ if (x && o.indexOf(x) < 0) o.push(x); }); return o; }
  function chip(box, label, on, fn){ var b = el("button", "", label); b.setAttribute("aria-pressed", on ? "true" : "false"); b.onclick = fn; box.appendChild(b); }
  function drawClubs(){
    var count = function(list, key, v){ return list.filter(function(c){ return c[key] === v; }).length; };
    var cb = $("ccat"); cb.textContent = "";
    chip(cb, "전체 " + CLUBS.length, !ccat, function(){ ccat = ""; csub = ""; drawClubs(); });
    uniq(CLUBS.map(function(c){ return c.category; })).forEach(function(k){
      chip(cb, k + " " + count(CLUBS, "category", k), ccat === k, function(){ ccat = k; csub = ""; drawClubs(); });
    });
    var inCat = CLUBS.filter(function(c){ return !ccat || c.category === ccat; });
    var subs = ccat ? uniq(inCat.map(function(c){ return c.sub; })) : [];
    var sb = $("csub"); sb.textContent = ""; sb.hidden = !subs.length;
    if (subs.length){
      chip(sb, "전체", !csub, function(){ csub = ""; drawClubs(); });
      subs.forEach(function(k){ chip(sb, k + " " + count(inCat, "sub", k), csub === k, function(){ csub = k; drawClubs(); }); });
    }
    var box = $("clubs"); box.textContent = "";
    inCat.filter(function(c){ return !csub || c.sub === csub; }).forEach(function(x){
      box.appendChild(row({tag: x.sub ? x.category + "·" + x.sub : x.category, title: x.name, desc: x.desc, url: x.url}));
    });
  }
  function openClubs(){ if ($("cpanel").hidden){ $("cpanel").hidden = false; $("cbtn").textContent = "동아리 접기"; drawClubs(); } }
  $("cbtn").onclick = function(){
    if ($("cpanel").hidden) return openClubs();
    $("cpanel").hidden = true; $("cbtn").textContent = "동아리 살펴보기";
  };
  $("navclub").onclick = function(e){ e.preventDefault(); go("s-clubs"); };

  // ----- 학교 지도 -----
  // 층마다 본관동과 실험동을 한 장에 그림. MAP 한 칸이 한 층이고, 글자 한 줄은 [x, y, 글자 크기, 줄들, 이름, 호실 번호, 건물, 번호 글자 크기]
  var NS = "http://www.w3.org/2000/svg", MAP = [], INFO = {}, NEWS = [], OPENG = {}, floorNow = 0, hitRoom = -1;
  function sv(tag, at){ var e = document.createElementNS(NS, tag); for (var k in at) e.setAttribute(k, at[k]); return e; }
  function norm(s){ return (s || "").toLowerCase().replace(/\s+/g, ""); }
  var ZOOMS = [1, 1.5, 2, 3, 4, 5], zoomAt = 0, FILL = {r: "#fff", s: "#fff", m: "#fff", f: "#fff", e: "#fff", h: "#ddd8d1", o: "#ece9e5", x: "#ece9e5", g: "#edf3e4", d: "none", p: "#fff4e0"};
  // 지도에서 누르면 사진이 뜨는 곳 (방 이름 → 제목·설명·사진). 사진 파일은 서버 mapimg/ 에 있음
  var MAP_PICS = {
    "유전실험실": {t: "유전실험실 (D202)", d: "우파루파와 해파리가 살고 있어요.", p: ["axolotl2", "axolotl1", "jellyfish"]},
    "고양이집": {t: "고양이집", d: "창의동 쪽 고양이들이 지내는 곳이에요.", p: ["cats"]}
  };
  function showPics(name){
    var info = MAP_PICS[name]; if (!info) return;
    var bg = el("div", "picbg"), box = el("div", "picbox"), head = el("div", "pichead"), x = el("button", "picx", "닫기");
    bg.setAttribute("role", "dialog"); bg.setAttribute("aria-modal", "true"); bg.setAttribute("aria-label", info.t);
    head.appendChild(el("b", "", info.t)); head.appendChild(x); box.appendChild(head);
    if (info.d) box.appendChild(el("p", "picd", info.d));
    info.p.forEach(function(n){ var im = el("img"); im.src = "/map/pic/" + n + ".jpg"; im.alt = info.t + " 사진"; im.loading = "lazy"; box.appendChild(im); });
    bg.appendChild(box); document.body.appendChild(bg);
    var close = function(){ bg.remove(); document.removeEventListener("keydown", esc); }, esc = function(e){ if (e.key === "Escape") close(); };
    x.onclick = close; bg.onclick = function(e){ if (e.target === bg) close(); }; document.addEventListener("keydown", esc); x.focus();
  }
  // ----- 지도 안에서 찾기 (12/16) -----
  // 지도를 띄운 채로 글자를 넣으면 모든 층에서 맞는 방을 찾아: 층 단추에 개수, 지금 층 지도에는 분홍 칸으로 칠하고 나머지 글자는 흐리게.
  // 화장실·계단·승강기는 이름이 없는 그림이라 종류(r 의 다섯째 칸 m·f·s·e)로 찾음. 결과를 누르면 그 층으로 가서 그 방을 크게 보여 줌.
  var MQ = "", MHITS = [], MCUR = -1, hitFac = null;
  var MFAC = [["m", "남자화장실", ["남자화장실", "남화장실", "화장실", "남자"]], ["f", "여자화장실", ["여자화장실", "여화장실", "화장실", "여자"]],
              ["s", "계단", ["계단"]], ["e", "승강기", ["승강기", "엘리베이터", "엘베"]]];
  var MALIAS = {"도서관": "도서실", "편의점": "매점", "헬스장": "울곽gym", "헬스": "울곽gym", "급식": "식당", "강당": "박학당"};
  var MQUICK = ["화장실", "계단", "승강기", "교무실", "보건실", "도서실", "매점", "식당"];
  function inRect(f, x, y){   // 글자 가운데를 품는 가장 작은 방 칸 (분홍으로 칠할 자리)
    var best = -1, area = 1e9;
    (f.r || []).forEach(function(r, i){ if (x >= r[0] && x <= r[0] + r[2] && y >= r[1] && y <= r[1] + r[3] && r[2] * r[3] < area){ area = r[2] * r[3]; best = i; } });
    return best;
  }
  function mapFind(q){
    var n = norm(q), out = [];
    if (!n) return out;
    var n2 = MALIAS[n] || n;
    MAP.forEach(function(f, k){
      f.t.forEach(function(t, i){
        var name = norm(t[4]), num = norm(t[5]), b = norm(t[6]);
        if (!name && !num) return;
        if (name.indexOf(n2) >= 0 || (num && num.indexOf(n2) >= 0) || (b && (n2 === b || n2 + "동" === b)))
          out.push({floor: k, room: i, title: t[4] || t[5], num: t[4] ? t[5] : "", where: (t[6] ? t[6] + " " : "") + f.n});
      });
      if (n2.length >= 2) MFAC.forEach(function(fc){
        if (!fc[2].some(function(w){ return w.indexOf(n2) >= 0; })) return;
        var c = (f.r || []).filter(function(r){ return r[4] === fc[0]; }).length;
        if (c) out.push({floor: k, fac: fc[0], title: fc[1], num: c + "곳", where: f.n, cnt: c});
      });
    });
    return out;
  }
  function mapClear(){ $("mq").value = ""; MQ = ""; MHITS = []; MCUR = -1; hitFac = null; drawHits(); }   // 위쪽 검색·3D 에서 방을 골라 올 때는 지도 찾기를 비움
  function mapHitsOn(k){ return MHITS.filter(function(h){ return h.floor === k; }); }
  function mapQuery(q, pick){
    MQ = norm(q); MHITS = mapFind(q); MCUR = -1; hitRoom = -1; hitFac = null;
    if (MHITS.length && !mapHitsOn(floorNow).length) floorNow = MHITS[0].floor;   // 지금 층엔 없으면 처음 나오는 층으로
    if (pick && MHITS.length) return mapPick(0);
    drawMap(true); drawHits();
  }
  function mapPick(i){
    var h = MHITS[i]; if (!h) return;
    MCUR = i; floorNow = h.floor; hitRoom = h.room != null ? h.room : -1; hitFac = h.fac || null;
    drawMap(hitRoom < 0); drawHits();
  }
  function drawHits(){
    var box = $("mhits"); box.textContent = "";
    if (!MQ){ box.hidden = true; return; }
    box.hidden = false;
    if (!MHITS.length){ box.appendChild(el("div", "muted", "'" + $("mq").value + "'(이)라는 곳을 지도에서 못 찾았어요. 방 이름 일부나 호실 번호(예: B301)로 찾아 보세요.")); return; }
    MHITS.slice(0, 80).forEach(function(h, i){
      var b = document.createElement("button"); b.type = "button";
      if (i === MCUR) b.setAttribute("aria-current", "true");
      b.appendChild(el("b", "", h.title));
      if (h.num) b.appendChild(el("span", "no", h.num));
      b.appendChild(el("span", "", h.where));
      b.onclick = function(){ mapPick(i); };
      box.appendChild(b);
    });
  }
  $("msf").onsubmit = function(e){ e.preventDefault(); mapQuery($("mq").value, true); if (PHONE.matches) $("mq").blur(); };
  $("mq").addEventListener("input", function(){ mapQuery(this.value); });
  MQUICK.forEach(function(w){ var b = el("button", "", w); b.type = "button"; b.onclick = function(){ $("mq").value = w; mapQuery(w, w !== "화장실" && w !== "계단" && w !== "승강기"); }; $("mquick").appendChild(b); });

  function drawMap(keep){
    var f = MAP[floorNow], box = $("mapbox"); if (!f) return;
    // 크게·작게를 눌렀을 때는 보고 있던 곳이 그대로 가운데에 오도록 자리를 기억해 둠
    var at0 = keep && box.scrollWidth ? [(box.scrollLeft + box.clientWidth / 2) / box.scrollWidth, (box.scrollTop + box.clientHeight / 2) / box.scrollHeight] : null;
    var hit = hitRoom >= 0 ? f.t[hitRoom] : null;
    if (hit && !keep && box.clientWidth < 700 && ZOOMS[zoomAt] < 3) zoomAt = 3;   // 휴대폰에서 교실을 찾아 들어오면 그 방이 보이게 키움
    box.textContent = "";
    var s = sv("svg", {viewBox: "0 0 " + f.w + " " + f.h, role: "img", "aria-label": f.n[0] + "층 지도 (본관동·실험동)"}), line = "#6a5f53";
    s.style.width = (ZOOMS[zoomAt] * 100) + "%";
    var here = mapHitsOn(floorNow), mRoom = {}, mRect = {}, mFac = {};
    if (MQ){ s.setAttribute("class", "q"); here.forEach(function(h){ if (h.fac) mFac[h.fac] = 1; else { mRoom[h.room] = 1; var ri = inRect(f, f.t[h.room][0], f.t[h.room][1]); if (ri >= 0) mRect[ri] = 1; } }); }
    var picked = !!(hit || hitFac), hitRect = hit ? inRect(f, hit[0], hit[1]) : -1; if (hitRect >= 0) mRect[hitRect] = 2;   // 고른 방은 동그라미 대신 방 칸 전체를 진하게
    function cross(x, y, w, h){ s.appendChild(sv("path", {d: "M" + x + " " + y + "L" + (x + w) + " " + (y + h) + "M" + (x + w) + " " + y + "L" + x + " " + (y + h), stroke: "#b9b1a8", "stroke-width": 1, fill: "none"})); }
    // 복도: 먼저 테두리 선까지 그리고, 그 위에 색만 한 번 더 칠해서 복도끼리 맞닿은 안쪽 선은 지우고 바깥 테두리만 남긴다
    (f.c || []).forEach(function(c){ s.appendChild(sv("rect", {x: c[0], y: c[1], width: c[2], height: c[3], fill: "#d6d0c8", stroke: line, "stroke-width": 2.6})); });
    (f.c || []).forEach(function(c){ s.appendChild(sv("rect", {x: c[0], y: c[1], width: c[2], height: c[3], fill: "#d6d0c8"})); });
    (f.o || []).forEach(function(o){
      s.appendChild(sv("circle", {cx: o[0], cy: o[1], r: o[2], fill: FILL[o[3]] || "#fff", stroke: line, "stroke-width": 1.4}));
      if (o[3] === "x"){ var d = o[2] * 0.707; cross(o[0] - d, o[1] - d, d * 2, d * 2); }
    });
    (f.r || []).forEach(function(r){
      var x = r[0], y = r[1], w = r[2], h = r[3], k = r[4], at = {x: x, y: y, width: w, height: h, fill: FILL[k] || "#fff", stroke: line, "stroke-width": 1.2};
      if (k === "p"){ at.rx = Math.min(w, h) / 2; at.stroke = "#c0782a"; at["stroke-width"] = 1.6; }
      if (k === "g" || k === "d"){ at["stroke-dasharray"] = "4 3"; at.stroke = "#9a9187"; }
      s.appendChild(sv("rect", at));
      var cx = x + w / 2, cy = y + h / 2, u = Math.min(w, h);
      if (k === "x") cross(x, y, w, h);
      else if (k === "s"){
        // 계단: 긴 쪽이 오르내리는 방향이고, 디딤판 선은 그와 직각으로 그음
        var d = "", n = Math.max(3, Math.round(Math.max(w, h) / 5)), i;
        for (i = 1; i < n; i++) d += w >= h ? "M" + (x + w * i / n) + " " + y + "v" + h : "M" + x + " " + (y + h * i / n) + "h" + w;
        s.appendChild(sv("path", {d: d, stroke: line, "stroke-width": 0.7, fill: "none"}));
      }
      else if (k === "m" || k === "f"){ var iw = Math.min(u * 0.34, 9); s.appendChild(sv("rect", {x: cx - iw / 2, y: cy - iw * 0.75, width: iw, height: iw * 1.5, fill: k === "m" ? "#2f6fe4" : "#e0443c"})); }
      else if (k === "e"){ var er = Math.min(u * 0.3, 8); s.appendChild(sv("circle", {cx: cx, cy: cy, r: er, fill: "#fff", stroke: "#222", "stroke-width": 1.6})); s.appendChild(sv("circle", {cx: cx, cy: cy, r: er * 0.35, fill: "#222"})); }
    });
    (f.wl || []).forEach(function(w){ s.appendChild(sv("path", {d: "M" + w[0] + " " + w[1] + "L" + w[2] + " " + w[3], stroke: line, "stroke-width": 1.4, "stroke-linecap": "square", fill: "none"})); });   // 따로 그은 벽 선
    (f.r || []).forEach(function(r, i){   // 찾은 방·화장실·계단을 분홍으로 덮어 칠함 (글자보다 먼저 그려서 글자가 위에 보임)
      // 목록에서 하나를 고르면 그곳만 분홍, 같이 찾힌 나머지는 연노랑 (12/17 사용자 요청). 고르기 전엔 찾은 곳 모두 분홍
      var on = mRect[i] || (mFac[r[4]] ? (hitFac === r[4] ? 2 : 1) : 0);
      if (on === 2) s.appendChild(sv("rect", {x: r[0], y: r[1], width: r[2], height: r[3], fill: "#ff7cc4", "fill-opacity": 0.45, stroke: "#d6007f", "stroke-width": 3.5}));
      else if (on && picked) s.appendChild(sv("rect", {x: r[0], y: r[1], width: r[2], height: r[3], fill: "#ffe14d", "fill-opacity": 0.45, stroke: "#d9b400", "stroke-width": 1.6}));
      else if (on) s.appendChild(sv("rect", {x: r[0], y: r[1], width: r[2], height: r[3], fill: "#ff7cc4", "fill-opacity": 0.3, stroke: "#d6007f", "stroke-width": 2.2}));
    });
    (f.l || []).forEach(function(l){   // 건물 이름표
      var tx = sv("text", {x: l[0], y: l[1] + l[2] * 0.36, "font-size": l[2], "class": "cap"}); tx.textContent = l[3]; s.appendChild(tx);
    });
    f.t.forEach(function(t, i){
      // 방 이름 줄들 아래에 호실 번호를 조금 작게 한 줄 더 적고, 그 덩어리 전체를 방 가운데에 맞춤
      var lines = t[3].split("|"), fs = t[2], lh = fs * 1.15, num = t[5] || "", nfs = t[7] || fs * 0.8, nh = num ? nfs * 1.15 : 0;
      var on = i === hitRoom;
      if (on && hitRect < 0) s.appendChild(sv("circle", {cx: t[0], cy: t[1], r: 34, fill: "#ffe3f3", "fill-opacity": 0.85, stroke: "#d6007f", "stroke-width": 2.5}));
      var tx = sv("text", {x: t[0], y: t[1] - (lines.length * lh + nh) / 2 + lh / 2 + fs * 0.36, "font-size": fs});
      if (on) tx.setAttribute("class", "hit"); else if (mRoom[i]) tx.setAttribute("class", picked ? "my" : "mt");
      lines.forEach(function(l, k){ var sp = sv("tspan", {x: t[0]}); if (k) sp.setAttribute("dy", lh); sp.textContent = l; tx.appendChild(sp); });
      if (num){ var np = sv("tspan", {x: t[0], dy: lh / 2 + nh / 2 + (nfs - fs) * 0.36, "font-size": nfs, "class": "no"}); np.textContent = num; tx.appendChild(np); }
      s.appendChild(tx);
    });
    f.t.forEach(function(t){   // 사진이 있는 방: 방 칸 전체를 누르면 사진, 오른쪽 위에 작은 사진 표시
      if (!MAP_PICS[t[4]]) return;
      var ri = inRect(f, t[0], t[1]), r = ri >= 0 ? f.r[ri] : [t[0] - 30, t[1] - 18, 60, 36];
      var g = sv("g", {"class": "pic", role: "button", tabindex: "0", "aria-label": t[4] + " 사진 보기"});
      g.appendChild(sv("rect", {x: r[0], y: r[1], width: r[2], height: r[3], fill: "transparent"}));
      if (r[4] !== "p"){   // 고양이집처럼 둥근 표시는 그 자체가 표시라 작은 사진 그림을 붙이지 않음
      var bx = r[0] + r[2] - 2, by = r[1] + 2, bw = 19, bh = 14;
      g.appendChild(sv("rect", {x: bx - bw, y: by, width: bw, height: bh, rx: 3, fill: "#0a7458"}));
      g.appendChild(sv("rect", {x: bx - bw + 4, y: by + 3.5, width: bw - 8, height: bh - 6.5, rx: 1.5, fill: "none", stroke: "#fff", "stroke-width": 1.3}));
      g.appendChild(sv("circle", {cx: bx - bw / 2, cy: by + bh / 2 + 0.3, r: 2.2, fill: "none", stroke: "#fff", "stroke-width": 1.2}));
      }
      g.addEventListener("click", function(e){ e.stopPropagation(); showPics(t[4]); });
      g.addEventListener("keydown", function(e){ if (e.key === "Enter" || e.key === " "){ e.preventDefault(); showPics(t[4]); } });
      s.appendChild(g);
    });
    box.appendChild(s);
    if (f.note) box.appendChild(el("p", "mnote", f.note));
    if (hit && !keep){ box.scrollLeft = hit[0] / f.w * box.scrollWidth - box.clientWidth / 2; box.scrollTop = hit[1] / f.h * s.getBoundingClientRect().height - box.clientHeight / 2; }
    else if (at0){ box.scrollLeft = at0[0] * box.scrollWidth - box.clientWidth / 2; box.scrollTop = at0[1] * box.scrollHeight - box.clientHeight / 2; }
    // 위쪽 단추: 층 → 크게·작게
    var tabs = $("ftabs"); tabs.textContent = "";
    MAP.forEach(function(m, k){
      var b = el("button", "", m.n), c = MQ ? mapHitsOn(k).reduce(function(a, h){ return a + (h.cnt || 1); }, 0) : 0; b.setAttribute("role", "tab");
      if (c){ b.appendChild(el("sup", "", String(c))); b.setAttribute("aria-label", m.n + ", 찾은 곳 " + c + "개"); } b.setAttribute("aria-selected", k === floorNow ? "true" : "false");
      b.onclick = function(){ floorNow = k; hitRoom = -1; hitFac = null; MCUR = -1; drawMap(true); drawHits(); };
      tabs.appendChild(b);
    });
    [["－", -1], ["＋", 1]].forEach(function(z){
      var b = el("button", "zm", z[0]); b.setAttribute("aria-label", z[1] > 0 ? "지도 크게" : "지도 작게");
      b.disabled = z[1] > 0 ? zoomAt >= ZOOMS.length - 1 : zoomAt <= 0;
      b.onclick = function(){ zoomAt = Math.max(0, Math.min(ZOOMS.length - 1, zoomAt + z[1])); drawMap(true); };
      tabs.appendChild(b);
    });
  }
  function loadMap(){
    // 지도는 거의 안 바뀜: 서버가 정한 한 시간 보관을 그대로 씀 (최적화 12/7. 예전엔 cache:no-store 로 매번 받았음)
    return fetch("/api/map?v=3").then(function(r){ return r.json(); }).then(function(d){ MAP = d || []; $("s-map").hidden = !MAP.length; drawMap(); roomHash(); if (MAP.length) hashGo("s-map"); }).catch(function(){ $("s-map").hidden = true; });
  }
  // 3D 학교(/3d)에서 교실을 누르면 /#room=층번호.글자번호 로 옴 → 그 층을 열고 그 방에 표시
  function roomHash(){
    var m = /^#room=(\d+)\.(\d+)$/.exec(location.hash), f = m && MAP[+m[1]];
    if (!f || !f.t[+m[2]]) return;
    mapClear(); floorNow = +m[1]; hitRoom = +m[2]; drawMap();
    setTimeout(function(){ go("s-map"); }, 60);
    setTimeout(function(){ go("s-map"); }, 1200);   // 위쪽 급식·일정이 늦게 채워져 자리가 밀리면 한 번 더 맞춤
  }
  addEventListener("hashchange", function(){ if (MAP.length) roomHash(); });
  // 챗봇의 '링크 더 보기'(/#s-more)·'지도 보기'(/#s-map)로 오면 그 칸을 다 그린 뒤 그 자리로 감. 처음 한 번만 (앱을 다시 볼 때마다 loadInfo 가 돌므로)
  var HASHGO = false;
  function hashGo(id){
    if (HASHGO || location.hash !== "#" + id) return;
    HASHGO = true;
    setTimeout(function(){ go(id); }, 60);
    setTimeout(function(){ go(id); }, 1200);   // 위쪽 급식·일정이 늦게 채워져 자리가 밀리면 한 번 더 맞춤
  }

  // ----- 급식 알림 -----
  // 이 기기의 구독을 열 때마다 서버에 다시 알려 줌(서버가 다시 켜져도 살아 있게). 서버가 '끝난 주소'라고 답하면
  // (브라우저가 구독을 지웠거나 바꾼 경우) 스스로 새로 구독함. 아이폰은 사용자가 누를 때만 구독할 수 있어서 버튼을 보여 줌
  // 받을 끼니(아침·점심·저녁)는 기기마다 고름(로그인 없음): 이 기기에 적어 두고(PICK) 서버의 구독 기록에도 같이 적음.
  // 고친 것을 아직 서버에 못 적었으면 DIRTY 가 남아 있어서, 다음에 서버와 닿을 때(앱을 다시 열거나 인터넷이 다시 이어질 때) 마저 적음.
  // 서버에 보내는 것은 keep() 하나로만, 앞의 것이 끝난 뒤에 다음 것을 보냄(나중에 고친 것이 먼저 고친 것에 덮이지 않게).
  var pushKey = "", swReg = null, curSub = null, WANT = "ushs-meal-push", waitTest = null, lastCheck = 0;
  var PICK = "ushs-meal-pick", DIRTY = "ushs-meal-pick-dirty", pickSeq = 0, saveT = null, line = Promise.resolve();
  var testAt = 0, gotTest = 0, sentTest = false;
  var MEALS = [{c: "1", n: "아침", t: "7시"}, {c: "2", n: "점심", t: "11시"}, {c: "3", n: "저녁", t: "5시"}];
  var UA = navigator.userAgent, IOS = /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
  var SAMSUNG = /SamsungBrowser/i.test(UA), ANDROID = /Android/i.test(UA);
  var NOSVC = "이 브라우저는 급식 알림을 받을 수 없어요. " + (IOS ? "사파리로" : "크롬이나 삼성 인터넷으로") + " 열어 주세요.";
  function b64u(s){ var p = (s + "===".slice((s.length + 3) % 4)).replace(/-/g, "+").replace(/_/g, "/"), r = atob(p), a = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) a[i] = r.charCodeAt(i); return a; }
  function post(url, body){ return fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)}).then(function(r){ return r.json(); }); }
  var MEM = {};
  function ls(k, v){
    // 이 기기에 적어 두기: ls(k) 읽기, ls(k, 값) 쓰기, ls(k, null) 지우기.
    // 사생활 보호 모드 등에서 저장소가 막히면 이 화면이 열려 있는 동안만 메모리(MEM)에 둠
    if (v === undefined){
      if (k in MEM) return MEM[k];
      try { return localStorage.getItem(k); } catch (e) { return null; }
    }
    try {
      if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v);
      delete MEM[k];
    } catch (e) { MEM[k] = v === null ? null : String(v); }
    return null;
  }
  function want(v){ return ls(WANT, v == null ? undefined : v); }
  function sameKey(sub){
    // 서버 열쇠가 바뀌었으면 예전 구독으로는 알림이 오지 않음
    try {
      var k = sub.options && sub.options.applicationServerKey, b = b64u(pushKey);
      if (!k) return true;
      var a = new Uint8Array(k);
      if (a.length !== b.length) return false;
      for (var i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    } catch (e) {}
    return true;
  }
  function lastText(l){ return l && l.w ? " 마지막 알림: " + l.day + " " + l.w + (l.seen ? " (도착)" : "") : ""; }

  // 받을 끼니: "123" 처럼 급식 코드(1 아침 · 2 점심 · 3 저녁)를 차례대로 담은 글자
  function allPick(){ return MEALS.map(function(m){ return m.c; }).join(""); }
  function cleanPick(v){ v = String(v || ""); return MEALS.filter(function(m){ return v.indexOf(m.c) >= 0; }).map(function(m){ return m.c; }).join(""); }
  function pick(){ return cleanPick(ls(PICK)) || allPick(); }
  function pickText(p){ return MEALS.filter(function(m){ return p.indexOf(m.c) >= 0; }).map(function(m){ return m.n + " " + m.t; }).join(" · "); }
  function onMsg(){ return "급식이 있는 날 " + pickText(pick()) + "에 알려 드려요."; }
  function setMeals(list){
    // 서버 설정(app.py 의 PUSH_SLOTS)에 적힌 끼니 이름과 시각을 따름
    var ok = Array.isArray(list) && list.length > 0 && list.every(function(m){ return m && /^\w$/.test(String(m.c)) && m.n && m.t; });
    if (!ok) return;
    MEALS = list.map(function(m){ return {c: String(m.c), n: String(m.n), t: String(m.t)}; });
    [].slice.call($("npick").querySelectorAll("button")).forEach(function(b){ b.parentNode.removeChild(b); });
  }
  function drawPick(){
    var box = $("npick"), p = pick();
    if (!box.querySelector("button")) MEALS.forEach(function(m){
      var b = el("button", "", m.n + " " + m.t);
      b.type = "button";
      b.setAttribute("data-c", m.c);
      b.onclick = function(){ toggleMeal(m.c); };
      box.appendChild(b);
    });
    [].slice.call(box.querySelectorAll("button")).forEach(function(b){
      b.setAttribute("aria-pressed", p.indexOf(b.getAttribute("data-c")) >= 0 ? "true" : "false");
    });
  }
  function toggleMeal(c){
    var p = pick(), next = p.indexOf(c) >= 0 ? p.split(c).join("") : cleanPick(p + c);
    if (!next){
      $("nmsg").textContent = curSub ? "끼니를 하나 이상 골라 주세요. 알림을 모두 끄려면 '급식 알림 끄기'를 눌러 주세요." : "끼니를 하나 이상 골라 주세요.";
      return;
    }
    ls(PICK, next); ls(DIRTY, "1"); pickSeq++;
    drawPick();
    if (curSub) saveSoon();
    else $("nmsg").textContent = pickText(next) + "에 받아요. '급식 알림 받기'를 누르면 켜져요.";
  }
  function saveSoon(){
    // 빠르게 여러 번 눌러도 마지막에 고른 것을 한 번만 저장함
    clearTimeout(saveT);
    $("nmsg").textContent = "저장하는 중…";
    saveT = setTimeout(savePick, 600);
  }
  function savePick(){
    clearTimeout(saveT); saveT = null;
    var sub = curSub;
    if (!sub || !ls(DIRTY)) return;
    keep(sub, {}).then(function(r){
      if (r && r.gone) return heal(sub);
      if (!r || !r.ok) throw new Error("server");
      if (!ls(DIRTY) && curSub === sub) $("nmsg").textContent = "저장했어요. " + onMsg();   // 그사이 또 고쳤으면 다음 저장이 알려 줌
    }).catch(function(){
      if (curSub === sub) $("nmsg").textContent = "끼니를 저장하지 못했어요. 인터넷이 이어지면 다시 저장할게요.";
    });
  }

  function notiUI(sub, msg){
    curSub = sub || null;
    $("noti").hidden = false;
    $("npick").hidden = false;
    drawPick();
    $("nbtn").hidden = false;
    $("nbtn").textContent = sub ? "급식 알림 끄기" : "급식 알림 받기";
    $("nbtn").className = sub ? "on" : "";
    $("ntest").hidden = !sub;
    $("nhelp").hidden = false;
    $("nmsg").textContent = msg != null ? msg : (sub ? onMsg() : "받을 끼니를 고른 뒤 '급식 알림 받기'를 눌러 주세요.");
    if (sub && ls(DIRTY)) saveSoon();   // 아직 서버에 못 적은 끼니가 있으면 마저 적음
  }
  function blocked(){
    notiUI(null, "이 기기에서 이 사이트의 알림이 차단되어 있어요. 아래 방법으로 허용한 뒤 '급식 알림 받기'를 눌러 주세요.");
    openHelp(true);
  }
  function keep(sub, extra){
    // 서버에 이 기기의 구독과 고른 끼니를 알려 줌. 답: {ok, known, m, last} 또는 {gone: true}
    // set = 이 기기에서 끼니를 고쳤으니 서버 것을 바꾸라는 뜻. 아니면 서버에 적힌 끼니(m)가 이 기기의 값이 됨
    function run(){
      var body = sub.toJSON(), mine = pickSeq;
      for (var k in (extra || {})) body[k] = extra[k];
      body.m = pick();
      if (ls(DIRTY) || body.fresh) body.set = 1;
      return post("/api/push/subscribe", body).then(function(r){
        if (r && r.ok && r.m && mine === pickSeq){   // 보내는 사이에 또 고치지 않았을 때만
          var m = cleanPick(r.m);
          if (m) ls(PICK, m);
          ls(DIRTY, null);
          drawPick();
        }
        return r;
      });
    }
    var p = line.then(run, run);
    line = p.catch(function(){});
    return p;
  }
  function subscribeNew(extra){
    return swReg.pushManager.subscribe({userVisibleOnly: true, applicationServerKey: b64u(pushKey)}).then(function(s){
      return keep(s, extra).then(function(r){
        if (!r || !r.ok){
          var why = r && r.why === "service" ? "service" : (r && r.full ? "full" : "server");
          if (why === "service") return s.unsubscribe().catch(function(){}).then(function(){ throw new Error(why); });
          throw new Error(why);
        }
        want("on");
        return s;
      });
    });
  }
  function heal(old){
    // 끊긴 구독을 다시 잇기: 예전 구독을 지우고 새로 구독함 (크롬·삼성 인터넷은 알림이 허용된 상태면 바로 됨). 고른 끼니는 그대로 이어짐
    return (old ? old.unsubscribe().catch(function(){}) : Promise.resolve()).then(function(){
      if (IOS || Notification.permission !== "granted"){ notiUI(null, "알림 연결이 끊겼어요. '급식 알림 받기'를 한 번 더 눌러 주세요."); return; }
      return subscribeNew({fresh: 1}).then(function(s){ notiUI(s, "알림 연결이 끊겨 있어서 다시 이었어요. " + onMsg()); });
    }).catch(function(){ notiUI(null, "알림 연결이 끊겼어요. '급식 알림 받기'를 한 번 더 눌러 주세요."); });
  }
  function check(sub){
    lastCheck = Date.now();
    if (!sameKey(sub)) return heal(sub);
    return keep(sub, {check: 1}).then(function(r){
      if (r && r.gone){
        if (want() === "off") return sub.unsubscribe().catch(function(){}).then(function(){ notiUI(null); });
        return heal(sub);
      }
      if (r && r.why === "service") return sub.unsubscribe().catch(function(){}).then(function(){ notiUI(null, NOSVC); });
      if (r && r.ok === false){ notiUI(sub, "알림 서버에 이 기기를 등록하지 못했어요. '급식 알림 끄기'를 눌렀다가 다시 켜 주세요."); return; }
      want("on");
      notiUI(sub, r && r.ok ? onMsg() + lastText(r.last) : null);
    }, function(){ notiUI(sub); });
  }
  function helpList(){
    var app = SAMSUNG ? "삼성 인터넷" : "Chrome", list = [];
    if (IOS){
      list.push("<b>설정 → 알림 → __SHORT__</b>에서 '알림 허용'을 켜 주세요. 집중 모드(방해 금지)가 켜져 있으면 알림이 보이지 않아요.");
      list.push("홈 화면의 <b>__SHORT__</b> 앱을 지웠다면, 사파리에서 다시 '홈 화면에 추가'를 한 뒤 그 앱에서 알림을 켜 주세요.");
    } else {
      list.push("주소창 왼쪽 자물쇠(또는 ⓘ) → <b>권한</b> → <b>알림</b>을 '허용'으로 해 주세요.");
      if (ANDROID){
        list.push("휴대폰 <b>설정 → 애플리케이션 → " + app + " → 알림</b>이 켜져 있어야 해요. 홈 화면에 앱으로 설치했다면 그 앱의 알림도 켜 주세요.");
        list.push("배터리 절전에서 " + app + "이 '절전 앱'이나 '잠자는 앱'에 들어 있으면 알림이 늦거나 안 와요. 목록에서 빼 주세요.");
      }
      list.push("방해 금지 모드가 켜져 있으면 알림이 소리 없이 와요.");
    }
    list.push("알림은 모든 기기에 한꺼번에 보내요. 친구보다 늦게 오면 그 휴대폰의 절전 설정 때문인 경우가 많아요.");
    if (curSub) list.push("그래도 안 되면 <b>급식 알림 끄기</b>를 눌렀다가 다시 <b>급식 알림 받기</b>를 눌러 주세요.");
    return list;
  }
  function openHelp(force){
    var ol = $("nhelpbox");
    if (!force && !ol.hidden){ ol.hidden = true; return; }
    ol.textContent = "";
    helpList().forEach(function(t){ var li = el("li"); li.innerHTML = t; ol.appendChild(li); });
    ol.hidden = false;
  }
  $("nhelp").onclick = function(){ openHelp(false); };
  function testArrived(){
    clearTimeout(waitTest); waitTest = null;
    var sec = Math.max(0.1, (gotTest - testAt) / 1000);
    $("nmsg").textContent = "시험 알림이 이 기기에 " + sec.toFixed(1) + "초 만에 도착했어요. 화면에 알림이 안 보였다면 아래 '알림이 안 와요?'를 확인해 주세요.";
  }
  function onSwMsg(e){
    var d = e.data || {};
    if (d.type === "meal-push" && d.tag === "test" && testAt && !gotTest && Date.now() - testAt < 120000){
      gotTest = Date.now();
      if (sentTest) testArrived();   // 서버의 답보다 알림이 먼저 오면, 답을 받은 뒤에 알려 줌
    }
  }
  function initPush(){
    var inapp = /KAKAOTALK|NAVER\(|Instagram|FBAN|FBAV|Line\/|DaumApps|everytimeApp|; wv\)/i.test(UA);
    var standalone = navigator.standalone === true || (window.matchMedia && matchMedia("(display-mode: standalone)").matches);
    function cant(msg){ $("noti").hidden = false; $("npick").hidden = true; $("nbtn").hidden = true; $("ntest").hidden = true; $("nhelp").hidden = true; $("nmsg").textContent = msg; }
    function steps(title, list){
      cant(title);
      var ol = $("nsteps"); ol.textContent = "";
      list.forEach(function(t){ var li = el("li"); li.innerHTML = t; ol.appendChild(li); });
      ol.hidden = false;
    }
    var here = location.host + location.pathname;
    // 아이폰의 앱 안 브라우저(카톡·밴드 등)는 이름표에 Safari 가 없음. 홈 화면 앱은 이름표에 Safari 가 없어도 standalone 이라 여기에 걸리지 않음
    if (inapp || (IOS && !standalone && !/Safari\//.test(UA))){
      // 카톡·네이버 같은 앱 안의 브라우저는 알림을 못 켜므로, 한 번 눌러서 진짜 브라우저로 넘어가게 함
      var ext = /KAKAOTALK/i.test(UA) ? "kakaotalk://web/openExternal?url=" + encodeURIComponent("https://" + here)
              : IOS ? "x-safari-https://" + here
              : "intent://" + here + "#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=" + encodeURIComponent("https://" + here) + ";end";
      cant("급식 알림은 " + (IOS ? "사파리" : "크롬") + "에서 켤 수 있어요. 단추가 안 되면 " + (IOS ? "화면의 ⋯ 또는 공유 메뉴에서 'Safari로 열기'" : "오른쪽 위 ⋮ 메뉴에서 '다른 브라우저로 열기'") + "를 눌러 주세요.");
      $("nopen").hidden = false;
      $("nopen").textContent = IOS ? "사파리로 열기" : "크롬으로 열기";
      $("nopen").setAttribute("data-href", ext);
      $("nopen").onclick = function(){ location.href = ext; };
      return;
    }
    if (IOS && !standalone){
      steps("아이폰은 홈 화면에 추가해야 급식 알림을 받을 수 있어요. 한 번만 하면 돼요.", [
        "화면 아래(또는 위)의 <b>공유 버튼</b>(네모에서 화살표가 나오는 모양)을 눌러요.",
        "<b>홈 화면에 추가</b>를 누르고 <b>추가</b>를 눌러요.",
        "홈 화면에 생긴 <b>__SHORT__</b> 앱을 열고 받을 끼니를 고른 뒤 <b>급식 알림 받기</b>를 눌러요."]);
      return;
    }
    if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window)){
      cant(IOS ? "급식 알림: 아이폰 소프트웨어를 16.4 이상으로 업데이트하면 켤 수 있어요." : "급식 알림: 이 브라우저에서는 켤 수 없어요. 크롬이나 삼성 인터넷으로 열어 주세요.");
      return;
    }
    navigator.serviceWorker.addEventListener("message", onSwMsg);
    if (navigator.serviceWorker.startMessages) navigator.serviceWorker.startMessages();
    getJSON("/api/push/key").then(function(k){
      if (!k.on) return;
      pushKey = k.key;
      setMeals(k.meals);
      return navigator.serviceWorker.register("/sw.js").then(function(reg){
        swReg = reg;
        return reg.pushManager.getSubscription();
      }).then(function(sub){
        if (sub) return check(sub);
        var p = Notification.permission;
        if (p === "denied") return blocked();
        if (p === "granted" && want() === "on") return heal(null);   // 켜 두었는데 구독이 사라짐 → 다시 이음
        notiUI(null);
      });
    }).catch(function(){ cant("급식 알림을 준비하지 못했어요. 새로 고침한 뒤 다시 확인해 주세요."); });
    // 앱을 다시 열면(다른 앱 갔다 오면) 10분에 한 번 구독 상태를 다시 확인함. 못 적은 끼니가 있으면 바로
    document.addEventListener("visibilitychange", function(){
      if (!document.hidden && curSub && (Date.now() - lastCheck > 600000 || ls(DIRTY))) check(curSub);
    });
    window.addEventListener("online", function(){ if (curSub && ls(DIRTY)) savePick(); });
    window.addEventListener("storage", function(e){ if (e.key === PICK && !$("npick").hidden) drawPick(); });   // 다른 창에서 고친 것
  }
  $("nbtn").onclick = function(){
    if (!swReg || !pushKey){ $("nmsg").textContent = "알림을 준비하는 중이에요. 잠시 뒤에 다시 눌러 주세요."; return; }
    var b = $("nbtn");
    if (curSub){
      var sub = curSub, ep = sub.endpoint;
      b.disabled = true;
      want("off");
      clearTimeout(saveT); saveT = null;
      sub.unsubscribe().catch(function(){}).then(function(){
        post("/api/push/unsubscribe", {endpoint: ep}).catch(function(){});
        notiUI(null, "알림을 껐어요.");
      }).then(function(){ b.disabled = false; });
      return;
    }
    if (Notification.permission === "denied"){ blocked(); return; }
    b.disabled = true;
    $("nmsg").textContent = "알림을 켜는 중…";
    // 아이폰은 누른 순간 바로 구독을 불러야 알림 허용 창이 뜸. 그래서 다른 일을 먼저 하지 않음
    subscribeNew({fresh: 1, hello: true}).then(function(s){
      notiUI(s, "알림을 켰어요. " + onMsg() + " 확인 알림이 곧 와요.");
    }).catch(function(e){
      var name = e && e.name, why = e && e.message;
      if (Notification.permission === "denied") blocked();
      else if (name === "NotAllowedError") notiUI(null, "알림 허용 창에서 '허용'을 눌러야 켜져요. 창이 안 보였다면 주소창의 자물쇠나 종 모양을 눌러 알림을 허용해 주세요.");
      else if (name === "InvalidStateError"){
        // 예전 열쇠로 만든 구독이 남아 있음 → 지우고 한 번 더 누르게 함
        swReg.pushManager.getSubscription().then(function(o){ return o && o.unsubscribe(); }).catch(function(){}).then(function(){ notiUI(null, "한 번 더 눌러 주세요."); });
      }
      else if (why === "service") notiUI(null, NOSVC);
      else if (why === "full") notiUI(null, "알림을 받는 기기가 너무 많아서 지금은 더 켤 수 없어요.");
      else notiUI(null, why === "server" ? "알림 등록에 실패했어요. 잠시 뒤 다시 눌러 주세요." : "알림을 켜지 못했어요. 잠시 뒤 다시 눌러 주세요.");
    }).then(function(){ b.disabled = false; });
  };
  // 안드로이드 크롬: 한 번 눌러 홈 화면에 앱으로 설치
  var instEvt = null;
  window.addEventListener("beforeinstallprompt", function(e){ e.preventDefault(); instEvt = e; $("noti").hidden = false; $("ninst").hidden = false; });
  window.addEventListener("appinstalled", function(){ $("ninst").hidden = true; });
  $("ninst").onclick = function(){ if (instEvt){ instEvt.prompt(); instEvt = null; $("ninst").hidden = true; } };
  $("ntest").onclick = function(){
    var sub = curSub, b = $("ntest");
    if (!sub) return;
    b.disabled = true;
    testAt = Date.now(); gotTest = 0; sentTest = false;
    clearTimeout(waitTest); waitTest = null;
    $("nmsg").textContent = "시험 알림을 보내는 중…";
    keep(sub, {check: 1}).then(function(r){
      if (r && r.gone) return heal(sub);
      return post("/api/push/test", {endpoint: sub.endpoint}).then(function(t){
        if (t && t.gone) return heal(sub);
        if (!t || !t.ok){ $("nmsg").textContent = t && t.why ? "방금 보냈어요. 10초쯤 뒤에 다시 눌러 주세요." : "시험 알림을 보내지 못했어요. 잠시 뒤 다시 눌러 주세요."; return; }
        sentTest = true;
        if (gotTest) return testArrived();
        $("nmsg").textContent = "시험 알림을 보냈어요(누른 이 기기에만 가요). 몇 초 안에 와요.";
        waitTest = setTimeout(function(){
          waitTest = null;
          $("nmsg").textContent = "시험 알림이 왔나요? 안 왔다면 아래 방법을 확인해 주세요.";
          openHelp(true);
        }, 20000);
      });
    }).catch(function(){ $("nmsg").textContent = "시험 알림을 보내지 못했어요."; }).then(function(){ setTimeout(function(){ b.disabled = false; }, 3000); });
  };

  // ----- 검색 -----
  function go(id){
    if (id === "s-clubs") openClubs();
    if (id === "s-more") moreFold(true);
    var e = $(id);
    if (e && PHONE.matches && e.classList.contains("mpage")){ $("hits").hidden = true; return uiOpen({ui: "view", id: id}); } if (e && !e.hidden) e.scrollIntoView({behavior: "smooth", block: "start"}); }
  function search(q){
    var n = norm(q), out = [], seen = {};
    if (!n) return out;
    function add(kind, title, sub, act){ var k = kind + title; if (!seen[k] && norm(title + sub).indexOf(n) >= 0){ seen[k] = 1; out.push({kind: kind, title: title, sub: sub, act: act}); } }
    MAP.forEach(function(f, k){ f.t.forEach(function(t, i){
      var name = t[4], num = t[5] || "", sub = (t[6] ? t[6] + " " : "") + f.n[0] + "층", key = "교실" + name + num + sub;   // 방 이름이나 호실 번호(B301)로 찾음
      if (name && !seen[key] && (norm(name).indexOf(n) >= 0 || (num && norm(num).indexOf(n) >= 0))){ seen[key] = 1; out.push({kind: "교실", title: name + (num ? " (" + num + ")" : ""), sub: sub, act: {floor: k, room: i}}); }
    }); });
    (INFO.links || []).forEach(function(x){ add("바로가기", x.title, x.desc, {url: x.url}); });
    (INFO.more || []).forEach(function(x){ add("링크", x.title, x.group + (x.sub ? " · " + x.sub : ""), {url: x.url}); });
    (INFO.connectors || []).forEach(function(x){ add("AI 커넥터", x.title, x.desc, {sec: "s-conn"}); });
    if (INFO.term) INFO.term.items.forEach(function(x){
      var key = "일정" + x.name + x.s, sub = termSpan(x);   // 이름이 같은 일정(개학 등)도 날짜가 다르면 따로 보여 줌
      if (!seen[key] && norm(x.name + sub).indexOf(n) >= 0){ seen[key] = 1; out.push({kind: "일정", title: x.name, sub: sub, act: {sec: "s-sched", month: (x.s < INFO.term.months[0] ? x.e : x.s).slice(0, 7)}}); }
    });
    else (INFO.schedule || []).forEach(function(x){ add("일정", x.name, x.day + " · " + x.dday, {sec: "s-sched"}); });
    (INFO.events || []).forEach(function(x){ add("행사", x.title, x.day, {sec: "s-events"}); });
    (INFO.clubs || []).forEach(function(x){ add("동아리", x.name, x.desc, {sec: "s-clubs"}); });
    (INFO.promo || []).forEach(function(x){ add("소식", x.title, x.desc, {sec: "s-promo"}); });
    NEWS.forEach(function(x){ add("기사", x.title, x.source + " · " + x.day, {url: x.url}); });
    if ("급식아침점심저녁조식중식석식".indexOf(n) >= 0) out.push({kind: "급식", title: "급식 보기", sub: "", act: {sec: "meal"}});
    return out.slice(0, 30);
  }
  function showHits(){
    var q = $("q").value, box = $("hits"); box.textContent = "";
    if (!norm(q)){ box.hidden = true; return; }
    var res = search(q); box.hidden = false;
    if (!res.length){ box.appendChild(el("div", "muted", "'" + q + "' 검색 결과가 없어요.")); return; }
    res.forEach(function(h){
      var r = row({tag: h.kind, title: h.title, desc: h.sub, url: h.act.url});
      if (!h.act.url){ r.setAttribute("role", "button"); r.tabIndex = 0;
        r.onclick = function(){
          if (h.act.month){ termMonth = h.act.month; pastOpen = true; drawTerm(); }
          if (h.act.room != null){ mapClear(); floorNow = h.act.floor; hitRoom = h.act.room; drawMap(); go("s-map"); } else go(h.act.sec);
          box.hidden = true;
        };
        r.onkeydown = function(e){ if (e.key === "Enter") r.onclick(); };
      }
      box.appendChild(r);
    });
  }
  $("q").addEventListener("input", showHits);
  $("q").addEventListener("focus", showHits);

  // ----- 바로가기 더보기 · 링크 모음 접기 -----
  var LXOPEN = false;
  function linksx(open){ LXOPEN = open; $("linksx").hidden = !open; $("linksxb").textContent = open ? "접기" : "더보기 (교직원 찾기 " + $("linksx").children.length + "개)"; $("linksxb").setAttribute("aria-expanded", open ? "true" : "false"); }
  $("linksxb").onclick = function(){ linksx(!LXOPEN); };
  function moreFold(open){
    $("s-more").classList.toggle("fold", !open); $("moretg").textContent = open ? "숨기기" : "펼치기"; $("moretg").setAttribute("aria-expanded", open ? "true" : "false");
  }
  $("moretg").onclick = function(){ var open = $("s-more").classList.contains("fold"); moreFold(open); try { localStorage.setItem("ushs-more", open ? "1" : ""); } catch (e) {} };
  try { moreFold(localStorage.getItem("ushs-more") === "1"); } catch (e) {}

  // ----- 폰 메뉴 (세 막대) -----
  // 폰에서는 동아리·기사·AI 커넥터를 첫 화면에서 빼고, 세 막대 → 메뉴 → 그 항목만 보이는 화면으로 넘어감. 뒤로 가기 버튼도 됨. PC 는 그대로
  var PHONE = window.matchMedia ? matchMedia("(max-width: 899px)") : {matches: false}, PEND = "";
  function uiShow(s){
    var b = document.body, m = !!(s && s.ui === "menu"), v = s && s.ui === "view" ? $(s.id) : null;
    b.classList.toggle("m", m); $("mmenu").hidden = !m;
    b.classList.toggle("v", !!v); $("vbar").hidden = !v;
    [].forEach.call(document.querySelectorAll(".body .on"), function(e){ e.classList.remove("on"); });
    if (v){ v.classList.add("on"); if (v.parentNode.classList.contains("cols")) v.parentNode.classList.add("on"); if (s.id === "s-clubs") openClubs(); }
    $("burger").classList.toggle("x", m); $("burger").setAttribute("aria-expanded", m ? "true" : "false");
    $("burger").setAttribute("aria-label", m ? "메뉴 닫기" : "전체 메뉴");
    if (m || v) scrollTo(0, 0);
  }
  function uiState(){ var s = history.state; return s && s.ui ? s : null; }
  function uiOpen(s){ if (uiState()) history.replaceState(s, ""); else history.pushState(s, ""); uiShow(s); }
  function uiHome(id){ PEND = id || ""; if (uiState()) history.back(); else { uiShow(null); if (PEND){ go(PEND); PEND = ""; } } }
  addEventListener("popstate", function(){ uiShow(uiState()); if (PEND){ var id = PEND; PEND = ""; setTimeout(function(){ go(id); }, 30); } });
  $("burger").onclick = function(){ var s = uiState(); if (s && s.ui === "menu") uiHome(); else uiOpen({ui: "menu"}); };
  $("vback").onclick = function(){ uiHome(); };
  [].forEach.call(document.querySelectorAll("#mmenu [data-go]"), function(b){ b.onclick = function(){ uiHome(b.getAttribute("data-go")); }; });
  [].forEach.call(document.querySelectorAll("#mmenu [data-view]"), function(b){ b.onclick = function(){ uiOpen({ui: "view", id: b.getAttribute("data-view")}); }; });
  if (uiState()) uiShow(uiState());

  // ----- 우리 반 시간표 (나이스) -----
  var TT = {g:0, c:0, mon:"", classes:null, pickG:0};
  function ttSaved(){ try { var v = (localStorage.getItem("ushs-tt") || "").split("-"); return [+v[0] || 0, +v[1] || 0]; } catch (e) { return [0, 0]; } }
  function ttSave(g, c){ try { localStorage.setItem("ushs-tt", g + "-" + c); } catch (e) {} }
  function ttPick(){
    $("ttpick").hidden = false; $("ttchg").hidden = true;
    var gb = $("ttg"), cb = $("ttc"), cl = TT.classes || {"1":4, "2":4, "3":4};
    gb.textContent = "";
    Object.keys(cl).forEach(function(g){ chip(gb, g + "학년", +g === TT.pickG, function(){ TT.pickG = +g; ttPick(); }); });
    cb.textContent = ""; cb.hidden = !TT.pickG;
    if (TT.pickG) for (var k = 1; k <= (cl[TT.pickG] || 4); k++) (function(k){ chip(cb, k + "반", TT.pickG === TT.g && k === TT.c, function(){ TT.g = TT.pickG; TT.c = k; ttSave(TT.g, TT.c); $("ttpick").hidden = true; loadTT(""); }); })(k);
  }
  // 나이스 시간표에는 수업 교실이 없음(우리 학교는 강의실 칸에 반 번호만 들어 있음) → 과목 이름으로 지도에서 그 과목 교실을 찾아 줌
  // 12/16 사용자: 한국사는 사회2실, 사회는 사회1실, 정보 과목(인공지능 기초·데이터 과학 등)은 멀티미디어실
  var TT_ROOM = [
    [/물리|전자기|역학|양자|열역학/, "물리"], [/화학/, "화학"], [/생명|생물|유전|세포/, "생물"], [/지구|천문|천체|기상|해양/, "지구"],
    [/수학|대수|기하|미적|확률|통계|해석/, "수학"], [/국어|문학|독서|화법|작문|언어|매체/, "국어"], [/영어|English/i, "영어"],
    [/한국사|역사/, "사회2실"], [/사회|윤리|경제|지리|정치|법/, "사회1실"], [/정보|프로그래밍|인공지능|컴퓨터|데이터|알고리즘/, "멀티미디어실"],
    [/음악/, "음악실"], [/미술/, "미술실"], [/체육|운동|스포츠/, "체육관"]
  ];
  function ttRoomKw(t){
    t = String(t || "").replace(/\[[^\]]*\]/g, "");
    for (var i = 0; i < TT_ROOM.length; i++) if (TT_ROOM[i][0].test(t)){
      var k = TT_ROOM[i][1];
      return /실험/.test(t) && i < 4 ? k + "실험" : k;
    }
    return "";
  }
  function ttGoRoom(kw){ if (!MAP.length) return; $("mq").value = kw; mapQuery(kw, false); if (MHITS.length === 1) mapPick(0); go("s-map"); }
  function drawTT(d){
    var box = $("ttbox"); box.textContent = "";
    $("ttchg").hidden = false;
    var h = el("div", "tthead");
    h.appendChild(el("b", "", d.g + "학년 " + d.c + "반 · " + d.range));
    var wk = el("div", "wk"), pv = el("button", "", "◀"), now = el("button", "", "이번 주"), nx = el("button", "", "▶");
    pv.setAttribute("aria-label", "지난 주"); nx.setAttribute("aria-label", "다음 주");
    pv.onclick = function(){ loadTT(d.prev); }; nx.onclick = function(){ loadTT(d.next); }; now.onclick = function(){ loadTT(""); };
    now.disabled = !TT.manual;
    wk.appendChild(pv); wk.appendChild(now); wk.appendChild(nx); h.appendChild(wk); box.appendChild(h);
    if (d.error){ box.appendChild(el("div", "muted", "시간표를 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.")); return; }
    var days = d.days || [], n = 0;
    days.forEach(function(x){ n = Math.max(n, x.p.length); });
    if (!n){ box.appendChild(el("div", "muted", "이 주의 시간표가 나이스에 없어요. 방학·휴업일이거나 아직 올라오지 않았을 수 있어요.")); return; }
    var g = el("div", "ttg");
    g.appendChild(el("div", "pn", ""));
    days.forEach(function(x){ var w = el("div", "wd" + (x.date === d.today ? " now" : ""), x.wd); w.appendChild(el("small", "", x.md)); g.appendChild(w); });
    for (var i = 0; i < n; i++){
      g.appendChild(el("div", "pn", String(i + 1)));
      days.forEach(function(x){
        var t = x.p[i], cls = "c" + (x.date === d.today ? " now" : "");
        if (!x.p.length) g.appendChild(el("div", cls + " off", i ? "" : "수업 없음"));
        else {
          var kw = t ? ttRoomKw(t) : "", cell = el("div", cls + (t ? "" : " x") + (kw ? " go" : ""), t || "-");
          if (/실$|관$/.test(kw)){ cell.appendChild(document.createElement("br")); cell.appendChild(el("small", "rm", kw)); }
          if (kw){ cell.setAttribute("role", "button"); cell.tabIndex = 0; cell.title = kw + " 교실 지도에서 찾기"; cell.onclick = function(){ ttGoRoom(kw); }; cell.onkeydown = function(e){ if (e.key === "Enter") ttGoRoom(kw); }; }
          g.appendChild(cell);
        }
      });
    }
    box.appendChild(g);
    box.appendChild(el("p", "ttnote", "나이스에 올라온 시간표예요. 바뀐 수업은 반영이 늦을 수 있어요. 과목을 누르면 학교 지도에서 그 과목 교실을 찾아 보여 줘요."));
  }
  function loadTT(mon){
    TT.manual = !!mon;
    if (!TT.g){ return getJSON("/api/timetable").then(function(d){ TT.classes = d.classes; ttPick(); }).catch(function(){ ttPick(); }); }
    $("ttbox").textContent = ""; $("ttbox").appendChild(el("div", "muted", "불러오는 중…"));
    return getJSON("/api/timetable?g=" + TT.g + "&c=" + TT.c + (mon ? "&d=" + mon : "")).then(function(d){
      TT.classes = d.classes;
      if (!d.g){ TT.g = TT.c = 0; ttPick(); $("ttbox").textContent = ""; return; }
      drawTT(d);
    }).catch(function(){ drawTT({g:TT.g, c:TT.c, range:"", error:true}); });
  }
  $("ttchg").onclick = function(){ TT.pickG = TT.g; ttPick(); $("ttpick").scrollIntoView({block:"nearest"}); };
  (function(){ var s = ttSaved(); TT.g = s[0]; TT.c = s[1]; })();

  function clock(){
    var n = new Date();
    $("clock").textContent = (n.getMonth() + 1) + "월 " + n.getDate() + "일 " + "일월화수목금토"[n.getDay()] + "요일";
  }

  clock(); loadMeal(""); loadTT(""); loadInfo(); loadNews(); loadMap(); initPush();
  // 앱을 다시 열면(다른 앱 갔다 오면) 지금 시간에 맞는 급식으로 새로 고침
  document.addEventListener("visibilitychange", function(){
    if (!document.hidden){ clock(); if (!state.manual) loadMeal(""); if (!TT.manual && TT.g) loadTT(""); loadInfo(); }
  });
})();
</script>
</body>
</html>
"""

SW = r"""// 급식 알림 서비스 워커 (/sw.js)
self.addEventListener("install", function(e){ self.skipWaiting(); });
self.addEventListener("activate", function(e){ e.waitUntil(self.clients.claim()); });
function b64u(s){ var p = (s + "===".slice((s.length + 3) % 4)).replace(/-/g, "+").replace(/_/g, "/"), r = atob(p), a = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) a[i] = r.charCodeAt(i); return a; }
function post(url, body){ return fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)}); }
self.addEventListener("push", function(e){
  var d = {};
  try { d = e.data.json(); } catch (x) {}
  // 알림을 먼저 띄움(아이폰은 받은 알림을 안 띄우면 알림 권한을 거둬 감). 그와 함께 열린 화면과 서버에 '도착했다'고 알려 줌
  var opt = {body: d.body || "", icon: "/icon.png?v=2", badge: "/icon.png?v=2", tag: d.tag || "meal", data: {url: d.url || "/"}};
  if (d.tag === "test") opt.renotify = true;   // 시험 알림은 여러 번 눌러도 그때마다 울리게 (같은 tag 는 소리 없이 바뀌기만 함)
  var title = d.title || "급식 알림";
  // 휴대폰이 절전 등으로 알림을 붙잡고 있다가 몇 시간 뒤(예: 밤 12시)에야 넘겨주는 일이 있음.
  // 보낸 지 1시간 30분이 넘은 끼니 알림은 소리 없이, 언제 급식인지 날짜를 붙여 '늦게 도착'이라고 띄움 (안 띄우면 브라우저가 다른 알림을 대신 띄움)
  var at = Number(d.at) || 0;
  if (at && /^meal-/.test(d.tag || "") && Date.now() / 1000 - at > 5400){
    var t = new Date(at * 1000);
    title = (t.getMonth() + 1) + "월 " + t.getDate() + "일 " + (d.w || "") + " 급식 (늦게 도착)";
    opt.silent = true;
  }
  var show = self.registration.showNotification(title, opt);
  var tell = self.clients.matchAll({type: "window", includeUncontrolled: true}).then(function(list){
    list.forEach(function(c){ c.postMessage({type: "meal-push", tag: d.tag || "", k: d.k || ""}); });
  }).catch(function(){});
  var ack = !/^\d{8}-\d$/.test(d.k || "") ? null : self.registration.pushManager.getSubscription().then(function(s){
    if (s) return post("/api/push/ack", {endpoint: s.endpoint, k: d.k});
  }).catch(function(){});
  e.waitUntil(Promise.all([show, tell, ack]));
});
self.addEventListener("notificationclick", function(e){
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || "/";
  e.waitUntil(self.clients.matchAll({type: "window", includeUncontrolled: true}).then(function(list){
    for (var i = 0; i < list.length; i++){ if ("focus" in list[i]) return list[i].focus(); }
    return self.clients.openWindow(url);
  }));
});
// 브라우저가 구독을 스스로 바꾸면(만료 등) 새 구독을 바로 서버에 알려 줌. 그러지 않으면 그 뒤로 알림이 끊김
self.addEventListener("pushsubscriptionchange", function(e){
  var old = e.oldSubscription;
  e.waitUntil((e.newSubscription ? Promise.resolve(e.newSubscription) : fetch("/api/push/key").then(function(r){ return r.json(); }).then(function(k){
    return self.registration.pushManager.subscribe({userVisibleOnly: true, applicationServerKey: b64u(k.key)});
  })).then(function(s){
    var body = s.toJSON();
    body.fresh = 1;
    if (old && old.endpoint && old.endpoint !== s.endpoint) body.old = old.endpoint;
    return post("/api/push/subscribe", body);
  }).catch(function(){}));
});
"""

ICON_B64 = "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"

# 울곽 퀴즈 알림 페이지 (/quiz/): 울곽 퀴즈에서 동의한 사람이 이 휴대폰을 잇는 곳. __PID__ = 계정 대신 쓰는 번호, __QUIZ__ = 울곽 퀴즈 주소, __MANI__ = 홈 화면 앱 정보
QUIZ_PAGE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>울곽 퀴즈 알림</title>
<link rel="manifest" href="__MANI__">
<link rel="apple-touch-icon" href="/quiz/icon.png">
<link rel="icon" href="/quiz/icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="울곽 퀴즈">
<meta name="theme-color" content="#e9963c">
<meta name="referrer" content="no-referrer">
<style>
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
[hidden]{display:none !important}
html,body{margin:0; background:#fff; color:#222}
body{font-family:"Noto Sans KR","Malgun Gothic","Apple SD Gothic Neo",-apple-system,sans-serif; font-size:16px; line-height:1.55; word-break:keep-all}
button{font:inherit; cursor:pointer}
.wrap{max-width:560px; margin:0 auto; padding:0 16px}
.top{background:#e9963c; padding:calc(env(safe-area-inset-top) + 14px) 0 12px}
.top .wrap{display:flex; align-items:center; gap:10px}
.top img{width:46px; height:46px; border-radius:50%; background:#eaf1ff; image-rendering:pixelated}
.top b{display:block; font-size:22px; font-weight:800; letter-spacing:-.03em; color:#2a221b}
.top small{display:block; font-size:10.5px; letter-spacing:.06em; color:#7a5a36; font-weight:700; margin-top:-2px}
.bar{background:#6a5f53; color:#fff; font-size:14.5px; font-weight:700}
.bar .wrap{padding-top:10px; padding-bottom:10px}
h1{font-size:20px; margin:20px 0 6px; letter-spacing:-.02em}
.when{list-style:none; margin:12px 0 6px; padding:0; border-top:2px solid #2b2520}
.when li{display:flex; gap:12px; padding:10px 2px; border-bottom:1px solid #ddd; font-size:15.5px}
.when b{flex:none; width:104px; font-weight:800}
.mut{color:#666; font-size:14px; margin:6px 0 0}
.box{margin:18px 0 0; padding:16px; background:#f6f3ef; border:1px solid #e2dbd2}
.box p{margin:0 0 4px; font-size:15.5px}
.box p.ok{font-weight:800; color:#1f7a44}
.box p.warn{font-weight:700; color:#a33}
.btn{display:block; width:100%; margin:10px 0 0; padding:12px; background:#2b2520; color:#fff; border:1px solid #2b2520; font-size:16px; font-weight:800}
.btn.sub{background:#fff; color:#333; border-color:#4a4138}
.btn:disabled{opacity:.5; cursor:default}
ol{margin:8px 0 0; padding-left:20px; line-height:1.75; font-size:15px}
.go{display:block; margin:18px 0 0; padding:13px; text-align:center; background:#e9963c; color:#2a221b; font-weight:800; text-decoration:none}
.note{font-size:13px; color:#777; margin:18px 0 0; line-height:1.7}
footer{padding:18px 16px 28px; font-size:12.5px; color:#777}
</style>
</head>
<body>
<div class="top"><div class="wrap"><img src="/quiz/icon.png" alt=""><span><b>울곽 퀴즈 알림</b><small>ULSAN SCIENCE HIGH SCHOOL</small></span></div></div>
<div class="bar"><div class="wrap">휴대폰으로 울곽 퀴즈 알림 받기</div></div>
<main class="wrap">
  <h1>듀공이 매일 퀴즈를 알려 드려요 🦉</h1>
  <ul class="when">
    <li><b>아침 7시</b><span>오늘의 퀴즈를 알려 드려요.</span></li>
    <li><b>저녁 6시 30분</b><span>아직 안 했으면 한 번 더.</span></li>
    <li><b>밤 11시</b><span>그래도 안 했으면 마지막으로.</span></li>
  </ul>
  <p class="mut">레슨(복습 포함)을 하나라도 끝내면 그날 남은 알림은 오지 않아요.</p>
  <div class="box" aria-live="polite">
    <p id="msg">알림을 준비하는 중…</p>
    <ol id="steps" hidden></ol>
    <button class="btn" id="on" hidden>이 휴대폰에서 알림 받기</button>
    <button class="btn" id="ext" hidden></button>
    <button class="btn sub" id="test" hidden>시험 알림 보내기</button>
    <button class="btn sub" id="off" hidden>이 휴대폰에서는 그만 받기</button>
  </div>
  <a class="go" href="__QUIZ__" target="_blank" rel="noopener noreferrer">울곽 퀴즈 하러 가기 ›</a>
  <p class="note">이 기기의 알림 주소와, 계정 대신 쓰는 무작위 번호만 학교 앱 서버에 저장해요. 이름·학번·메일 주소는 받지 않아요.<br>알림이 오려면 울곽 퀴즈의 '내 기록 → 휴대폰 알림'이 켜져 있어야 해요. 모든 기기에서 끄려면 거기서 끄고, 이 휴대폰만 끄려면 위의 '이 휴대폰에서는 그만 받기'를 누르세요.</p>
</main>
<footer>학생들이 편하게 쓰도록 만든 안내 페이지이며, 학교 공식 홈페이지가 아닙니다.</footer>
<script>
(function(){
  // 울곽 퀴즈(게시판)에서 동의를 받은 뒤 열리는 페이지. 주소의 p = 계정 대신 쓰는 번호. 이 휴대폰의 알림 구독을 그 번호에 이어 둔다.
  // 급식 알림(/sw.js)과는 따로 구독한다(서비스 워커 /quiz/sw.js, 범위 /quiz/). 그래서 한쪽을 꺼도 다른 쪽은 그대로다
  var PID = "__PID__", KEY = "uq-pid", reg = null, pushKey = "";
  try { if (PID) localStorage.setItem(KEY, PID); else PID = localStorage.getItem(KEY) || ""; } catch (e) {}
  function $(id){ return document.getElementById(id); }
  function say(t, cls){ var m = $("msg"); m.textContent = t; m.className = cls || ""; }
  function post(url, body){ return fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)}).then(function(r){ return r.json(); }); }
  function b64u(s){ var p = (s + "===".slice((s.length + 3) % 4)).replace(/-/g, "+").replace(/_/g, "/"), r = atob(p), a = new Uint8Array(r.length); for (var i = 0; i < r.length; i++) a[i] = r.charCodeAt(i); return a; }
  function steps(list){ var ol = $("steps"); ol.textContent = ""; list.forEach(function(t){ var li = document.createElement("li"); li.innerHTML = t; ol.appendChild(li); }); ol.hidden = false; }
  function ui(sub, msg, cls){
    $("on").hidden = !!sub; $("test").hidden = !sub; $("off").hidden = !sub;
    say(msg != null ? msg : sub ? "이 휴대폰으로 울곽 퀴즈 알림이 와요." : "아래 단추를 누르고 알림을 '허용'해 주세요.", cls != null ? cls : sub ? "ok" : "");
  }
  function keep(sub, hello){
    var body = {p: PID, sub: sub.toJSON()};
    if (hello) body.hello = true;
    return post("/api/quiz/subscribe", body);
  }
  var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var inapp = /KAKAOTALK|NAVER\(|Instagram|FBAN|FBAV|Line\/|DaumApps|everytimeApp|; wv\)/i.test(ua);
  var standalone = navigator.standalone === true || (window.matchMedia && matchMedia("(display-mode: standalone)").matches);
  // 울곽 퀴즈 앱 안에서 이미 알림을 켠 사람: 여기서 받던 것은 끈다 (두 번 오지 않게)
  function moved(sub){
    sub.unsubscribe().catch(function(){});
    ["on", "test", "off"].forEach(function(id){ $(id).hidden = true; });
    say("이제 울곽 퀴즈 앱에서 바로 알림을 받아요. 이 페이지에서는 할 일이 없어요.", "ok");
  }
  function start(){
    if (!PID){ say("울곽 퀴즈의 '내 기록 → 휴대폰 알림'에서 '휴대폰 연결하기'를 눌러 이 페이지를 열어 주세요.", "warn"); return; }
    var here = location.host + location.pathname + location.search;
    if (inapp){
      // 카톡·네이버 같은 앱 안의 브라우저는 알림을 못 켜므로, 한 번 눌러서 진짜 브라우저로 넘어가게 함
      var ext = /KAKAOTALK/i.test(ua) ? "kakaotalk://web/openExternal?url=" + encodeURIComponent("https://" + here)
              : ios ? "x-safari-https://" + here
              : "intent://" + here + "#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=" + encodeURIComponent("https://" + here) + ";end";
      say("이 앱 안에서는 알림을 켤 수 없어요. " + (ios ? "사파리" : "크롬") + "에서 열어 주세요.", "warn");
      $("ext").hidden = false; $("ext").textContent = ios ? "사파리로 열기" : "크롬으로 열기";
      $("ext").onclick = function(){ location.href = ext; };
      return;
    }
    if (ios && !standalone){
      say("아이폰은 이 페이지를 홈 화면에 추가해야 알림을 받을 수 있어요. 한 번만 하면 돼요.", "warn");
      steps(["화면 아래(또는 위)의 <b>공유 버튼</b>(네모에서 화살표가 나오는 모양)을 눌러요.", "<b>홈 화면에 추가</b>를 누르고 <b>추가</b>를 눌러요.", "홈 화면에 생긴 <b>울곽 퀴즈</b>를 열고 <b>이 휴대폰에서 알림 받기</b>를 눌러요."]);
      return;
    }
    if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window)){
      say(ios ? "아이폰 소프트웨어를 16.4 이상으로 업데이트하면 알림을 받을 수 있어요." : "이 브라우저에서는 알림을 켤 수 없어요. 크롬이나 삼성 인터넷으로 열어 주세요.", "warn");
      return;
    }
    fetch("/api/push/key").then(function(r){ return r.json(); }).then(function(k){
      if (!k.on){ say("지금은 알림 서버가 준비되지 않았어요. 잠시 뒤 다시 열어 주세요.", "warn"); return; }
      pushKey = k.key;
      return navigator.serviceWorker.register("/quiz/sw.js", {scope: "/quiz/"}).then(function(r){ reg = r; return r.pushManager.getSubscription(); }).then(function(sub){
        // 이미 이어 둔 휴대폰: 서버가 다시 켜졌어도 살아 있도록 다시 알려 준다(번호가 바뀌었으면 새 번호로)
        if (sub) return keep(sub).then(function(r){ if (r && r.moved) return moved(sub); ui(r && r.ok ? sub : null); }, function(){ ui(sub); });
        var blocked = Notification.permission === "denied";
        ui(null, blocked ? "이 사이트의 알림이 차단되어 있어요. 주소창 왼쪽 자물쇠 → 권한 → 알림을 '허용'으로 바꾼 뒤 아래 단추를 눌러 주세요." : null, blocked ? "warn" : "");
      });
    }).catch(function(){ say("알림을 준비하지 못했어요. 새로 고침한 뒤 다시 확인해 주세요.", "warn"); });
  }
  $("on").onclick = function(){
    if (!reg) return;
    var b = $("on"); b.disabled = true;
    Promise.resolve(Notification.requestPermission()).then(function(p){
      if (p !== "granted"){ ui(null, "알림이 허용되지 않았어요. 주소창 왼쪽 자물쇠 → 권한 → 알림을 '허용'으로 바꾼 뒤 다시 눌러 주세요.", "warn"); return; }
      return reg.pushManager.subscribe({userVisibleOnly: true, applicationServerKey: b64u(pushKey)}).then(function(s){
        return keep(s, true).then(function(r){
          if (r && r.moved) return moved(s);
          var ok = !!(r && r.ok);
          ui(ok ? s : null, ok ? "알림을 켰어요! 확인 알림이 곧 도착해요. 내일 아침 7시에 만나요 🦉" : "알림 등록에 실패했어요. 잠시 뒤 다시 눌러 주세요.", ok ? "ok" : "warn");
        });
      });
    }).catch(function(){ ui(null, "알림을 켜지 못했어요. 잠시 뒤 다시 눌러 주세요.", "warn"); }).then(function(){ b.disabled = false; });
  };
  $("test").onclick = function(){
    if (!reg) return;
    var b = $("test"); b.disabled = true;
    reg.pushManager.getSubscription().then(function(sub){
      if (!sub){ ui(null); return; }
      say("시험 알림을 보내는 중…", "");
      return keep(sub).then(function(){ return post("/api/quiz/test", {endpoint: sub.endpoint}); }).then(function(r){
        say(r && r.ok ? "시험 알림을 보냈어요. 몇 초 안에 도착해요." : "시험 알림을 보내지 못했어요. 잠시 뒤 다시 눌러 주세요.", r && r.ok ? "ok" : "warn");
      });
    }).catch(function(){ say("시험 알림을 보내지 못했어요.", "warn"); }).then(function(){ setTimeout(function(){ b.disabled = false; }, 3000); });
  };
  $("off").onclick = function(){
    if (!reg) return;
    reg.pushManager.getSubscription().then(function(sub){
      if (!sub){ ui(null); return; }
      var ep = sub.endpoint;
      return sub.unsubscribe().then(function(){ post("/api/quiz/unsubscribe", {endpoint: ep}).catch(function(){}); ui(null, "이 휴대폰에서는 울곽 퀴즈 알림을 껐어요.", ""); });
    }).catch(function(){ say("알림을 끄지 못했어요. 잠시 뒤 다시 눌러 주세요.", "warn"); });
  };
  start();
})();
</script>
</body>
</html>
"""

# 울곽 퀴즈 알림 전용 서비스 워커 (/quiz/sw.js)
QUIZ_SW = r"""// 울곽 퀴즈 알림 전용 서비스 워커 (범위 /quiz/). 급식 알림(/sw.js)과 따로 구독해서 서로 끄고 켜는 것이 섞이지 않는다
self.addEventListener("install", function(e){ self.skipWaiting(); });
self.addEventListener("activate", function(e){ e.waitUntil(self.clients.claim()); });
self.addEventListener("push", function(e){
  var d = {};
  try { d = e.data.json(); } catch (x) {}
  // tag 가 같은 알림은 새것이 앞의 것을 바꿔 놓는다(아침 알림이 남아 있으면 저녁 알림으로 바뀜). renotify 로 바뀔 때도 다시 울린다
  e.waitUntil(self.registration.showNotification(d.title || "울곽 퀴즈", {
    body: d.body || "", icon: d.icon || "/quiz/icon.png", image: d.image || undefined, badge: "/icon.png?v=2", tag: d.tag || "uq", renotify: true,
    data: {url: d.url || "/quiz/"}
  }));
});
self.addEventListener("notificationclick", function(e){
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || "/quiz/";
  e.waitUntil(self.clients.openWindow(url));
});
"""

# 울곽 퀴즈 알림 아이콘 (게시판의 듀공 그림, 192×192)
QUIZ_ICON_B64 = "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"
