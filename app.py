# -*- coding: utf-8 -*-
"""
울산과학고등학교 앱 + 카카오톡 챗봇 서버 (Vercel 용 · 라즈베리파이 필요 없음)

하는 일
  급식(조식·중식·석식), 학사일정 → 나이스(NEIS)에서 자동으로 가져옴
  행사, 동아리, 홍보, 링크(기상곡 신청, 실험실 신청, 학교 위치알리미) · 링크 모음(나이스 학부모서비스 등), 학교 기사 → 아래 설정에 적은 내용으로 안내
  휴대폰 알림(웹 푸시): 급식 알림(아침 7시·점심 11시·저녁 5시 가운데 기기마다 고른 끼니만. 로그인 없이 누구나),
                      울곽 퀴즈 알림(게시판의 울곽 퀴즈에서 동의한 사람, /quiz/ 페이지에서 휴대폰을 이음)

올리는 곳:  GitHub 저장소에 app.py, page.py, requirements.txt 를 올리고 Render 또는 Vercel 에 연결
           Render: Build Command = pip install -r requirements.txt / Start Command = python app.py
           Vercel: vercel.json 도 같이 올리고 Import 만 하면 됨
앱·사이트:  https://(서버 주소)   ← 들어가면 지금 시간에 맞는 급식, 학사일정, 바로가기가 나옴
챗봇 확인:  https://(서버 주소)/test?q=내일 급식
카카오 스킬 URL:  https://(서버 주소)/skill

질문을 알아듣는 순서
  1. 학생이 보낸 말에 들어 있는 낱말(급식, 동아리, 기상곡 …)
  2. 낱말로 모르면, 카카오 챗봇 관리자센터에서 그 말이 걸린 블록 이름(BLOCKS 참고)
  3. 둘 다 모르면 첫 화면

바꿔야 할 곳은 "설정" 부분(1~6번)뿐. 그 아래는 손대지 않아도 됨.
GitHub 에서 이 파일을 고치고 저장(Commit)하면 1분쯤 뒤 챗봇에 자동으로 반영됨.
"""

import base64
import difflib
import gzip
import hashlib
import json
import os
import sys
import signal
import threading
import re
import time
import unicodedata
import zlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

import requests
from flask import Flask, request, jsonify

try:  # 급식 알림(웹 푸시)에 쓰는 도구. 설치가 안 돼 있으면 알림 기능만 꺼짐
    from cryptography.fernet import Fernet, InvalidToken
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from pywebpush import WebPusher
    from py_vapid import Vapid
    PUSH_LIB = True
except Exception:
    PUSH_LIB = False

from page import PAGE, ICON_B64, SW
try:   # 울곽 퀴즈 알림 페이지. 파이 챗봇처럼 앱 화면 없이 이 파일만 쓰는 곳에서는 없어도 됨
    from page import QUIZ_PAGE, QUIZ_SW, QUIZ_ICON_B64
except ImportError:
    QUIZ_PAGE = QUIZ_SW = QUIZ_ICON_B64 = ""
try:
    from quizart import QUIZ_ART   # 알림 그림(듀공 표정)
except Exception:
    QUIZ_ART = {}
from mapdata import MAP
from campus3d import CAMPUS_PAGE
import caledit

# ======================================================================
# 설정
# ======================================================================

# 1. 학교 정보
SCHOOL_NAME = "울산과학고등학교"
ATPT_CODE = "H10"          # 울산광역시교육청 코드
SCHOOL_CODE = "7480110"    # 나이스 행정표준코드. 비워 두면 학교 이름으로 자동으로 찾음

# 2. 나이스 인증키 (open.neis.go.kr 에서 무료 발급)
#    이 파일은 GitHub 에 올라가므로 인증키를 여기에 직접 적지 말 것.
#    Render 나 Vercel 의 Environment Variables 에 이름 NEIS_KEY 로 넣으면 자동으로 읽음.
#    인증키가 없어도 챗봇은 작동함.
NEIS_KEY = os.environ.get("NEIS_KEY", "").strip()

# 3. 링크 모음
#    keywords 중 하나가 학생 말에 들어 있으면 그 링크 카드가 바로 나감
#    앞에서 3개는 첫 화면 바로가기 버튼에도 나옴
LINKS = [
    {
        "title": "게시판",
        "desc": "동아리 홍보 게시판(포스터 올리기), 자유 게시판, 익명 게시판이에요. 학교 구글 계정(@ushs.hs.kr)으로 로그인해야 열려요. 카톡에서 안 열리면 오른쪽 위 메뉴에서 '다른 브라우저로 열기'를 눌러 보세요.",
        "url": "https://ushs-board.ushs.workers.dev/",
        "button": "게시판 열기",
        "keywords": ["게시판", "자유게시판", "자유 게시판", "홍보 게시판", "포스터", "글쓰기", "익명", "고민"],
    },
    {
        "title": "기상곡 신청",
        "desc": "기상곡을 신청할 수 있어요.",
        "url": "https://onair-three-beta.vercel.app/",
        "by": "제작: On-Air 시관 관리부 1학년 김무성, 김예영",
        "button": "신청하러 가기",
        "keywords": ["기상곡", "기상송", "기상음악", "노래신청", "노래 신청"],
    },
    {
        "title": "화학실·생물실 신청",
        "desc": "화학실과 생물실 사용을 예약해요. 학교 계정으로 로그인해야 해요.",
        "url": "https://ushs-lab.vercel.app/?next=/book",
        "by": "제작 동아리: ACE, LICHEM, AiBE, LAYOUT",
        "button": "예약하러 가기",
        "keywords": ["화학실", "생물실", "실험실", "실험실 신청", "실험실 예약"],
    },
    {
        "title": "교직원 위치 찾기",
        "desc": "선생님 이름을 넣으면 계신 곳의 위치와 실 번호를 캠퍼스 조감도에서 보여 줘요.",
        "url": "https://bejewelled-lokum-e67e6a.netlify.app/",
        "button": "찾으러 가기",
        "keywords": ["교직원 찾기", "교직원 위치", "선생님 위치", "선생님 찾기", "쌤 위치", "쌤 찾기", "교사 위치"],
    },
    {
        "title": "교무실별 교직원 검색",
        "desc": "실 번호(예: A104)를 넣으면 그 교무실의 위치와 계신 선생님을 보여 줘요.",
        "url": "https://incomparable-nougat-d0f748.netlify.app/",
        "button": "검색하러 가기",
        "keywords": ["교무실별", "교무실 검색", "교무실 선생님", "호실 검색", "실번호", "실 번호", "공간 검색"],
    },
    {
        "title": "학교 위치알리미",
        "desc": "학교 구글 계정(@ushs.hs.kr)으로 로그인해야 열려요. 카톡에서 안 열리면 오른쪽 위 메뉴에서 '다른 브라우저로 열기'를 눌러 보세요.",
        "url": "https://script.google.com/a/macros/ushs.hs.kr/s/AKfycbwBclQ5njll0mmySd74avm2zbHOMqZ4dqKfgveHE897OXVTXLfr7MhkPxKNPkxLkRJSbw/exec",
        "button": "열기",
        "by": "제작: 이병석 선생님",
        "keywords": ["위치알리미", "위치 알리미", "학교 위치", "위치"],
    },
]

# 3-0. 게시판에서 고치는 바로가기
#    게시판의 "관리 → 바로가기 링크"에서 마스터가 고친 목록을 게시판 서버(/links.json)가 내어 주고,
#    서버는 2분마다 그것을 읽어서 위 LINKS 대신 씀 (앱의 바로가기와 챗봇 둘 다).
#    읽지 못하면 위 LINKS 를 그대로 씀. "" 로 비워 두면 이 기능이 꺼지고 늘 위 LINKS 를 씀.
LINKS_FROM = "https://ushs-board.ushs.workers.dev/links.json"
LINKS_TTL = 120            # 목록을 다시 읽는 간격(초)

# 3-1. 링크 모음 (앱 맨 아래 "링크 모음"과 챗봇 "링크 모음"에 나옴)
#    group 이 같은 것끼리 묶여 나옴. 한 줄 추가하면 바로 늘어남. "학교 홈페이지"는 나이스에서 자동으로 찾아 넣음
#    sub 를 적으면 그 묶음 안에서 다시 작은 갈래(과목, 기능)로 나뉨. 갈래마다 앞쪽 몇 개만 먼저 보이고
#    나머지는 "더 알아보기"를 눌러야 나오므로, 많이 쓰는 것을 앞에 둘 것
#    "우리 학교 앱" 은 챗봇에서 "학교 앱"이라고 하면 카드로 나오고, keywords 가 학생 말에 들어 있으면 그 앱 카드가 바로 나감
#    (여러 앱의 낱말이 함께 들어 있으면 가장 긴 낱말을 따름. 카드 여러 장으로 나갈 때 desc 는 128자까지만 보임)
APPS_GROUP = "우리 학교 앱"
MORE_LINKS = [
    {"group": APPS_GROUP, "title": "울곽 퀴즈", "url": "https://ushs-board.ushs.workers.dev/quiz", "button": "퀴즈 풀기",
     "desc": "원소 기호, 분자, 파이썬 같은 것을 짧은 문제로 익히는 앱이에요. 휴대폰에 설치할 수 있어요. 학교 구글 계정으로 로그인해요.",
     "keywords": ["퀴즈", "듀공", "원소기호"]},
    {"group": APPS_GROUP, "title": "울곽 주식 체험", "url": "https://ushs-board.ushs.workers.dev/?app=stock", "button": "주식 체험하기",
     "desc": "가상의 돈으로 주식과 은행을 연습하는 모의 투자 앱이에요. 진짜 돈은 쓰지 않아요. 학교 구글 계정으로 로그인해요.",
     "keywords": ["주식", "모의투자", "투자", "은행", "증권", "코스피"]},
    {"group": APPS_GROUP, "title": "울곽 코드", "url": "https://ushs-code.web.app/", "button": "코드 풀기",
     "desc": "파이썬 문제를 풀면 바로 채점하고 해설을 보여 주는 사이트예요. 연습장도 있어요. 학교 구글 계정으로 로그인해요.",
     "keywords": ["울곽코드", "파이썬", "코딩", "채점", "프로그래밍", "python"]},
    {"group": APPS_GROUP, "title": "3D 농장", "url": "https://ushs-board.ushs.workers.dev/board", "button": "게시판 열기",
     "desc": "낚시와 곤충 잡기, 꾸미기를 하는 3D 농장이에요. 게시판에 로그인한 뒤 메뉴에서 '내 농장'을 누르면 들어가요.",
     "keywords": ["농장", "3d농장", "낚시"]},
    {"group": APPS_GROUP, "title": "게시판 게임", "url": "https://ushs-board.ushs.workers.dev/board", "button": "게시판 열기",
     "desc": "게시판 안에서 하는 여러 가지 게임이에요. 게시판에 로그인한 뒤 메뉴에서 '게임'을 눌러 주세요.",
     "keywords": ["게임", "심심"]},
    {"group": APPS_GROUP, "title": "3D 학교", "url": "https://ushs-student.onrender.com/3d", "button": "3D로 보기",
     "desc": "우리 학교를 3D로 둘러보는 화면이에요. 건물을 누르면 그 안의 교실이 나와요. 로그인은 필요 없어요.",
     "keywords": ["3d", "3디", "삼디", "입체"]},
    {"group": "AI", "sub": "대화·질문", "title": "베이즈 AI (BAZE)", "url": "https://baze.co/"},
    {"group": "AI", "sub": "대화·질문", "title": "ChatGPT", "url": "https://chatgpt.com"},
    {"group": "AI", "sub": "대화·질문", "title": "Claude", "url": "https://claude.ai"},
    {"group": "AI", "sub": "대화·질문", "title": "Gemini", "url": "https://gemini.google.com"},
    {"group": "AI", "sub": "대화·질문", "title": "Copilot", "url": "https://copilot.microsoft.com"},
    {"group": "AI", "sub": "대화·질문", "title": "뤼튼", "url": "https://wrtn.ai"},
    {"group": "AI", "sub": "대화·질문", "title": "Grok", "url": "https://grok.com"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "Perplexity", "url": "https://www.perplexity.ai"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "Consensus", "url": "https://consensus.app"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "Elicit", "url": "https://elicit.com"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "SciSpace", "url": "https://scispace.com"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "라이너", "url": "https://getliner.com"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "Connected Papers", "url": "https://www.connectedpapers.com"},
    {"group": "AI", "sub": "검색·논문 조사", "title": "Research Rabbit", "url": "https://www.researchrabbit.ai"},
    {"group": "AI", "sub": "자료 정리·요약", "title": "NotebookLM", "url": "https://notebooklm.google.com"},
    {"group": "AI", "sub": "자료 정리·요약", "title": "릴리스 AI", "url": "https://lilys.ai"},
    {"group": "AI", "sub": "자료 정리·요약", "title": "ChatPDF", "url": "https://www.chatpdf.com"},
    {"group": "AI", "sub": "자료 정리·요약", "title": "클로바노트", "url": "https://clovanote.naver.com"},
    {"group": "AI", "sub": "번역·영어 글쓰기", "title": "DeepL 번역", "url": "https://www.deepl.com"},
    {"group": "AI", "sub": "번역·영어 글쓰기", "title": "파파고", "url": "https://papago.naver.com"},
    {"group": "AI", "sub": "번역·영어 글쓰기", "title": "DeepL Write", "url": "https://www.deepl.com/write"},
    {"group": "AI", "sub": "번역·영어 글쓰기", "title": "Grammarly", "url": "https://www.grammarly.com"},
    {"group": "AI", "sub": "번역·영어 글쓰기", "title": "QuillBot", "url": "https://quillbot.com"},
    {"group": "AI", "sub": "코딩", "title": "GitHub Copilot", "url": "https://github.com/features/copilot"},
    {"group": "AI", "sub": "코딩", "title": "Google AI Studio", "url": "https://aistudio.google.com"},
    {"group": "AI", "sub": "코딩", "title": "Cursor", "url": "https://cursor.com"},
    {"group": "AI", "sub": "코딩", "title": "Replit", "url": "https://replit.com"},
    {"group": "AI", "sub": "수학·공부", "title": "콴다", "url": "https://qanda.ai"},
    {"group": "AI", "sub": "수학·공부", "title": "Symbolab", "url": "https://www.symbolab.com"},
    {"group": "AI", "sub": "수학·공부", "title": "Khanmigo", "url": "https://www.khanmigo.ai"},
    {"group": "AI", "sub": "발표·디자인", "title": "Gamma", "url": "https://gamma.app"},
    {"group": "AI", "sub": "발표·디자인", "title": "Canva", "url": "https://www.canva.com"},
    {"group": "AI", "sub": "발표·디자인", "title": "미리캔버스", "url": "https://www.miricanvas.com"},
    {"group": "AI", "sub": "발표·디자인", "title": "Napkin AI", "url": "https://www.napkin.ai"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "Adobe Firefly", "url": "https://firefly.adobe.com"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "Midjourney", "url": "https://www.midjourney.com"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "Runway", "url": "https://runwayml.com"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "Vrew", "url": "https://vrew.ai"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "Suno", "url": "https://suno.com"},
    {"group": "AI", "sub": "이미지·영상·음성", "title": "ElevenLabs", "url": "https://elevenlabs.io"},
    {"group": "학교·행정", "title": "나이스 학부모서비스", "url": "https://parents.neis.go.kr",
     "desc": "현장체험학습 신청서 등 각종 신청과 조회를 할 수 있어요.",
     "keywords": ["학부모서비스", "학부모 서비스", "현장체험", "체험학습", "신청서", "나이스"]},
    {"group": "학교·행정", "title": "나이스플러스", "url": "https://www.neisplus.kr"},
    {"group": "학교·행정", "title": "나이스 대국민서비스", "url": "https://www.neis.go.kr"},
    {"group": "학교·행정", "title": "울산광역시교육청", "url": "https://www.use.go.kr"},
    {"group": "학교·행정", "title": "학교알리미", "url": "https://www.schoolinfo.go.kr"},
    {"group": "학교·행정", "title": "정부24", "url": "https://www.gov.kr"},
    {"group": "입시·학습", "title": "대입정보포털 어디가", "url": "https://www.adiga.kr"},
    {"group": "입시·학습", "title": "KAIST 입학", "url": "https://admission.kaist.ac.kr", "keywords": ["카이스트"]},
    {"group": "입시·학습", "title": "UNIST", "url": "https://www.unist.ac.kr", "keywords": ["유니스트"]},
    {"group": "입시·학습", "title": "POSTECH", "url": "https://www.postech.ac.kr", "keywords": ["포스텍", "포항공대"]},
    {"group": "입시·학습", "title": "서울대 입학", "url": "https://admission.snu.ac.kr"},
    {"group": "입시·학습", "title": "EBSi", "url": "https://www.ebsi.co.kr"},
    {"group": "탐구·연구", "sub": "물리", "title": "arXiv", "url": "https://arxiv.org"},
    {"group": "탐구·연구", "sub": "물리", "title": "HyperPhysics", "url": "http://hyperphysics.phy-astr.gsu.edu/hbase/hframe.html"},
    {"group": "탐구·연구", "sub": "물리", "title": "NIST 물리 상수", "url": "https://physics.nist.gov/cuu/Constants/"},
    {"group": "탐구·연구", "sub": "물리", "title": "파인만 물리학 강의", "url": "https://www.feynmanlectures.caltech.edu"},
    {"group": "탐구·연구", "sub": "물리", "title": "Falstad 회로 시뮬레이터", "url": "https://www.falstad.com/circuit/"},
    {"group": "탐구·연구", "sub": "물리", "title": "NASA ADS 논문 검색", "url": "https://ui.adsabs.harvard.edu"},
    {"group": "탐구·연구", "sub": "물리", "title": "APS Physics", "url": "https://physics.aps.org"},
    {"group": "탐구·연구", "sub": "물리", "title": "한국물리학회", "url": "https://www.kps.or.kr"},
    {"group": "탐구·연구", "sub": "화학", "title": "PubChem", "url": "https://pubchem.ncbi.nlm.nih.gov"},
    {"group": "탐구·연구", "sub": "화학", "title": "Ptable 주기율표", "url": "https://ptable.com"},
    {"group": "탐구·연구", "sub": "화학", "title": "NIST 화학 WebBook", "url": "https://webbook.nist.gov/chemistry/"},
    {"group": "탐구·연구", "sub": "화학", "title": "MSDS 검색 (안전보건공단)", "url": "https://msds.kosha.or.kr"},
    {"group": "탐구·연구", "sub": "화학", "title": "ChemSpider", "url": "https://www.chemspider.com"},
    {"group": "탐구·연구", "sub": "화학", "title": "MolView 분자 모형", "url": "https://molview.org"},
    {"group": "탐구·연구", "sub": "화학", "title": "대한화학회", "url": "https://www.kcsnet.or.kr"},
    {"group": "탐구·연구", "sub": "생물", "title": "NCBI", "url": "https://www.ncbi.nlm.nih.gov"},
    {"group": "탐구·연구", "sub": "생물", "title": "PubMed", "url": "https://pubmed.ncbi.nlm.nih.gov"},
    {"group": "탐구·연구", "sub": "생물", "title": "BLAST", "url": "https://blast.ncbi.nlm.nih.gov/Blast.cgi"},
    {"group": "탐구·연구", "sub": "생물", "title": "UniProt", "url": "https://www.uniprot.org"},
    {"group": "탐구·연구", "sub": "생물", "title": "RCSB PDB 단백질 구조", "url": "https://www.rcsb.org"},
    {"group": "탐구·연구", "sub": "생물", "title": "Ensembl", "url": "https://www.ensembl.org"},
    {"group": "탐구·연구", "sub": "생물", "title": "bioRxiv", "url": "https://www.biorxiv.org"},
    {"group": "탐구·연구", "sub": "생물", "title": "국가생물종지식정보시스템", "url": "https://www.nature.go.kr"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "기상자료개방포털", "url": "https://data.kma.go.kr"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "천문우주지식정보", "url": "https://astro.kasi.re.kr"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "USGS 지진 정보", "url": "https://earthquake.usgs.gov"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "NASA Worldview 위성 영상", "url": "https://worldview.earthdata.nasa.gov"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "earth 바람·해류 지도", "url": "https://earth.nullschool.net"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "Stellarium 웹 별자리", "url": "https://stellarium-web.org"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "바다누리 해양정보", "url": "https://www.khoa.go.kr/oceangrid/"},
    {"group": "탐구·연구", "sub": "지구과학", "title": "SDSS SkyServer", "url": "https://skyserver.sdss.org"},
    {"group": "탐구·연구", "sub": "수학", "title": "OEIS 수열 사전", "url": "https://oeis.org"},
    {"group": "탐구·연구", "sub": "수학", "title": "MathWorld 수학 사전", "url": "https://mathworld.wolfram.com"},
    {"group": "탐구·연구", "sub": "수학", "title": "arXiv 수학", "url": "https://arxiv.org/archive/math"},
    {"group": "탐구·연구", "sub": "수학", "title": "3Blue1Brown", "url": "https://www.3blue1brown.com"},
    {"group": "탐구·연구", "sub": "수학", "title": "Art of Problem Solving", "url": "https://artofproblemsolving.com"},
    {"group": "탐구·연구", "sub": "수학", "title": "Project Euler", "url": "https://projecteuler.net"},
    {"group": "탐구·연구", "sub": "수학", "title": "대한수학회", "url": "https://www.kms.or.kr"},
    {"group": "탐구·연구", "sub": "정보", "title": "GitHub", "url": "https://github.com"},
    {"group": "탐구·연구", "sub": "정보", "title": "Google Colab", "url": "https://colab.research.google.com"},
    {"group": "탐구·연구", "sub": "정보", "title": "Kaggle", "url": "https://www.kaggle.com"},
    {"group": "탐구·연구", "sub": "정보", "title": "Hugging Face", "url": "https://huggingface.co"},
    {"group": "탐구·연구", "sub": "정보", "title": "solved.ac", "url": "https://solved.ac"},
    {"group": "탐구·연구", "sub": "정보", "title": "Codeforces", "url": "https://codeforces.com"},
    {"group": "탐구·연구", "sub": "정보", "title": "프로그래머스", "url": "https://programmers.co.kr"},
    {"group": "탐구·연구", "sub": "정보", "title": "파이썬 문서", "url": "https://docs.python.org/ko/3/"},
    {"group": "탐구·연구", "sub": "정보", "title": "MDN 웹 문서", "url": "https://developer.mozilla.org/ko/"},
    {"group": "탐구·연구", "sub": "정보", "title": "한국정보올림피아드", "url": "https://koi.or.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "RISS 학술연구정보", "url": "https://www.riss.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "구글 학술검색", "url": "https://scholar.google.com"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "ScienceON", "url": "https://scienceon.kisti.re.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "DBpia", "url": "https://www.dbpia.co.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "KCI 한국학술지인용색인", "url": "https://www.kci.go.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "Semantic Scholar", "url": "https://www.semanticscholar.org"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "KOSIS 국가통계", "url": "https://kosis.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "공공데이터포털", "url": "https://www.data.go.kr"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "Our World in Data", "url": "https://ourworldindata.org"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "Overleaf (LaTeX)", "url": "https://www.overleaf.com"},
    {"group": "탐구·연구", "sub": "기타 (논문·통계·글쓰기)", "title": "Zotero 참고문헌 관리", "url": "https://www.zotero.org"},
    {"group": "영어", "title": "북크리에이터", "url": "https://app.bookcreator.com"},
    {"group": "영어", "title": "Question Lab", "url": "https://script.google.com/a/macros/ushs.hs.kr/s/AKfycbyfR2ayRgzAj9_mDfPeIbhlGeFllizeezZZsnaeSOsPo68M9MHXRQ9UdCloOwjqksMm/exec"},
    {"group": "도구", "title": "Desmos 그래프", "url": "https://www.desmos.com/calculator"},
    {"group": "도구", "title": "GeoGebra", "url": "https://www.geogebra.org"},
    {"group": "도구", "title": "WolframAlpha", "url": "https://www.wolframalpha.com"},
    {"group": "도구", "title": "PhET 시뮬레이션", "url": "https://phet.colorado.edu/ko/"},
    {"group": "도구", "title": "백준", "url": "https://www.acmicpc.net"},
    {"group": "도구", "title": "기상청 날씨누리", "url": "https://www.weather.go.kr", "keywords": ["날씨", "기온", "미세먼지"]},
]

# 3-3. AI 커넥터 (Claude·ChatGPT 같은 AI에 연결해서 쓰는 도구. 주소를 눌러 들어가는 사이트가 아니라, AI 설정에 붙여 넣는 주소)
CONNECTORS = [
    {
        "title": "울곽 시약 검색",
        "desc": "학교에 있는 시약의 위치, 시약장별 목록, MSDS를 AI에게 물어볼 수 있어요.",
        "url": "https://ushs-lab-mcp.vercel.app/mcp",
        "by": "MCP 배포: 하성준, 박승준",
        "how": [
            "Claude: 왼쪽 아래 프로필 → 설정 → 커넥터 → + 버튼 → 사용자 지정 커넥터 추가 → 이름을 적고 주소 칸에 위 주소를 붙여 넣기",
            "ChatGPT(유료 계정): 설정 → 앱 및 커넥터 → 고급 설정에서 개발자 모드 켜기 → 만들기 → 위 주소 붙여 넣고 인증은 '없음'",
        ],
        "examples": ["질산은, 아세트산 어디 있어?", "자료실-8에 뭐가 들어 있어?", "벤젠 MSDS 보여줘. 보호구 뭐 써야 해?"],
        "note": "MSDS는 참고 자료예요. 용기 라벨의 CAS번호가 화면의 번호와 같은지 꼭 대조하세요. AI 답변은 틀릴 수 있고 목록에 빠진 시약이 있을 수 있어요.",
    },
]

# 3-4. 학교 지도 제작자, 급식 알림 시각
MAP_BY = "지도 제작: ADEUS"
#      앱에서 기기마다 이 가운데 받을 끼니를 고름(예: 선생님은 점심만, 3학년 2학기는 아침·점심만). 고른 적이 없는 기기는 모두 받음
PUSH_SLOTS = [  # (급식 코드, 이름, 알림 보내기 시작 시각, 이 시각이 지나면 그 끼니 알림은 안 보냄)
    ("1", "아침", 7.0, 7.75),
    ("2", "점심", 11.0, 12.0),
    ("3", "저녁", 17.0, 17.75),
]
# 알림 구독 묶음(암호화됨)이 보관되는 곳. 서버가 켜질 때 여기서 스스로 복구함 (저장소 이름이 바뀌면 같이 바꿀 것)
PUSH_BACKUP_URL = "https://raw.githubusercontent.com/jaehuk091029-dot/ushs-student/push-data/subs.txt"

# 3-5. 울곽 퀴즈 알림 (게시판의 울곽 퀴즈에서 '휴대폰 알림'에 동의한 사람의 휴대폰에 보냄)
#      언제·누구에게 보낼지는 게시판(Apps Script 의 quizPushTick)이 정해서 /api/quiz/push 로 알려 주고, 이 서버는 보내기만 함.
#      am 아침 7시(그날 아직 안 한 사람), pm 저녁 6시 30분·nt 밤 11시(그때까지도 안 한 사람). 숫자는 (보내기 시작, 이때까지만 받음) 하루의 몇 분째.
#      게시판 Code.gs 의 QUIZ_PUSH_SLOTS 와 맞출 것. 알림 글은 아래 quiz_text() 에서 고침
QUIZ_SLOTS = {"am": (7 * 60, 9 * 60), "pm": (18 * 60 + 30, 20 * 60 + 30), "nt": (23 * 60, 24 * 60)}
BOARD_URL = next((l["url"] for l in LINKS if l.get("title") == "게시판"), "")
QUIZ_URL = BOARD_URL + "quiz"   # 알림을 누르면 열리는 울곽 퀴즈. 설치한 앱의 범위(/quiz)와 같아야 앱으로 열림 ("/?app=quiz" 는 범위 밖이라 크롬으로 열림)

# 3-2. 학교 기사 (구글 뉴스에서 아래 낱말로 검색해 제목에 그 낱말이 들어간 기사만 보여 줌)
NEWS_WORDS = ["울산과학고", "울산과고"]
# 제목에 학교 이름이 통째로 없어도, 한 묶음의 낱말이 모두 들어 있으면 보여 줌
# (예: "울산교육청, 과학고 첨단 실험시설 지역 교사에게 개방" — 울산에는 과학고가 한 곳뿐이라 우리 학교 이야기)
NEWS_ALSO = [["울산", "과학고"]]
NEWS_COUNT = 8             # 보여 줄 기사 수

# 4. 동아리
#    category 는 창체 / 학술 / 자율 / 유네스코. 자율 동아리는 sub 로 한 번 더 나눔(예체능 / 학술 / 취미 / 봉사·교류). 10개가 넘으면 챗봇에서는 이름 목록으로 보여 주고, 이름을 보내면 자세히 알려 줌
#    url 은 없으면 "" 로 두기
CLUBS = [
    {"name": "수학탐구(FORMAT)", "category": "창체", "desc": "지도교사: 이영희, 전상균 · 21명", "url": ""},
    {"name": "수학체험(MAGIC)", "category": "창체", "desc": "지도교사: 김다은, 김지혜 · 19명", "url": ""},
    {"name": "물리실험반(EMP)", "category": "창체", "desc": "지도교사: 이승주, 김해일, 김혜경 · 19명", "url": ""},
    {"name": "화학실험(ACE)", "category": "창체", "desc": "지도교사: 김현아, 박성대, 정혜영 · 20명", "url": ""},
    {"name": "생물실험반(AIBE)", "category": "창체", "desc": "지도교사: 송정기, 최선, 이희성 · 21명", "url": ""},
    {"name": "물리탐구반(E.T.F)", "category": "창체", "desc": "지도교사: 염성식 · 9명", "url": ""},
    {"name": "화학생명융합반(CBC)", "category": "창체", "desc": "지도교사: 오덕기, 박미숙 · 14명", "url": ""},
    {"name": "정보과학(lay-out)반", "category": "창체", "desc": "지도교사: 이병석, 박정호 · 14명", "url": ""},
    {"name": "인공지능연구반(ADEUS)", "category": "창체", "desc": "지도교사: 김재원, 황대호 · 15명", "url": ""},
    {"name": "인문독서연구반(PHILOBIBLIO)", "category": "창체", "desc": "지도교사: 진현화 · 9명", "url": ""},
    {"name": "융합탐구반(SIC)", "category": "창체", "desc": "지도교사: 하지현 · 10명", "url": ""},
    {"name": "융합공학탐구반(AERO)", "category": "창체", "desc": "지도교사: 임윤성, 천세은 · 15명", "url": ""},
    {"name": "화학실험(LICHEM)", "category": "창체", "desc": "지도교사: 구선희, 전수미 · 20명", "url": ""},
    {"name": "수학학술(EXPONENTIAL)", "category": "학술", "desc": "지도교사: 오덕기 · 15명", "url": ""},
    {"name": "물리학술(INFINITY)", "category": "학술", "desc": "지도교사: 김해일 · 11명", "url": ""},
    {"name": "화학학술(CHEMICORE)", "category": "학술", "desc": "지도교사: 구선희 · 20명", "url": ""},
    {"name": "생명학술(BSTAR)", "category": "학술", "desc": "지도교사: 최선 · 11명", "url": ""},
    {"name": "정보학술(STUDIO)", "category": "학술", "desc": "지도교사: 이병석 · 16명", "url": ""},
    {"name": "천문학술동아리(LuceVista)", "category": "학술", "desc": "지도교사: 황대호 · 13명", "url": ""},
    {"name": "Ensemble(오케스트라)", "category": "자율", "sub": "예체능", "desc": "지도교사: 권오준 · 21명", "url": ""},
    {"name": "USb(밴드부)", "category": "자율", "sub": "예체능", "desc": "지도교사: 이지선 · 22명", "url": ""},
    {"name": "C-mile(댄스부)", "category": "자율", "sub": "예체능", "desc": "지도교사: 임윤성 · 16명", "url": ""},
    {"name": "P.A.C.(흑인힙합동아리)", "category": "자율", "sub": "예체능", "desc": "지도교사: 이지선 · 26명", "url": ""},
    {"name": "team WOD(헬스부)", "category": "자율", "sub": "예체능", "desc": "지도교사: 박성대 · 6명", "url": ""},
    {"name": "Gradient(수학물리융합반)", "category": "자율", "sub": "학술", "desc": "지도교사: 오덕기 · 21명", "url": ""},
    {"name": "MRC(해부)", "category": "자율", "sub": "학술", "desc": "지도교사: 최선 · 16명", "url": ""},
    {"name": "Packet(해킹)", "category": "자율", "sub": "학술", "desc": "지도교사: 이병석 · 10명", "url": ""},
    {"name": "CORAL(수생학)", "category": "자율", "sub": "학술", "desc": "지도교사: 최선 · 30명", "url": ""},
    {"name": "공학반(The Gear)", "category": "자율", "sub": "학술", "desc": "지도교사: 이승주 · 9명", "url": ""},
    {"name": "창업활동(ADAGIO)", "category": "자율", "sub": "취미", "desc": "지도교사: 전상균 · 24명", "url": ""},
    {"name": "C.O.T.B(체스)", "category": "자율", "sub": "취미", "desc": "지도교사: 최선 · 18명", "url": ""},
    {"name": "아름다운 카페(카페활동)", "category": "자율", "sub": "취미", "desc": "지도교사: 하지현 · 11명", "url": ""},
    {"name": "On-Air(방송반)", "category": "자율", "sub": "취미", "desc": "지도교사: 이병석 · 17명", "url": ""},
    {"name": "더불어 사는 세상(고양이 돌봄)", "category": "자율", "sub": "봉사·교류", "desc": "지도교사: 하지현 · 30명", "url": ""},
    {"name": "국제교류코랩", "category": "자율", "sub": "봉사·교류", "desc": "일본과 국제교류를 하는 동아리 · 지도교사: 이영희 · 27명", "url": ""},
    {"name": "온정나눔동아리", "category": "유네스코", "desc": "도서관에서 초등학생들에게 수업 봉사를 하는 동아리 · 지도교사: 전상균 · 18명", "url": ""},
]

# 5. 홍보 (학생회 공지, 대회 안내, 모집 공고 등)
#    image 는 https 로 시작하는 사진 주소. 모든 항목에 사진이 있으면 사진 카드로 나감
PROMO = [
    {"title": "홍보 제목 예시", "desc": "내용을 짧게", "image": "", "url": "", "button": "자세히 보기"},
]

# 6. 행사 (나이스 학사일정에 없는 학교 자체 행사)
#    date 는 "2026-12-01" 처럼 적기. 지난 행사는 자동으로 빠짐
EVENTS = [
    {"date": "2026-12-01", "title": "행사 이름 예시", "desc": "장소, 시간, 준비물", "url": "", "button": "자세히 보기"},
]

# 6-1. 학기 학사일정표 (학교 복도에 붙는 학기 일정표를 그대로 옮긴 것. 앱의 "학사일정"에 월별 목록과 달력으로 나옴)
#    날짜는 "2026-10-13" 처럼, 여러 날 이어지는 일정은 "2026-11-09~2026-11-10" 처럼 적기
#    맨 뒤 칸은 종류: "휴일"(빨간색) / "시험"(강조) / ""(보통)
#    새 학기가 되면 TERM_TITLE, TERM_MONTHS 와 아래 목록을 새 일정표로 바꾸면 됨.
#    TERM_MONTHS 의 마지막 달이 지나면 앱은 예전처럼 나이스 학사일정(앞으로 30일)을 보여 줌
TERM_TITLE = "2026학년도 2학기"
TERM_MONTHS = ("2026-08", "2027-02")   # 월 버튼으로 보여 줄 첫 달, 마지막 달
TERM = [
    ("2026-07-27~2026-08-07", "여름방학 방과후", ""),
    ("2026-08-17", "광복절 대체공휴일", "휴일"),
    ("2026-08-18", "개학", ""),
    ("2026-08-26", "2027 대입 분석 컨설팅", ""),
    ("2026-08-27~2026-09-04", "상담주간", ""),
    ("2026-08-31~2026-09-11", "상담주간 운영", ""),
    ("2026-08-31", "3분기 전공심화 선택 방과후 시작", ""),
    ("2026-09-02", "과제연구 중간발표", ""),
    ("2026-09-14", "2학기 특기적성 방과후 시작", ""),
    ("2026-09-15", "전국과학전람회", ""),
    ("2026-09-24~2026-09-25", "추석연휴", "휴일"),
    ("2026-09-29", "금요일 수업", ""),
    ("2026-10-02", "3분기 전공심화 선택 방과후 종료", ""),
    ("2026-10-05", "개천절 대체공휴일", "휴일"),
    ("2026-10-09", "한글날", "휴일"),
    ("2026-10-13", "중간고사 1일차", "시험"),
    ("2026-10-14", "중간고사 2일차", "시험"),
    ("2026-10-15", "중간고사 3일차", "시험"),
    ("2026-10-16", "중간고사 4일차", "시험"),
    ("2026-10-26", "4분기 전공심화 선택 방과후 시작", ""),
    ("2026-11-09~2026-11-10", "3학년 AP고사", ""),
    ("2026-11-19", "대학수학능력시험", "시험"),
    ("2026-11-23", "신입생 입학전형", ""),
    ("2026-11-24", "재량휴업일", "휴일"),
    ("2026-11-27", "4분기 전공심화 선택·2학기 특기적성 방과후 종료", ""),
    ("2026-12-07", "신입생 예비소집", ""),
    ("2026-12-08", "1,2학년 기말고사 1일차", "시험"),
    ("2026-12-09", "1,2학년 기말고사 2일차", "시험"),
    ("2026-12-10", "1,2학년 기말고사 3일차", "시험"),
    ("2026-12-11", "1,2학년 기말고사 4일차", "시험"),
    ("2026-12-23", "연구성과공유회", ""),
    ("2026-12-25", "성탄절", "휴일"),
    ("2026-12-29", "빅뱅축제", ""),
    ("2026-12-30", "종업식", ""),
    ("2027-01-01", "새해", "휴일"),
    ("2027-01-04~2027-01-15", "겨울방학 방과후", ""),
    ("2027-02-01", "개학", ""),
    ("2027-02-02", "졸업·진급사정회", ""),
    ("2027-02-03~2027-02-04", "신입생 적응교육", ""),
    ("2027-02-05", "졸업식 및 종업식", ""),
    ("2027-02-08", "설연휴", "휴일"),
    ("2027-02-09", "대체휴일", "휴일"),
]

# 기타
NEXT_DAY_AFTER = 19.5      # 이 시각(19시 30분) 이후에 그냥 "급식"이라고 하면 내일 급식을 보여 줌
BREAKFAST_UNTIL = 8.5      # 앱: 이 시각(8시 30분)까지는 아침 급식을 먼저 보여 줌
LUNCH_UNTIL = 13.5         # 앱: 이 시각(13시 30분)까지는 점심, 그 뒤 NEXT_DAY_AFTER 까지는 저녁, 그 뒤는 내일 아침
APP_SHORT_NAME = "울산과학고"  # 휴대폰 홈 화면에 추가했을 때 아이콘 아래 나오는 이름
APP_URL = "https://ushs-student.onrender.com"   # 앱(사이트) 주소. 챗봇 첫 화면의 '앱 열기' 버튼이 여기로 감
SCHEDULE_DAYS = 30         # 학사일정 기본 조회 기간(일)
NEIS_TIMEOUT = 3           # 나이스 응답 대기(초). 카카오는 5초 안에 답해야 함

# ======================================================================
# 여기부터는 수정하지 않아도 됨
# ======================================================================

try:
    sys.stdout.reconfigure(line_buffering=True)   # print 한 내용이 서버 기록에 바로 보이게 함
except Exception:
    pass

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024   # 보안: 아주 큰 요청으로 서버 메모리를 채우지 못하게 (가장 큰 정상 요청은 구독 보관 묶음)


@app.after_request
def safe_headers(resp):
    # 브라우저 보안 머리말: 다른 사이트가 이 앱을 몰래 틀(iframe)에 넣거나(클릭 가로채기), 파일 종류를 멋대로 짐작하게 하지 못하게 함
    h = resp.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("X-Frame-Options", "SAMEORIGIN")
    h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    h.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
    # 보안(12/7): https 로만 열기(HSTS), 다른 사이트가 틀에 넣기·플러그인·<base> 바꿔치기 막기 (인라인 스크립트는 그대로 둠)
    h.setdefault("Strict-Transport-Security", "max-age=31536000")
    h.setdefault("Content-Security-Policy", "frame-ancestors 'self'; object-src 'none'; base-uri 'self'")
    return resp
app.json.ensure_ascii = False
KST = ZoneInfo("Asia/Seoul")
WEEK = "월화수목금토일"
cache = {}  # 같은 질문은 30분 동안 나이스에 다시 묻지 않음
NEIS_CACHE_MAX = 3000   # 날짜를 하나씩 바꿔 가며 마구 물어 메모리를 채우는 공격(12/7 찾음)을 막는 상한


def cache_trim():
    # 30분 지난 나이스 답부터 버리고, 그래도 많으면 나이스 답을 모두 비움 (바로가기·기사 목록은 남김)
    now = time.time()
    for k in [k for k, v in list(cache.items()) if isinstance(v, tuple) and k not in ("links", "news") and now - v[0] > 1800]:
        cache.pop(k, None)
    if len(cache) > NEIS_CACHE_MAX:
        for k in [k for k in list(cache) if k not in ("links", "news", "links-busy")]:
            cache.pop(k, None)
        sec_note("rate", "나이스 질문 보관함이 %d개를 넘음 (날짜를 바꿔 가며 마구 묻는 공격 의심)" % NEIS_CACHE_MAX)


# ---------- 기본 도구 ----------

def squash(s):
    return re.sub(r"\s+", "", s or "")


def today():
    return datetime.now(KST).date()


NEIS_CACHE_ONLY = threading.local()   # 최적화(12/7): on 이면 neis() 가 보관함(30분)에 있는 답만 쓰고 없으면 LookupError


def neis(service, params, with_school=True):
    q = {"Type": "json", "pIndex": 1, "pSize": 100}
    q.update(params)
    if with_school:
        q["ATPT_OFCDC_SC_CODE"] = ATPT_CODE
        q["SD_SCHUL_CODE"] = school_code()
    if NEIS_KEY:
        q["KEY"] = NEIS_KEY
    key = service + str(sorted(q.items()))
    hit = cache.get(key)
    if not hit and len(cache) > NEIS_CACHE_MAX:
        cache_trim()
    if hit and time.time() - hit[0] < 1800:
        return hit[1]
    if getattr(NEIS_CACHE_ONLY, "on", False):
        raise LookupError("cache-only")   # 첫 화면에 미리 넣을 때(boot_script)는 나이스에 새로 묻지 않음
    if not neis_budget_ok():
        if hit:
            return hit[1]   # 한도를 넘긴 사람에게는 예전 답만
        raise LookupError("neis-budget")
    try:
        r = requests.get("https://open.neis.go.kr/hub/" + service, params=q, timeout=NEIS_TIMEOUT)
        data = r.json()
    except Exception:
        if hit:
            return hit[1]  # 나이스가 느리거나 멈췄으면 전에 받아 둔 내용이라도 보여 줌
        raise
    rows = []
    if service in data and len(data[service]) > 1:
        rows = data[service][1].get("row", [])
    cache[key] = (time.time(), rows)
    return rows


NEIS_BUDGET = {}      # IP → [10분 번호, 나이스에 새로 물은 수]
NEIS_BUDGET_MAX = 80  # 보안(12/16): 한 IP 가 10분에 보관함에 없는 날짜·반을 골라 나이스에 새로 묻게 할 수 있는 수


def neis_budget_ok():
    # 보안(12/16): 날짜·학년·반·주를 하나씩 바꿔 가며 마구 물으면 매번 나이스에 새로 묻게 되어
    # 서버가 느려지고 나이스 인증키 사용량이 쌓인다(키가 막히면 모든 학생의 급식이 안 나옴). 사람(IP)마다 10분에 80번까지만 새로 묻는다.
    # 카카오 챗봇·알림 같은 서버끼리 부르는 주소와 우리 작업 표시가 붙은 요청은 세지 않는다
    try:
        from flask import has_request_context
        if not has_request_context() or (request.path or "").startswith(SEC_SKIP) or sec_self():
            return True
        ip, w = sec_ip(), int(time.time() // 600)
        with SEC_LOCK:
            r = NEIS_BUDGET.get(ip)
            if not r or r[0] != w:
                if len(NEIS_BUDGET) > 5000:
                    NEIS_BUDGET.clear()
                r = NEIS_BUDGET[ip] = [w, 0]
            r[1] += 1
            n = r[1]
        if n == NEIS_BUDGET_MAX + 1:
            sec_note("rate", "10분에 나이스 새 조회를 %d번 넘게 일으킴 (날짜·반을 바꿔 가며 마구 묻기, 인증키 사용량 공격)" % NEIS_BUDGET_MAX)
        return n <= NEIS_BUDGET_MAX
    except Exception:
        return True


def school_code():
    global SCHOOL_CODE
    if not SCHOOL_CODE:
        rows = neis("schoolInfo", {"ATPT_OFCDC_SC_CODE": ATPT_CODE, "SCHUL_NM": SCHOOL_NAME}, with_school=False)
        for r in rows:
            if r.get("SCHUL_NM") == SCHOOL_NAME:
                SCHOOL_CODE = r["SD_SCHUL_CODE"]
                print("[나이스] " + SCHOOL_NAME + " 학교코드 = " + SCHOOL_CODE)
    return SCHOOL_CODE


def md_label(d):
    return f"{d.month}월 {d.day}일({WEEK[d.weekday()]})"


def short_label(ymd):
    d = datetime.strptime(str(ymd)[:8], "%Y%m%d").date()
    return f"{d.month}/{d.day}({WEEK[d.weekday()]})"


# ---------- 카카오 응답 모양 만들기 ----------

def reply(outputs, quick=None):
    return {
        "version": "2.0",
        "template": {"outputs": outputs[:3], "quickReplies": quick if quick is not None else main_quick()},
    }


def simple_text(text):
    return {"simpleText": {"text": str(text)[:1000]}}


def card(title, desc, buttons=None):
    # 카카오 규칙: 카드 한 장은 제목과 설명을 합쳐 400자까지 (여러 장을 옆으로 넘기는 카드는 설명 128자, carousel 에서 줄임)
    title = str(title)[:50]
    c = {"title": title, "description": str(desc or "")[:400 - len(title)]}
    if buttons:
        c["buttons"] = buttons[:3]
    return c


def link_button(label, url):
    return {"action": "webLink", "label": str(label)[:14], "webLinkUrl": url}


def carousel(kind, items):
    items = [dict(c) for c in items[:10]]
    for c in items:
        if len(c.get("description") or "") > 128:
            c["description"] = c["description"][:127] + "…"
    return {"carousel": {"type": kind, "items": items}}


def josa(word, with_final, without):
    # 받침에 맞는 조사 고르기: josa("체육관", "은", "는") → "은". 괄호로 끝나면 괄호 앞 글자를 봄
    last = re.sub(r"\([^()]*\)$", "", word)[-1:]
    if "가" <= last <= "힣":
        return with_final if (ord(last) - ord("가")) % 28 else without
    return with_final if last in "013678LMNRb" else without


def quick(label, text=None):
    return {"label": str(label)[:14], "action": "message", "messageText": text or label}


def read_board_links():
    # 게시판에서 마스터가 고친 바로가기 목록을 게시판 서버에서 읽어 옴 (로그인 없이 볼 수 있는 주소)
    r = requests.get(LINKS_FROM, timeout=2.5)
    r.raise_for_status()
    rows = r.json()
    out, seen = [], set()
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        def get(k, n):
            return " ".join(str(row.get(k) or "").split())[:n]
        title, url = get("title", 40), get("url", 600)
        if not title or title in seen or not re.match(r"https?://\S+$", url):
            continue   # 이름이 없거나 겹치는 줄, http 로 시작하지 않는 주소는 건너뜀
        seen.add(title)
        item = {"title": title, "desc": get("desc", 300), "url": url, "button": get("button", 14) or "열기",
                "keywords": [w.strip() for w in get("keywords", 300).split(",") if w.strip()][:12]}
        if get("by", 80):
            item["by"] = get("by", 80)
        out.append(item)
        if len(out) >= 30:
            break
    if not out:
        raise ValueError("게시판에서 바로가기를 찾지 못함")
    return out


def refresh_links():
    try:
        cache["links"] = (time.time(), read_board_links())
    except Exception as e:
        print("[오류] 바로가기 목록", repr(e))
        old = cache.get("links")
        # 30초 뒤에 다시 읽어 봄. 그동안은 전에 읽어 둔 목록을, 그것도 없으면 위 LINKS 를 씀
        cache["links"] = (time.time() - LINKS_TTL + 30, old[1] if old else None)
    finally:
        cache.pop("links-busy", None)


def live_links():
    links = LINKS
    if LINKS_FROM:
        hit = cache.get("links")
        if not hit:
            if getattr(NEIS_CACHE_ONLY, "on", False):
                raise LookupError("cache-only")   # 첫 화면에 미리 넣을 때는 기다리지 않음 (화면이 /api/info 로 따로 물음)
            refresh_links()   # 서버가 막 켜졌을 때 한 번만 기다림 (길어도 2.5초)
            hit = cache.get("links")
        elif time.time() - hit[0] > LINKS_TTL and not cache.get("links-busy"):
            cache["links-busy"] = True   # 지금은 읽어 둔 목록을 바로 돌려주고, 새 목록은 뒤에서 받아 둠
            threading.Thread(target=refresh_links, daemon=True).start()
        if hit and hit[1]:
            links = hit[1]
    return [l for l in links if l.get("url")]   # 주소가 비어 있는 링크는 숨김


def main_quick():
    labels = ["오늘 급식", "내일 급식", "시간표", "학교 앱", "학사일정", "급식 알림", "동아리"]
    if any(not is_sample(e.get("title", "")) for e in EVENTS):
        labels.append("행사")
    if any(not is_sample(p.get("title", "")) for p in PROMO):
        labels.append("홍보")
    base = [quick(t) for t in labels]
    links = [quick(l["title"]) for l in live_links()[:2]]
    return (base + links)[:9] + [quick("링크 모음")]   # 버튼은 10개까지. 행사·홍보가 늘어도 링크 모음은 남김


def split_text(text, limit=3):
    # 카카오톡은 500자가 넘는 말풍선의 뒷부분을 접으므로, 되도록 500자 안쪽으로 나눔. 빈 줄로 나뉜 덩어리(하루치 급식 등)는 갈라지지 않게 함.
    # 말풍선은 limit 개까지라, 그 안에 다 안 들어가면 말풍선을 조금씩 키움 (한 말풍선은 1000자까지)
    parts = []
    for size in (490, 600, 750, 990):
        parts, cur = [], ""
        for block in text.split("\n\n"):
            pieces = [block] if len(block) <= size else block.split("\n")
            for i, p in enumerate(pieces):
                sep = "\n\n" if i == 0 else "\n"
                if cur and len(cur) + len(sep) + len(p) > size:
                    parts.append(cur)
                    cur = p
                else:
                    cur = cur + sep + p if cur else p
        if cur:
            parts.append(cur)
        if len(parts) <= limit:
            break
    return [simple_text(p) for p in parts[:limit]]


# ---------- 무슨 질문인지 알아내기 ----------

# 카카오 챗봇 관리자센터의 블록 이름 → 할 일
# 블록 이름을 바꿨다면 여기 왼쪽 이름도 똑같이 바꿔 줘야 함
BLOCKS = {
    "웰컴 블록": "home",
    "처음으로": "home",
    "급식": "meal",
    "학사일정": "schedule",
    "시간표": "timetable",
    "행사": "events",
    "동아리": "clubs",
    "홍보": "promo",
    "링크 모음": "links",
    "학교 앱": "apps",
    "우리 학교 앱": "apps",
    "급식 알림": "noti",
    "학교 기사": "news",
    "AI 사이트": "ai",
    "시약 검색": "conn",
    "학교 지도": "map",
    "학교 위치알리미": "link:학교 위치알리미",
    "현장체험학습 신청서": "link:나이스 학부모서비스",
    "나이스 학부모서비스": "link:나이스 학부모서비스",
    "기상곡 신청": "link:기상곡 신청",
    "실험실 신청": "link:화학실·생물실 신청",
    "위치알리미": "link:학교 위치알리미",
}


ASK_PLACE = re.compile(r"어디|위치|몇층|가는길|찾아가")
NOT_PLACE = re.compile(r"알리미|선생|교직원|교사위치|쌤|신청|예약|동아리|사이트|링크")
ASK_SCHOOL_DAY = re.compile(r"학교안?(가[?!]*$|가나|가요|가냐|가야|가는날|쉬)|등교(?!시간)")
ASK_MEAL = re.compile(r"급식|식단|밥|조식|중식|석식|아침|점심|저녁|다음끼니|뭐나와|뭐나오|뭐먹|메뉴뭐|(오늘|내일|모레|요일|\d일)의?메뉴")
ASK_CONTACT = re.compile(r"전화|연락처|팩스|학교주소|학교(에|로)?(가는길|찾아가)")


def find_more(low):
    # 링크 모음에서 학생 말에 검색어(keywords)가 든 링크 찾기 (여럿이면 가장 긴 낱말)
    best, size = "", 0
    for m in MORE_LINKS:
        if not m.get("url"):
            continue
        for w in m.get("keywords", []):
            w = squash(w).lower()
            if w in low and len(w) > size:
                best, size = m["title"], len(w)
    return best


def find_more_title(low):
    # 검색어를 따로 적지 않은 링크도 이름으로 찾기: "KAIST", "백준 링크" (가장 길게 맞는 이름)
    best, size = "", 0
    for m in MORE_LINKS:
        if not m.get("url"):
            continue
        t = m["title"].lower()
        words = [squash(t)] + ([w for w in re.split(r"[ ()]+", t)[:1] if len(w) >= 3])
        for w in words:
            # 영어 이름은 다른 낱말의 일부가 아닐 때만 (예: "earth" 가 "earthquake" 에 걸리지 않게)
            hit = re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low) if re.match(r"[a-z]", w) else w in low
            if hit and len(w) > size:
                best, size = m["title"], len(w)
    return best


def by_words(utter):
    u = squash(utter)
    low = u.lower()
    if re.search(r"알림|알람", u) and "시간표" in u:
        return "noti"
    if re.search(r"시간표|\d교시|수업|([1-9]학년\d{1,2}반)", u):
        return "timetable"
    if ("동아리" in u and "게시판" not in u) or any(low in club_keys(c) for c in CLUBS):
        return "clubs"
    if ASK_SCHOOL_DAY.search(u):
        return "schoolday"
    if ASK_PLACE.search(u) and not NOT_PLACE.search(u) and (find_rooms(low) or "화장실" in u):
        return "place"
    exact = next((m["title"] for m in MORE_LINKS if m.get("url") and squash(m["title"]).lower() == low), "")
    if exact:   # "게시판 게임"처럼 이름을 그대로 말하면 '게시판'보다 먼저
        return "link:" + exact
    for l in live_links():
        words = [l["title"]] + l.get("keywords", [])
        if any(squash(w) in u for w in words):
            return "link:" + l["title"]
    m = find_more(low)
    if m:
        return "link:" + m
    if re.search(r"알림|알람", u):
        return "noti"
    if re.search(r"기사|뉴스|신문|보도", u):
        return "news"
    if re.search(r"시약|커넥터|mcp|msds", u, re.I):
        return "conn"
    if re.search(r"(?<![a-z])ai(?![a-z])|인공지능|gpt|지피티|제미나이|클로드|베이즈", u, re.I) and low not in ROOMS:
        return "ai"
    if ASK_MEAL.search(u):
        return "meal"
    if ASK_CONTACT.search(u):
        return "contact"
    if re.search(r"홈페이지|홈피", u):
        return "homepage"
    if re.search(r"홍보|소식|공지|모집", u):
        return "promo"
    if re.search(r"행사|이벤트", u):
        return "events"
    if re.search(r"학사|일정|휴업", u) or topic_of(u):
        return "schedule"
    if re.search(r"링크|바로가기", u) and not find_more_title(low):
        return "links"
    for name in sorted(ROOMS, key=len, reverse=True):
        if name in low:
            return "room:" + name
    if "화장실" in u or squash(low) in ROOM_ALIAS:
        return "place"
    if any(k in low for c in CLUBS for k in club_keys(c)):
        return "clubs"
    if BUILDING.search(u):
        return "building"
    if re.search(r"지도|약도|몇층|어디", u):
        return "map"
    m = find_more_title(low)
    if m:
        return "link:" + m
    if re.search(r"앱|어플|사이트|설치|울곽|놀거리", u):
        return "apps"
    if re.search(r"고마워|고맙|감사|땡큐|ㄱㅅ|수고", u):
        return "thanks"
    if re.search(r"메뉴|처음|도움|시작|안녕|하이|ㅎㅇ|헬로|뭐할수|뭐해|기능|^(hi|hello)", low):
        return "home"
    return ""


GUESS_WORDS = ["급식", "오늘 급식", "내일 급식", "시간표", "학사일정", "급식 알림", "학교 기사", "동아리", "학교 지도", "링크 모음", "학교 앱",
               "기상곡 신청", "게시판", "화학실·생물실 신청", "교직원 위치 찾기", "위치알리미", "홈페이지", "기말고사", "중간고사", "방학"]


def guess(utter):
    # 오타 짐작: "시간펴" → "시간표". 한글을 자모로 풀어 견주고, 아주 비슷할 때만 알려 줌
    def jamo(s):
        return unicodedata.normalize("NFD", squash(s).lower())
    u = jamo(utter)
    if not 2 <= len(squash(utter)) <= 15:
        return ""
    words = GUESS_WORDS + [m["title"] for m in MORE_LINKS if m["group"] == APPS_GROUP]
    score, word = max((difflib.SequenceMatcher(None, u, jamo(w)).ratio(), w) for w in words)
    return word if score >= 0.8 else ""


def handle(utter, block="", user=""):
    what = by_words(utter) or BLOCKS.get((block or "").strip(), "")
    if what == "timetable":
        return timetable(utter, user)
    if what.startswith("link:"):
        for l in live_links():
            if l["title"] == what[5:]:
                return one_link(l)
        for m in MORE_LINKS:
            if m["title"] == what[5:] and m.get("url"):
                return one_link({"title": m["title"], "desc": m.get("desc") or "[" + m["group"] + "]", "url": m["url"], "button": m.get("button")})
    if what == "apps":
        return apps()
    if what == "place":
        return place(utter)
    if what == "building":
        return building(utter)
    if what == "schoolday":
        return school_day(utter)
    if what == "contact":
        return contact()
    if what == "homepage":
        url = next((m["url"] for m in more_links() if m["title"] == "학교 홈페이지"), "http://www.ushs.hs.kr")
        return one_link({"title": "학교 홈페이지", "desc": SCHOOL_NAME + " 홈페이지예요.", "url": url})
    if what == "thanks":
        return reply([simple_text("도움이 됐다니 기뻐요! 또 궁금한 게 있으면 언제든 물어보세요.")])
    if what == "noti":
        return noti()
    if what == "news":
        return news()
    if what == "conn":
        return connectors()
    if what.startswith("room:"):
        return room(what[5:])
    if what == "map":
        return school_map()
    if what == "ai":
        return ai_links()
    if what == "meal":
        return meal(utter)
    if what == "schedule":
        return schedule(utter)
    if what == "events":
        return events(utter)
    if what == "clubs":
        return clubs(utter)
    if what == "promo":
        return promo()
    if what == "links":
        return all_links()
    return home(unknown=(what != "home"), utter=utter)


# ---------- 급식 ----------

def meal_kind(u):
    if re.search(r"조식|아침", u):
        return "1"
    if re.search(r"중식|점심", u):
        return "2"
    if re.search(r"석식|저녁", u):
        return "3"
    return ""


def parse_day(utter, rollover):
    u = squash(utter)
    t = today()
    m = re.search(r"(?<!\d)(\d{1,2})일(뒤|후)", u)
    if m:
        return t + timedelta(days=int(m.group(1))), None
    if "모레" in u:
        return t + timedelta(days=2), "모레"
    if "내일" in u:
        return t + timedelta(days=1), "내일"
    if "어제" in u:
        return t - timedelta(days=1), "어제"
    if "오늘" in u:
        return t, "오늘"
    m = re.search(r"(\d{1,2})[/.월](\d{1,2})", u)
    if m:
        mon, day = int(m.group(1)), int(m.group(2))
        try:
            d = t.replace(month=mon, day=day)
            if d < t - timedelta(days=180):
                d = d.replace(year=t.year + 1)
            elif d > t + timedelta(days=180):
                d = d.replace(year=t.year - 1)
            return d, None
        except ValueError:
            pass
    m = re.search(r"(?<!\d)(\d{1,2})일(?!\d)", u)
    if m and not re.search(r"\d월", u):   # 달 없이 "28일": 지난 일주일부터 앞으로 한 달 남짓 사이에서 그 날짜를 찾음
        for n in range(-7, 40):
            if (t + timedelta(days=n)).day == int(m.group(1)):
                return t + timedelta(days=n), None
    m = re.search(r"(다음주|담주|이번주)?([월화수목금토일])요일", u)
    if m:
        diff = WEEK.index(m.group(2)) - t.weekday()
        if m.group(1) in ("다음주", "담주"):
            diff += 7
        elif not m.group(1) and diff < 0:
            diff += 7
        return t + timedelta(days=diff), None
    if rollover:
        now = datetime.now(KST)
        if now.hour + now.minute / 60 >= NEXT_DAY_AFTER:
            return t + timedelta(days=1), "내일"
    return t, "오늘"


def menu_items(dish):
    items = []
    for x in re.split(r"<br\s*/?>", dish or ""):
        x = re.sub(r"\s*\([\d.\s]+\)", "", x).replace("*", "").strip()
        if x:
            items.append(x)
    return items


def clean_menu(dish):
    return "\n".join("· " + x for x in menu_items(dish))


MEAL_NAMES = {"1": "아침", "2": "점심", "3": "저녁"}
MEAL_AHEAD = 14   # 그날 급식이 없을 때 며칠 뒤까지 살펴볼지


def meal_rows(start, end):
    # start 부터 end 까지의 급식 [(날짜, 끼니 코드, 나이스 줄)]. 인증키가 없으면 나이스가 5줄만 주므로 첫날 것만 물음
    params = {"MLSV_FROM_YMD": start.strftime("%Y%m%d"), "MLSV_TO_YMD": end.strftime("%Y%m%d")} if NEIS_KEY else {"MLSV_YMD": start.strftime("%Y%m%d")}
    out = []
    for r in neis("mealServiceDietInfo", params):
        try:
            d = datetime.strptime(str(r.get("MLSV_YMD"))[:8], "%Y%m%d").date()
        except ValueError:
            continue
        out.append((d, str(r.get("MMEAL_SC_CODE", "")), r))
    return sorted(out, key=lambda x: x[:2])


def meal_bubbles(rows, head):
    outs = []
    for d, c, r in rows[:3]:
        cal = "\n\n(" + r["CAL_INFO"] + ")" if r.get("CAL_INFO") else ""
        outs.append(simple_text(f"🍚 {head} {r.get('MMEAL_SC_NM', '')}\n\n{clean_menu(r.get('DDISH_NM'))}{cal}"))
    return outs


def meal_week(utter, kind):
    u = squash(utter)
    t = today()
    mon = t - timedelta(days=t.weekday())
    if re.search(r"다음주|담주", u) or t.weekday() >= 5:   # 주말에 "이번 주"는 시간표처럼 다가오는 주
        mon += timedelta(days=7)
    if re.search(r"지난주|저번주", u):
        mon = t - timedelta(days=t.weekday() + 7)
    sun = mon + timedelta(days=6)
    name = " " + MEAL_NAMES[kind] if kind else ""
    head = f"🍚 {mon.month}월 {mon.day}일 ~ {sun.month}월 {sun.day}일{name} 급식"
    days = {}
    for d, c, r in meal_rows(mon, sun):
        if (not kind or c == kind) and mon <= d <= sun:
            days.setdefault(d, []).append((MEAL_NAMES.get(c, "") + ": " if not kind else "") + ", ".join(menu_items(r.get("DDISH_NM"))))
    pre = "다음주 " if re.search(r"다음주|담주", u) else ("지난주 " if re.search(r"지난주|저번주", u) else "이번주 ")
    q = [quick(n, pre + n + " 급식") for c, n in MEAL_NAMES.items() if c != kind]
    q += [quick("다음 주 급식", "다음주" + name + " 급식")] if pre != "다음주 " else [quick("이번 주 급식", "이번주" + name + " 급식")]
    q += [quick("오늘 급식"), quick("내일 급식"), quick("처음으로")]
    if not days:
        return reply([simple_text(head + "\n\n급식 정보가 없어요. 방학·연휴이거나 아직 식단이 올라오지 않았을 수 있어요.")], q)
    return reply(split_text(head + "\n\n" + "\n\n".join(f"[{md_label(d)}]\n" + "\n".join(v) for d, v in sorted(days.items()))), q)


def meal(utter):
    u = squash(utter)
    kind = meal_kind(u)
    if re.search(r"이번주|다음주|담주|지난주|저번주|주간|일주일", u) and not re.search(r"[월화수목금토일]요일", u):
        return meal_week(utter, kind)
    t = today()
    if re.search(r"다음(급식|끼니|밥)|지금급식", u):   # 지금 시각에서 가장 가까운 끼니 하나
        day, code = app_focus()
        rows = [x for x in meal_rows(day, day + timedelta(days=MEAL_AHEAD)) if x[:2] >= (day, code)][:1]
        if rows:
            return reply(meal_bubbles(rows, md_label(rows[0][0])), [quick("오늘 급식"), quick("내일 급식"), quick("이번 주 급식"), quick("처음으로")])
    day, label = parse_day(utter, rollover=not kind)
    rows = [x for x in meal_rows(day, day + timedelta(days=MEAL_AHEAD)) if not kind or x[1] == kind]
    here = [x for x in rows if x[0] == day]
    head = (label + " · " if label else "") + md_label(day)
    prev, nxt = day - timedelta(days=1), day + timedelta(days=1)
    name = MEAL_NAMES.get(kind, "급식")   # "내일 점심"을 보다가 날짜를 넘기면 점심만 이어서 보여 줌
    q = [
        quick(f"◀ {prev.month}/{prev.day}", f"{prev.month}/{prev.day} {name}"),
        quick(f"{nxt.month}/{nxt.day} ▶", f"{nxt.month}/{nxt.day} {name}"),
        quick("오늘 급식"), quick("내일 급식"), quick("이번 주 급식"), quick("처음으로"),
    ]
    if here:
        return reply(meal_bubbles(here, head), q)
    msg = head + " " + name + " 정보가 없어요.\n주말·공휴일이거나 아직 식단이 올라오지 않았을 수 있어요."
    later = [x for x in rows if x[0] > day and x[0] >= t]
    if not later:
        return reply([simple_text(msg)], q)
    # 급식이 없는 날이면 그다음 급식을 이어서 보여 줌 (말풍선은 모두 3개까지라 두 끼까지)
    first = [x for x in later if x[0] == later[0][0]]
    return reply([simple_text(msg + "\n\n그다음 급식은 " + md_label(first[0][0]) + "이에요.")] + meal_bubbles(first[:2], md_label(first[0][0])),
                 [quick(f"{first[0][0].month}/{first[0][0].day} 전체", f"{first[0][0].month}/{first[0][0].day} 급식")] + q)


# ---------- 학사일정 ----------

# 일정 이름으로 묻는 말 → (보여 줄 이름, 학사일정에서 찾을 말). 위에서부터 먼저 맞는 것을 씀
TOPICS = [
    (r"수능", "수능", r"수학능력|수능"),
    (r"중간고사|중간시험", "중간고사", r"중간고사"),
    (r"기말고사|기말시험|기말", "기말고사", r"기말고사"),
    (r"시험|고사", "시험", r"고사|시험|수학능력"),
    (r"개학", "개학", r"개학"),
    (r"방학", "방학", r"방학|종업식|개학"),
    (r"종업식", "종업식", r"종업식"),
    (r"졸업", "졸업식", r"졸업"),
    (r"입학식", "입학식", r"입학식"),
    (r"축제", "축제", r"축제"),
    (r"휴일|쉬는날|노는날|연휴", "쉬는 날", r""),
]


def topic_of(u):
    return next((x for x in TOPICS if re.search(x[0], u)), None)


def sched_items(start, end):
    """start~end 의 일정 [{"s": date, "e": date, "name", "kind"}].
    학기 학사일정표(앱과 같은 것, /cal/edit 에서 고친 것 포함)가 있는 달은 그것을, 없는 달은 나이스 학사일정을 씀"""
    ti = term_info()
    out = []
    if ti and ti["months"][0] <= start.strftime("%Y-%m") <= ti["months"][-1]:
        for x in ti["items"]:
            s, e = datetime.strptime(x["s"], "%Y-%m-%d").date(), datetime.strptime(x["e"], "%Y-%m-%d").date()
            if s <= end and e >= start:
                out.append({"s": s, "e": e, "name": x["name"], "kind": x["kind"]})
        y, m = (int(v) for v in ti["months"][-1].split("-"))
        after = datetime(y + (m == 12), m % 12 + 1, 1).date()
        if end < after:
            return out
        start = after   # 학기표가 끝난 뒤의 날은 나이스에서 이어서 찾음 (2월에 새 학기 일정을 물을 때)
    try:
        rows = neis("SchoolSchedule", {"AA_FROM_YMD": start.strftime("%Y%m%d"), "AA_TO_YMD": end.strftime("%Y%m%d")})
    except Exception:
        if not out:
            raise
        rows = []   # 나이스가 안 되면 학기표에 있는 것만이라도 보여 줌
    seen = set()
    for r in sorted(rows, key=lambda r: r.get("AA_YMD", "")):
        name = (r.get("EVENT_NM") or "").strip()
        key = str(r.get("AA_YMD", ""))[:8] + name
        if not name or "토요휴업일" in name or key in seen:
            continue
        seen.add(key)
        d = datetime.strptime(str(r["AA_YMD"])[:8], "%Y%m%d").date()
        out.append({"s": d, "e": d, "name": name, "kind": "휴일" if r.get("SBTR_DD_SC_NM") in ("공휴일", "휴업일") else ""})
    return out


def sched_line(x):
    when = short_label(x["s"].strftime("%Y%m%d"))
    if x["e"] != x["s"]:
        when += "~" + short_label(x["e"].strftime("%Y%m%d"))
    return when + "  " + x["name"] + ("  (휴일)" if x["kind"] == "휴일" else "")


def on_vacation(day):
    # 종업식 다음 날부터 개학 전날까지면 True. 학기 학사일정표에 적힌 것만 보고 판단함
    last = None
    ti = term_info()
    if not ti or day.strftime("%Y-%m") > ti["months"][-1]:
        return False   # 일정표가 끝난 뒤의 날은 알 수 없음
    for x in ti["items"]:
        if x["s"] <= day.isoformat() and re.search(r"개학|종업식|방학식", x["name"]):
            last = x
    return bool(last and last["s"] < day.isoformat() and "개학" not in last["name"])


def sched_quick():
    t = today()
    return [quick("이번 달 일정", f"{t.month}월 일정"), quick("다음 달 일정", f"{t.month % 12 + 1}월 일정"), quick("이번 주 일정"),
            quick("시험 언제야"), quick("방학 언제야"), quick("행사"), quick("처음으로")]


def when_is(topic):
    # "시험 언제야", "방학 언제야": 앞으로 남은 것만 며칠 남았는지와 함께. 다 지났으면 가장 최근 것을 알려 줌
    t = today()
    _, name, pat = topic
    def pick(items):
        return [x for x in items if (re.search(pat, x["name"]) if pat else x["kind"] == "휴일")]
    ahead = pick(sched_items(t, t + timedelta(days=200)))
    if ahead:
        lines = [sched_line(x) + "  · " + ("진행 중" if x["s"] < t else dday(x["s"])) for x in ahead[:12]]
        return reply([simple_text("📅 다가오는 " + name + " 일정\n\n" + "\n".join(lines))], sched_quick())
    past = pick(sched_items(t - timedelta(days=100), t - timedelta(days=1)))
    text = "📅 지금 올라온 학사일정에는 남은 " + name + " 일정이 없어요."
    if past:
        text += "\n\n가장 최근 일정\n" + "\n".join(sched_line(x) for x in past[-4:])
    return reply([simple_text(text)], sched_quick())


def school_day(utter):
    # "내일 학교 가?"
    day, label = parse_day(utter, rollover=False)
    items = sched_items(day, day)
    off = [x for x in items if x["kind"] == "휴일"]
    if off:
        say = off[0]["name"] + josa(off[0]["name"], "이라", "라") + " 쉬는 날이에요."
    elif day.weekday() >= 5:
        say = "주말이라 수업이 없어요."
    elif on_vacation(day):
        say = "학사일정표를 보면 방학 기간이에요."
    else:
        say = "학사일정표에 쉬는 날로 적혀 있지 않은 평일이에요."
    rest = [sched_line(x) for x in items if x not in off]
    return reply([simple_text((label + " · " if label else "") + md_label(day) + "\n\n" + say + ("\n\n이날 일정\n" + "\n".join(rest) if rest else ""))],
                 [quick("내일 급식"), quick("시간표"), quick("이번 주 일정"), quick("학사일정"), quick("처음으로")])


def schedule(utter, intro=""):
    t = today()
    start, end = t, t + timedelta(days=SCHEDULE_DAYS)
    title = f"앞으로 {SCHEDULE_DAYS}일 학사일정"
    u = squash(utter)
    mon = 0
    m = re.search(r"(\d{1,2})월", u)
    one_day = re.search(r"\d일|오늘|내일|모레|어제|\d/\d|[월화수목금토일]요일", u)
    if m and 1 <= int(m.group(1)) <= 12 and not one_day:
        mon = int(m.group(1))
    elif "다음달" in u or "담달" in u:
        mon = t.month % 12 + 1
    elif "이번달" in u:
        mon = t.month
    if mon:
        # 학년도(3월~다음 해 2월) 기준으로 연도를 정함
        if t.month >= 3:
            year = t.year + 1 if mon <= 2 else t.year
        else:
            year = t.year - 1 if mon >= 3 else t.year
        if (t.year - year) * 12 + t.month - mon > 6:
            year += 1   # 반년 넘게 지난 달이면 다가오는 달로 봄 (12월에 "3월 일정" → 다음 해 3월)
        start = datetime(year, mon, 1).date()
        end = (datetime(year + (mon == 12), mon % 12 + 1, 1) - timedelta(days=1)).date()
        title = f"{year}년 {mon}월 학사일정"
    elif one_day:
        start, label = parse_day(utter, rollover=False)
        end = start
        title = (label + " · " if label else "") + md_label(start) + " 학사일정"
    elif re.search(r"이번주|다음주|담주", u):
        start = t - timedelta(days=t.weekday()) + timedelta(days=7 if re.search(r"다음주|담주", u) else 0)
        end = start + timedelta(days=6)
        title = f"{start.month}월 {start.day}일 ~ {end.month}월 {end.day}일 학사일정"
    elif topic_of(u) and not intro:
        return when_is(topic_of(u))
    lines = [sched_line(x) for x in sched_items(start, end)]
    q = sched_quick()
    pre = intro + "\n\n" if intro else ""
    if not lines:
        return reply([simple_text(pre + "📅 " + title + "\n\n등록된 일정이 없어요." + (" 아직 올라오지 않았을 수 있어요." if start > t else ""))], q)
    return reply(split_text(pre + "📅 " + title + "\n\n" + "\n".join(lines)), q)


# ---------- 시간표 (12/16) ----------
# 나이스 교육정보 개방 포털의 고등학교 시간표(hisTimetable)를 학년·반·주(월~금)별로 가져옴. 급식과 같은 인증키·학교코드를 씀.
# 챗봇에서는 카카오 사용자마다 마지막으로 물은 학년·반을 기억해 두고(사용자 번호는 해시로만), 다음부터 "시간표"만 말해도 그 반을 보여 줌.
# 기억은 급식 알림 구독과 같은 암호화 보관 묶음(push-data)에 함께 담겨 서버가 다시 켜져도 남음.

TT_GRADES = 3                 # 학년 수
TT_CLASSES_DEFAULT = 4        # 나이스에서 반 수를 못 가져올 때 쓰는 학년별 반 수
TT_USERS = {}                 # 카카오 사용자 해시 -> "학년-반"
TT_USERS_MAX = 5000
TT_PAT = re.compile(r"^[1-9]-\d{1,2}$")


def tt_user_key(uid):
    return hashlib.sha256(("tt:" + str(uid)).encode()).hexdigest()[:20] if uid else ""


def school_year(d=None):
    d = d or today()
    return d.year if d.month >= 3 else d.year - 1


def tt_classes():
    # 학년별 반 수 {1: 4, 2: 4, 3: 4}. 나이스 학급정보(classInfo)에서 읽고, 안 되면 기본값
    out = {}
    try:
        for r in neis("classInfo", {"AY": str(school_year()), "pSize": 100}):
            try:
                g, c = int(r.get("GRADE")), int(r.get("CLASS_NM"))
            except (TypeError, ValueError):
                continue
            if 1 <= g <= TT_GRADES and 1 <= c <= 20:
                out[g] = max(out.get(g, 0), c)
    except Exception as e:
        if not getattr(NEIS_CACHE_ONLY, "on", False):
            print("[오류] 학급정보", repr(e))
    return {g: out.get(g) or TT_CLASSES_DEFAULT for g in range(1, TT_GRADES + 1)}


def tt_subject(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s.lstrip("-* ").strip()


def tt_week(grade, cls, day):
    """day 가 든 주(월~금)의 시간표: [{"date": date, "periods": {교시: 과목}}] (5일). 나이스 오류면 예외"""
    mon = day - timedelta(days=day.weekday())
    fri = mon + timedelta(days=4)
    rows = neis("hisTimetable", {"GRADE": str(grade), "CLASS_NM": str(cls), "pSize": 400,
                                 "TI_FROM_YMD": mon.strftime("%Y%m%d"), "TI_TO_YMD": fri.strftime("%Y%m%d")})
    days = {(mon + timedelta(days=i)).strftime("%Y%m%d"): {} for i in range(5)}
    for r in rows:
        ymd, subj = str(r.get("ALL_TI_YMD", ""))[:8], tt_subject(r.get("ITRT_CNTNT"))
        try:
            p = int(r.get("PERIO"))
        except (TypeError, ValueError):
            continue
        if ymd not in days or not subj or not 1 <= p <= 12:
            continue
        cur = days[ymd].get(p)
        if not cur:
            days[ymd][p] = subj
        elif subj not in cur.split(" / "):   # 같은 교시에 과목이 여럿(선택 과목)이면 함께 적음
            days[ymd][p] = cur + " / " + subj
    return [{"date": datetime.strptime(k, "%Y%m%d").date(), "periods": v} for k, v in sorted(days.items())]


TT_NEW = {}   # IP → [10분 번호, 새로 기억한 사람 수]


def tt_new_ok():
    # 보안(12/16): 가짜 사용자 번호로 /skill 을 마구 불러 '고른 반' 기억 5000칸을 채우면 진짜 학생 기억이 밀려 지워진다.
    # 한 IP 에서 10분에 새로 기억하는 사람을 300명까지만 (카카오 서버에서 오는 진짜 요청은 이보다 훨씬 적음)
    try:
        ip, w = sec_ip(), int(time.time() // 600)
    except Exception:
        return True
    r = TT_NEW.get(ip)
    if not r or r[0] != w:
        if len(TT_NEW) > 2000:
            TT_NEW.clear()
        r = TT_NEW[ip] = [w, 0]
    r[1] += 1
    if r[1] == 301:
        sec_note("rate", "10분에 챗봇 '고른 반' 기억을 300명 넘게 새로 만들려 함 (기억 칸 채우기)")
    return r[1] <= 300


def tt_valid(g, c, classes=None):
    classes = classes or tt_classes()
    return 1 <= g <= TT_GRADES and 1 <= c <= classes.get(g, TT_CLASSES_DEFAULT)


def tt_parse(u):
    """말에서 (학년, 반) 찾기. 없는 쪽은 0"""
    m = re.search(r"([1-9])학년(\d{1,2})반", u) or re.search(r"(?<![\d/.])([1-9])-(\d{1,2})(?![\d/.])", u)
    if m:
        return int(m.group(1)), int(m.group(2))
    g = re.search(r"([1-9])학년", u)
    c = re.search(r"(?<!\d)(\d{1,2})반", u)
    return (int(g.group(1)) if g else 0), (int(c.group(1)) if c else 0)


# 과목 → 수업 교실 (나이스엔 수업 교실이 없어 사용자가 알려 준 것만, 12/16). 앱 화면(page.py TT_ROOM)과 맞출 것
TT_ROOMS = [(re.compile(r"한국사|역사"), "사회2실"), (re.compile(r"사회|윤리|경제|지리|정치|법"), "사회1실"),
            (re.compile(r"정보|프로그래밍|인공지능|컴퓨터|데이터|알고리즘"), "멀티미디어실")]


def tt_room(subj):
    s = re.sub(r"\[[^\]]*\]", "", subj or "")
    for pat, room in TT_ROOMS:
        if pat.search(s):
            return room
    return ""


def tt_day_text(d):
    ps = d["periods"]
    if not ps:
        return "수업 정보 없음"
    last = max(ps)
    out = []
    for p in range(1, last + 1):
        subj = ps.get(p) or "-"
        room = tt_room(subj) if subj != "-" else ""
        out.append(f"{p}교시  {subj}" + (f" ({room})" if room else ""))
    return "\n".join(out)


def timetable(utter, user=""):
    u = squash(utter)
    key = tt_user_key(user)
    classes = tt_classes()
    g, c = tt_parse(u)
    saved = TT_USERS.get(key, "") if key else ""
    sg, sc = (int(x) for x in saved.split("-")) if TT_PAT.match(saved) else (0, 0)
    change = bool(re.search(r"반바꾸|반변경|다른반", u))
    if not change:
        if not g and c and sg:
            g = sg
        if not g and not c and sg:
            g, c = sg, sc
    if not g or g > TT_GRADES:
        q = [quick(f"{n}학년", f"{n}학년 시간표") for n in range(1, TT_GRADES + 1)] + [quick("처음으로")]
        return reply([simple_text("몇 학년 몇 반 시간표를 볼까요?\n'1학년 2반 시간표'처럼 말해도 돼요. 한 번 고르면 다음부터는 '시간표'만 말해도 그 반을 보여 드려요.")], q)
    if not c or not tt_valid(g, c, classes):
        n = classes.get(g, TT_CLASSES_DEFAULT)
        q = [quick(f"{g}학년 {k}반", f"{g}학년 {k}반 시간표") for k in range(1, n + 1)][:9] + [quick("처음으로")]
        return reply([simple_text(f"{g}학년 몇 반인가요?")], q)
    if key and saved != f"{g}-{c}" and (key in TT_USERS or tt_new_ok()):
        if len(TT_USERS) >= TT_USERS_MAX and key not in TT_USERS:
            TT_USERS.pop(next(iter(TT_USERS)))
        TT_USERS[key] = f"{g}-{c}"
    who = f"{g}학년 {c}반"
    t = today()
    week = re.search(r"이번주|다음주|담주|지난주|저번주|주간|일주일", u) and not re.search(r"[월화수목금토일]요일", u)
    if week:
        base = t + timedelta(days=7 if re.search(r"다음주|담주", u) else (-7 if re.search(r"지난주|저번주", u) else 0))
        if not re.search(r"다음주|담주|지난주|저번주", u) and t.weekday() >= 5:
            base = t + timedelta(days=7 - t.weekday())   # 주말에 "이번 주"는 다가오는 주
        days = tt_week(g, c, base)
        mon, fri = days[0]["date"], days[-1]["date"]
        head = f"{who} 시간표\n{mon.month}월 {mon.day}일 ~ {fri.month}월 {fri.day}일"
        if not any(d["periods"] for d in days):
            text = head + "\n\n이 주의 시간표가 나이스에 아직 없어요. 방학이거나 아직 올라오지 않았을 수 있어요."
        else:
            text = head + "\n\n" + "\n\n".join(f"[{md_label(d['date'])}]\n" + tt_day_text(d) for d in days)
        q = [quick("◀ 지난 주", f"{who} 지난주 시간표"), quick("다음 주 ▶", f"{who} 다음주 시간표"),
             quick("오늘 시간표", f"{who} 오늘 시간표"), quick("반 바꾸기", "시간표 반 바꾸기"), quick("처음으로")]
        return reply(split_text(text), q)
    day, label = parse_day(utter, rollover=True)
    if label in ("오늘", "내일") and day.weekday() >= 5 and not re.search(r"오늘|내일", u):
        day, label = day + timedelta(days=7 - day.weekday()), "다음 월요일"   # 주말에 그냥 "시간표"면 다가오는 월요일
    head = f"{who} · " + (label + " · " if label else "") + md_label(day)
    prev = day - timedelta(days=3 if day.weekday() == 0 else 1)
    nxt = day + timedelta(days=3 if day.weekday() == 4 else 1)
    q = [quick(f"◀ {prev.month}/{prev.day}", f"{who} {prev.month}/{prev.day} 시간표"),
         quick(f"{nxt.month}/{nxt.day} ▶", f"{who} {nxt.month}/{nxt.day} 시간표"),
         quick("이번 주", f"{who} 이번주 시간표"), quick("반 바꾸기", "시간표 반 바꾸기"), quick("처음으로")]
    if day.weekday() >= 5:
        return reply([simple_text(head + "\n\n주말이라 수업이 없어요.")], q)
    d = [x for x in tt_week(g, c, day) if x["date"] == day][0]
    if not d["periods"]:
        return reply([simple_text(head + "\n\n시간표가 없어요. 휴업일·방학이거나 아직 나이스에 올라오지 않았을 수 있어요.")], q)
    m = re.search(r"(?<!\d)(\d{1,2})교시", u)
    if m:   # "3교시 뭐야"처럼 물으면 그 교시를 먼저 말해 줌
        p = int(m.group(1))
        subj = d["periods"].get(p)
        where = tt_room(subj) if subj else ""
        head += f"\n\n👉 {p}교시: " + (subj + (f" ({where})" if where else "") if subj else "수업 정보 없음") + "\n\n[전체 시간표]"
    return reply([simple_text(head + "\n\n" + tt_day_text(d) + "\n\n다른 과목 교실은 '수학1실 어디'처럼 교실 이름을 물으면 자리를 알려 드려요.")], q)


# ---------- 행사 ----------

def events(utter):
    t = today().strftime("%Y-%m-%d")
    up = sorted([e for e in EVENTS if e.get("date", "") >= t and not is_sample(e.get("title", ""))], key=lambda e: e["date"])
    if not up:
        return schedule(utter, "따로 등록된 행사가 없어서 학사일정을 보여 드릴게요.")
    items = []
    for e in up[:10]:
        btn = [link_button(e.get("button") or "자세히 보기", e["url"])] if e.get("url") else None
        items.append(card(short_label(e["date"].replace("-", "")) + " " + e["title"], e.get("desc"), btn))
    return reply([simple_text("🎉 다가오는 행사예요."), carousel("textCard", items)], [quick("학사일정"), quick("처음으로")])


# ---------- 동아리 ----------

def club_keys(c):
    # 동아리를 찾을 때 쓰는 낱말: 전체 이름과 괄호로 나뉜 각 부분 (예: "화학실험(ACE)" → 화학실험(ace), 화학실험, ace)
    n = squash(c["name"]).lower()
    keys = set([n] + [p for p in re.split(r"[()]", n) if len(p) >= 2])
    for k in list(keys):   # "온정나눔동아리" → "온정나눔", "방송반" → "방송" 으로도 찾을 수 있게
        short = re.sub(r"(동아리|반|부)$", "", k)
        if len(short) >= 2:
            keys.add(short)
    return keys


def clubs(utter):
    u = squash(utter).lower()
    q_word = re.sub(r"동아리|소개|알려줘|목록|보여줘|전체|뭐있어|뭐가있어|\?", "", u)
    cats, subs = [], []
    for c in CLUBS:
        if c.get("category") and c["category"] not in cats:
            cats.append(c["category"])
        if c.get("sub") and c["sub"] not in subs:
            subs.append(c["sub"])
    found, pick = CLUBS, ""
    if q_word:
        # "자율 학술"처럼 자율 안의 세부 분류 → 분류(창체·학술·자율·유네스코) → 동아리 이름 순서로 찾음
        cat = "자율" if "자율" in q_word else next((x for x in cats if x in q_word), "")
        sub = next((x for x in subs if any(w in q_word for w in squash(x).split("·"))), "")
        if sub and (cat == "자율" or sub not in cats):
            hit, pick = [c for c in CLUBS if c.get("sub") == sub], "자율"
        elif cat:
            hit, pick = [c for c in CLUBS if c.get("category") == cat], cat
        else:
            hit = [c for c in CLUBS if any(k in u for k in club_keys(c)) or q_word in squash(c["name"]).lower()]
        if hit:
            found = hit  # 맞는 것이 있으면 그것만, 없으면 전체
    if pick == "자율":
        # 자율 동아리를 보고 있을 때는 세부 분류 버튼을 보여 줌
        q = [quick(x if x not in cats else "자율 " + x, "자율 " + x + " 동아리") for x in subs[:6]] + [quick("자율 전체", "자율 동아리"), quick("전체 동아리"), quick("처음으로")]
    else:
        q = [quick(c, c + " 동아리") for c in cats[:8]] + [quick("전체 동아리"), quick("처음으로")]
    if len(found) > 10:
        # 카드는 10장까지만 보낼 수 있어서, 많을 때는 이름 목록으로 보여 줌
        by_sub = pick == "자율"
        lines = []
        for g in (subs if by_sub else cats) or [""]:
            names = [c["name"] for c in found if c.get("sub" if by_sub else "category", "") == g]
            if names:
                lines.append(("[" + ("자율·" if by_sub else "") + g + "] " if g else "") + str(len(names)) + "개")
                lines += ["· " + n for n in names]
                lines.append("")
        text = "📚 " + (pick + " " if pick else "") + "동아리 " + str(len(found)) + "개\n\n" + "\n".join(lines).strip() + "\n\n동아리 이름을 보내면 자세히 알려 드려요. (예: ACE)"
        return reply(split_text(text), q)
    items = []
    for c in found[:10]:
        btn = [link_button("자세히 보기", c["url"])] if c.get("url") else None
        cat = "[" + c["category"] + ("·" + c["sub"] if c.get("sub") else "") + "] " if c.get("category") else ""
        items.append(card(c["name"], cat + c.get("desc", ""), btn))
    return reply([carousel("textCard", items)], q)


# ---------- 홍보 ----------

def promo():
    real = [p for p in PROMO if not is_sample(p.get("title", ""))]
    if not real:
        return reply([simple_text("지금 올라온 홍보가 없어요.")])
    with_photo = all(p.get("image") for p in real)
    items = []
    for p in real[:10]:
        btn = [link_button(p.get("button") or "자세히 보기", p["url"])] if p.get("url") else None
        c = card(p["title"], p.get("desc"), btn)
        if with_photo:
            c["thumbnail"] = {"imageUrl": p["image"]}
        items.append(c)
    return reply([simple_text("📢 학교 소식이에요."), carousel("basicCard" if with_photo else "textCard", items)])


# ---------- 링크 ----------

def more_links():
    out = []
    try:
        rows = neis("schoolInfo", {"ATPT_OFCDC_SC_CODE": ATPT_CODE, "SD_SCHUL_CODE": SCHOOL_CODE or school_code()}, with_school=False)
        home = (rows[0].get("HMPG_ADRES") or "").strip() if rows else ""
        if home:
            out.append({"group": "학교·행정", "title": "학교 홈페이지", "url": home if home.startswith("http") else "http://" + home})
    except Exception as e:
        print("[오류] 학교 홈페이지", repr(e))
    return out + [m for m in MORE_LINKS if m.get("url")]


def top_links(items, n):
    # 갈래(sub)가 있는 묶음은 갈래마다 앞에서 n개만 고름 (챗봇 카드는 개수 제한이 있어서)
    seen, out = {}, []
    for m in items:
        if m.get("sub"):
            k = (m["group"], m["sub"])
            seen[k] = seen.get(k, 0) + 1
            if seen[k] > n:
                continue
        out.append(m)
    return out


def app_cards():
    return [card(m["title"], m["desc"], [link_button(m["button"], m["url"])]) for m in MORE_LINKS if m["group"] == APPS_GROUP and m.get("url")]


def apps():
    first = {"textCard": card(SCHOOL_NAME + " 앱", "급식, 시간표, 학사일정, 학교 지도를 한 화면에서 봐요. 휴대폰 홈 화면에 추가하면 앱처럼 쓸 수 있어요. 아래에 있는 다른 앱도 눌러 보세요.",
                              [link_button("앱 열기", APP_URL)])}
    return reply([first, carousel("textCard", app_cards())])


def all_links():
    items = [card(l["title"], l["desc"], [link_button(l.get("button") or "열기", l["url"])]) for l in live_links()]
    # 카드는 한 줄에 10장까지라, 나머지 링크는 묶음마다 앞의 2개(갈래가 있는 묶음은 갈래마다 1개)까지만 보여 줌
    count, picks = {}, []
    for m in top_links(more_links(), 1):
        count[m["group"]] = count.get(m["group"], 0) + 1
        if m["group"] != APPS_GROUP and count[m["group"]] <= 2:
            picks.append(m)
    more = [card(m["title"], "[" + m["group"] + (" · " + m["sub"] if m.get("sub") else "") + "]", [link_button("열기", m["url"])]) for m in picks[:9]]
    more.append(card("링크 더 보기", "과목별 탐구 자료, AI, 입시, 도구 링크가 앱에 모두 있어요.", [link_button("앱 열기", APP_URL + "/#s-more")]))
    return reply([carousel("textCard", items), carousel("textCard", app_cards()), carousel("textCard", more)])


def contact():
    rows = neis("schoolInfo", {"ATPT_OFCDC_SC_CODE": ATPT_CODE, "SD_SCHUL_CODE": SCHOOL_CODE or school_code()}, with_school=False)
    r = rows[0] if rows else {}
    def get(k):
        return str(r.get(k) or "").strip()
    lines = [n + ": " + v for n, v in (("전화", get("ORG_TELNO")), ("팩스", get("ORG_FAXNO")), ("주소", re.sub(r"\s+,", ",", get("ORG_RDNMA") + " " + get("ORG_RDNDA")).strip())) if v]
    if not lines:
        return reply([simple_text("학교 연락처를 불러오지 못했어요. 잠시 뒤 다시 물어봐 주세요.")])
    return reply([{"textCard": card(SCHOOL_NAME, "\n".join(lines) + "\n\n나이스에 등록된 학교 대표 연락처예요.", [link_button("학교 홈페이지", get("HMPG_ADRES") or APP_URL)])}])


# ---------- 학교 지도 ----------

def room_names():
    # 찾는 말 → [보여 줄 이름, [있는 곳 …]]. 지도(MAP)는 층마다 한 장이고, 글자 한 줄이 [x, y, 크기, 줄들, 이름, 호실 번호, 건물, …]
    rooms = {}
    for f in MAP:
        for t in f["t"]:
            if not t[4]:
                continue
            name, num, where = t[4], t[5], (t[6] + " " if t[6] else "") + f["n"][0] + "층"   # 건물을 모르는 곳(1층 식당 쪽)은 층만
            # 괄호가 있는 이름은 괄호 안팎 이름으로도 찾을 수 있게 함: 대강의실(고헌마루) → 대강의실, 고헌마루
            keys = [name] + [x for x in re.findall(r"[^()]+", name) if len(x) >= 2 and x not in (name, "샤워", "카페")]
            for key in keys:
                rooms.setdefault(squash(key).lower(), [name, []])[1].append(where + ("(" + num + ")" if num else ""))
            if num:   # 호실 번호로도 찾을 수 있게 함: B301 → 탐구동 3층 일반물리실험실
                rooms.setdefault(num.lower(), [num, []])[1].append(where + " " + name)
    for name, fl in rooms.values():
        # 교실 번호와 숙소 호실 번호가 같을 때(A301 등)는 숙소 쪽에 '호실'을 붙여서 둘을 구별함
        for i, w in enumerate(fl):
            if any(x.startswith(w + " ") for x in fl):
                fl[i] = w + " 호실"
    return rooms


ROOMS = room_names()
ROOM_ALIAS = {"도서관": "도서실", "편의점": "매점", "헬스장": "울곽gym", "강당": "박학당"}   # 다르게 부르는 이름 (앱 지도 찾기의 MALIAS 와 같음)
BUILDING = re.compile(r"(본관|탐구|창의|실험|기숙사)동?")
ROOM_NUMS = {t[5].lower() for f in MAP for t in f["t"] if t[5]}   # 호실 번호로 물은 것인지 알아보는 데 씀


def map_button(key=""):
    # key 를 주면 앱 지도가 그 교실을 표시한 채로 열림 (page.py roomHash: #room=층.글자번호)
    spot = "s-map"
    if key:
        name = ROOMS[key][0]
        for i, f in enumerate(MAP):
            j = next((j for j, t in enumerate(f["t"]) if name in (t[4], t[5]) and t[4]), None)
            if j is not None:
                spot = f"room={i}.{j}"
                break
    return [link_button("지도에서 보기" if key else "지도 보기", APP_URL + "/#" + spot)]


def room(key):
    name, fl = ROOMS[key]
    where = ", ".join(sorted(set(fl)))
    if key in ROOM_NUMS:   # 호실 번호로 물었을 때: "B301 → 본관동 3층 일반물리실험실"
        return reply([{"textCard": card("📍 " + name, name + " → " + where, map_button(key))}])
    return reply([{"textCard": card("📍 " + name, name + josa(name, "은", "는") + " " + where + "에 있어요.", map_button(key))}])


def find_rooms(low):
    # "생물실 위치"처럼 자리를 묻는 말에서 교실 찾기. 이름이 똑같은 것이 있으면 그것만, 없으면 그 말이 든 교실 모두
    w = re.sub(r"어디에?(있어|있나|있음|있냐|야|임|지|에요|예요|인가요)?요?|위치|몇층(이야|에있어|임)?|가는길|찾아가\S*|알려줘|지도|은$|는$|이$|가$|[?!.~]", "", low)
    w = re.sub(r"(은|는|이|가)$", "", w) if len(w) > 2 else w
    if w in ("학교", "우리학교", "울산과학고", "울산과학고등학교"):
        return []   # 학교 자체의 자리를 묻는 말. "학교"가 든 교실(수학교사연구실 등)을 보여 주지 않음
    w = ROOM_ALIAS.get(w, w)
    if w in ROOMS:
        return [w]
    if len(w) < 2:
        return []
    stem = w[:-1] if w.endswith("실") and len(w) > 2 else w   # 생물실 → "생물"이 든 교실
    seen, out = set(), []
    for k, (name, _) in ROOMS.items():
        if stem in k and k not in ROOM_NUMS and name not in seen:
            seen.add(name)
            out.append(k)
    return out


def place(utter):
    low = squash(utter).lower()
    if "화장실" in low:
        lines = []
        for f in MAP:
            n = [sum(1 for r in f["r"] if r[4:5] == [k] or (len(r) > 4 and r[4] == k)) for k in "mf"]
            lines.append(f"{f['n'][0]}층: 남자화장실 {n[0]}곳, 여자화장실 {n[1]}곳")
        return reply([{"textCard": card("📍 화장실", "\n".join(lines) + "\n\n지도에서 파란 칸이 남자화장실, 빨간 칸이 여자화장실이에요.", map_button())}])
    keys = find_rooms(low) or [ROOM_ALIAS[low]]
    if len(keys) == 1:
        return room(keys[0])
    lines = ["· " + ROOMS[k][0] + ": " + ", ".join(sorted(set(ROOMS[k][1]))) for k in keys]
    return reply(split_text("📍 이런 곳들이 있어요.\n\n" + "\n".join(lines), 2), [quick(ROOMS[k][0]) for k in keys[:8] if len(ROOMS[k][0]) <= 14] + [quick("학교 지도"), quick("처음으로")])


def map_quick():
    return [quick(b, b + " 교실") for b in ("본관동", "탐구동", "창의동", "실험동", "기숙사")] + [quick("화장실 어디"), quick("3D 학교"), quick("처음으로")]


def building(utter):
    u = squash(utter)
    b = BUILDING.search(u).group(1)
    b = b if b == "기숙사" else b + "동"
    fl = re.search(r"([1-5])층", u)
    lines = []
    for f in MAP:
        if fl and f["n"][0] != fl.group(1):
            continue
        names = []
        for t in f["t"]:
            if t[6] == b and t[4] and t[4] not in names and not re.fullmatch(r"(외부인숙소 )?[ABC]\d{3}", t[4]):
                names.append(t[4])   # 기숙사 호실은 너무 많아서 목록에서는 뺌
        if names:
            lines.append(f"[{f['n'][0]}층]\n" + ", ".join(names))
    if not lines:
        return reply([{"textCard": card("🗺 " + b, "그 층은 지도에 적힌 교실이 없어요.", map_button())}], map_quick())
    return reply(split_text(f"🗺 {b} 교실\n\n" + "\n\n".join(lines), 2) + [{"textCard": card("층별 지도", "교실 이름을 보내면 자리를 알려 드려요. (예: 수학1실)", map_button())}], map_quick())


def school_map():
    text = ("앱에서 층마다 본관동·탐구동·창의동·실험동을 한 장으로 볼 수 있어요.\n\n"
            "'도서실 어디', 'A208'처럼 교실 이름이나 호실 번호를 보내면 자리를 바로 알려 드려요. 건물마다 어떤 교실이 있는지는 아래 버튼을 눌러 보세요.")
    return reply([{"textCard": card("🗺 학교 지도", text, map_button() + [link_button("3D로 보기", APP_URL + "/3d")])}], map_quick())


def ai_links():
    ai = [m for m in MORE_LINKS if m.get("group") == "AI" and m.get("url")]
    first = top_links(ai, 1)
    picks = (first + [m for m in ai if m not in first])[:10]   # 기능마다 하나씩 먼저, 남는 자리는 순서대로
    items = [card(m["title"], m.get("sub") or "AI 사이트", [link_button("열기", m["url"])]) for m in picks]
    return reply([simple_text("🤖 기능별로 많이 쓰는 AI 사이트예요. 더 많은 목록은 앱의 링크 모음에 있어요."), carousel("textCard", items)])


def connectors():
    outs = []
    for c in CONNECTORS[:3]:
        text = "🧪 " + c["title"] + " (AI 커넥터)\n" + c["desc"] + ("\n" + c["by"] if c.get("by") else "") + "\n\n주소: " + c["url"] + "\n\n" + "\n".join("· " + h for h in c.get("how", []))
        if c.get("note"):
            text += "\n\n⚠ " + c["note"]
        outs.append(simple_text(text))
    return reply(outs or [simple_text("등록된 커넥터가 없어요.")])


# ---------- 학교 기사 ----------

def news_match(key):
    return any(squash(w) in key for w in NEWS_WORDS) or any(all(w in key for w in g) for g in NEWS_ALSO)


def news_items():
    hit = cache.get("news")
    if hit and time.time() - hit[0] < 1800:
        return hit[1]
    try:
        r = requests.get("https://news.google.com/rss/search",
                         params={"q": " OR ".join(NEWS_WORDS), "hl": "ko", "gl": "KR", "ceid": "KR:ko"},
                         headers={"User-Agent": "Mozilla/5.0"}, timeout=4)
        found, seen = [], set()
        for it in ET.fromstring(r.content).iter("item"):
            title = (it.findtext("title") or "").strip()
            src = (it.findtext("source") or "").strip()
            if src and title.endswith(" - " + src):
                title = title[:-len(" - " + src)].strip()
            url = (it.findtext("link") or "").strip()
            key = squash(title)
            if not url.startswith("https://") or key in seen or not news_match(key):
                continue
            seen.add(key)
            try:
                when = parsedate_to_datetime(it.findtext("pubDate")).astimezone(KST)
            except Exception:
                when = None
            found.append({"title": title, "source": src, "url": url, "ts": when.timestamp() if when else 0,
                          "day": f"{when.year}.{when.month}.{when.day}" if when else ""})
        found.sort(key=lambda x: -x["ts"])
        items = [{k: v for k, v in x.items() if k != "ts"} for x in found[:NEWS_COUNT]]
    except Exception:
        if hit:
            return hit[1]
        raise
    cache["news"] = (time.time(), items)
    return items


def news():
    try:
        items = news_items()
    except Exception as e:
        print("[오류] 기사", repr(e))
        return reply([simple_text("기사를 불러오지 못했어요. 잠시 뒤 다시 물어봐 주세요.")])
    if not items:
        return reply([simple_text("최근 학교 기사를 찾지 못했어요.")])
    cards = [card(n["title"], " · ".join(x for x in (n["source"], n["day"]) if x), [link_button("기사 보기", n["url"])]) for n in items]
    return reply([simple_text("📰 " + SCHOOL_NAME + " 관련 기사예요."), carousel("textCard", cards)])


def one_link(l):
    desc = l["desc"] + ("\n" + l["by"] if l.get("by") else "")
    return reply([{"textCard": card(l["title"], desc, [link_button(l.get("button") or "열기", l["url"])])}])


# ---------- 급식 알림 안내 ----------

def noti():
    desc = (pick_text(MEAL_ALL) + " 가운데 고른 끼니만 휴대폰 알림으로 보내 드려요(예: 점심만). 로그인 없이 누구나 받을 수 있어요.\n"
            "아래 버튼으로 앱을 열고 끼니를 고른 뒤 '급식 알림 받기'를 누르면 돼요. 카톡 안에서 열리면 '크롬으로 열기'(아이폰은 '사파리로 열기')를 먼저 눌러 주세요.\n"
            "아이폰은 '홈 화면에 추가'를 한 뒤 그 앱에서 눌러 주세요.\n시간표 알림은 아직 없어요.")
    return reply([{"textCard": card("🔔 급식 알림 받기", desc, [link_button("알림 켜러 가기", APP_URL + "/#meal")])}])


# ---------- 첫 화면 ----------

def home(unknown, utter=""):
    if unknown:
        word = guess(utter)
        if word:
            return reply([simple_text(f"혹시 '{word}'{josa(word, '을', '를')} 찾으셨나요? 아래 버튼을 눌러 보세요.")], [quick(word)] + [b for b in main_quick() if b["label"] != word][:9])
    outs = []
    if unknown:
        outs.append(simple_text("무슨 말인지 잘 모르겠어요 😅 아래 버튼을 눌러 보세요."))
    outs.append({"textCard": card(
        SCHOOL_NAME + " 챗봇",
        "급식, 시간표, 학사일정, 학교 기사, 교실 위치, 동아리, 각종 신청 링크를 안내해요.\n\n이렇게 물어보세요.\n· 내일 점심 / 이번 주 급식\n· 1학년 2반 시간표\n· 시험 언제야 / 12월 일정\n· 도서실 어디",
        [link_button("앱 열기", APP_URL), {"action": "message", "label": "학교 지도", "messageText": "학교 지도"},
         {"action": "message", "label": "학교 기사", "messageText": "학교 기사"}],
    )})
    if not unknown:
        outs.append(carousel("textCard", app_cards()))
    return reply(outs)


# ---------- 앱 화면 ----------

def is_sample(text):
    # 설정에 아직 예시로 남아 있는 항목은 앱에 보여 주지 않음
    return "예시" in text or re.fullmatch(r"동아리 이름 \d+", text.strip()) is not None


def dday(d):
    n = (d - today()).days
    return "오늘" if n == 0 else ("내일" if n == 1 else f"D-{n}")


def app_focus():
    # 지금 시각에 먼저 보여 줄 급식: (날짜, 조식1·중식2·석식3)
    now = datetime.now(KST)
    h = now.hour + now.minute / 60
    if h < BREAKFAST_UNTIL:
        return now.date(), "1"
    if h < LUNCH_UNTIL:
        return now.date(), "2"
    if h < NEXT_DAY_AFTER:
        return now.date(), "3"
    return now.date() + timedelta(days=1), "1"


def boot_script():
    # 최적화(12/7): 첫 화면의 급식·학사일정을 페이지에 미리 넣어 보냄 → 앱을 열자마자 급식이 보이고 서버에 두 번 덜 물음.
    # 나이스 답이 서버 보관함(30분)에 있을 때만 넣음. 없으면 아무것도 넣지 않고, 화면이 예전처럼 /api/meal·/api/info 를 따로 물음(첫 화면이 느려지지 않게)
    out = {}
    NEIS_CACHE_ONLY.on = True
    try:
        if not request.args.get("d"):
            try:
                m = api_meal().get_json()
                if m and not m.get("error"):
                    out["meal"] = m
            except Exception:
                pass
        try:
            i = api_info().get_json()
            if i and i.get("schedule") is not None:
                out["info"] = i
        except Exception:
            pass
    finally:
        NEIS_CACHE_ONLY.on = False
    if not out:
        return ""
    s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    s = s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return "<script>window.__BOOT=" + s + ";</script>"


@app.route("/", methods=["GET"])
def app_page():
    html = PAGE.replace("__SCHOOL__", SCHOOL_NAME).replace("__SHORT__", APP_SHORT_NAME)
    try:
        b = boot_script()
        if b:
            html = html.replace("</head>", b + "\n</head>", 1)
    except Exception as e:
        print("[오류] 첫 화면 미리 넣기", repr(e))
    return html, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache"}


@app.route("/api/meal", methods=["GET"])
def api_meal():
    day, focus = app_focus()
    d = request.args.get("d", "")
    if re.fullmatch(r"\d{8}", d):
        try:
            want = datetime.strptime(d, "%Y%m%d").date()
            if abs((want - today()).days) <= 400:   # 1년 남짓 앞뒤만 (아주 먼 날짜를 마구 물어 나이스·메모리를 바닥내지 못하게)
                day = want
            else:
                sec_note("odd", "급식 날짜를 아주 멀리 물음: " + d)
        except ValueError:
            pass
    diff = (day - today()).days
    out = {
        "date": day.strftime("%Y%m%d"),
        "label": md_label(day),
        "rel": {-1: "어제", 0: "오늘", 1: "내일", 2: "모레"}.get(diff, ""),
        "focus": focus,
        "prev": (day - timedelta(days=1)).strftime("%Y%m%d"),
        "next": (day + timedelta(days=1)).strftime("%Y%m%d"),
        "meals": [],
    }
    try:
        rows = neis("mealServiceDietInfo", {"MLSV_YMD": out["date"]})
        for r in sorted(rows, key=lambda r: r.get("MMEAL_SC_CODE", "")):
            out["meals"].append({
                "code": str(r.get("MMEAL_SC_CODE", "")),
                "name": r.get("MMEAL_SC_NM", ""),
                "menu": menu_items(r.get("DDISH_NM")),
                "cal": r.get("CAL_INFO", ""),
            })
    except Exception as e:
        if not getattr(NEIS_CACHE_ONLY, "on", False):
            print("[오류] 급식", repr(e))
        out["error"] = True
    return jsonify(out)


def term_info():
    # 학기 학사일정표(TERM)를 앱이 쓰기 좋은 모양으로 바꿈. 잘못 적힌 줄은 건너뛰고, 학기가 끝났으면 None
    # /cal/edit 에서 고친 일정이 있으면 그것을 씀 (caledit.py, 12/16)
    term_title, term_months, term_rows = caledit.current() or (TERM_TITLE, TERM_MONTHS, TERM)
    try:
        first = datetime.strptime(term_months[0], "%Y-%m").date()
        last = datetime.strptime(term_months[1], "%Y-%m").date()
    except Exception as e:
        print("[오류] TERM_MONTHS", repr(e))
        return None
    t = today()
    if (t.year, t.month) > (last.year, last.month) or first > last:
        return None
    months, y, m = [], first.year, first.month
    while (y, m) <= (last.year, last.month) and len(months) < 12:
        months.append(f"{y}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    items = []
    for row in term_rows:
        try:
            when, name = str(row[0]), str(row[1]).strip()
            kind = str(row[2]).strip() if len(row) > 2 else ""
            a, _, b = when.partition("~")
            s = datetime.strptime(a.strip(), "%Y-%m-%d").date()
            e = datetime.strptime(b.strip(), "%Y-%m-%d").date() if b.strip() else s
            if e < s or not name:
                raise ValueError("날짜 순서나 이름이 잘못됨")
            items.append({"s": s.isoformat(), "e": e.isoformat(), "name": name, "kind": kind})
        except Exception as e:
            print("[오류] 학사일정표의 이 줄을 읽지 못함:", row, repr(e))
    if not items:
        return None
    items.sort(key=lambda x: (x["s"], x["e"]))
    return {"title": term_title, "today": t.isoformat(), "months": months, "items": items}


@app.route("/api/info", methods=["GET"])
def api_info():
    t = today()
    sched = []
    try:
        rows = neis("SchoolSchedule", {"AA_FROM_YMD": t.strftime("%Y%m%d"),
                                       "AA_TO_YMD": (t + timedelta(days=SCHEDULE_DAYS)).strftime("%Y%m%d")})
        seen = set()
        for r in sorted(rows, key=lambda r: r.get("AA_YMD", "")):
            name = (r.get("EVENT_NM") or "").strip()
            key = str(r.get("AA_YMD", "")) + name
            if not name or "토요휴업일" in name or key in seen:
                continue
            seen.add(key)
            d = datetime.strptime(str(r["AA_YMD"])[:8], "%Y%m%d").date()
            sched.append({"day": short_label(r["AA_YMD"]), "name": name, "dday": dday(d)})
    except Exception as e:
        if not getattr(NEIS_CACHE_ONLY, "on", False):
            print("[오류] 학사일정", repr(e))
        sched = None
    ev = []
    for e in sorted(EVENTS, key=lambda e: e.get("date", "")):
        if e.get("date", "") < t.strftime("%Y-%m-%d") or is_sample(e.get("title", "")):
            continue
        d = datetime.strptime(e["date"], "%Y-%m-%d").date()
        ev.append({"day": short_label(e["date"].replace("-", "")), "title": e["title"],
                   "desc": e.get("desc", ""), "url": e.get("url", ""), "dday": dday(d)})
    return jsonify({
        "days": SCHEDULE_DAYS,
        "schedule": sched,
        "term": term_info(),
        "events": ev,
        "promo": [p for p in PROMO if not is_sample(p.get("title", ""))],
        "clubs": [c for c in CLUBS if not is_sample(c.get("name", ""))],
        "links": [{"title": l["title"], "desc": l["desc"], "url": l["url"], "by": l.get("by", "")} for l in live_links()],
        "mapBy": MAP_BY,
        "more": more_links(),
        "connectors": CONNECTORS,
    })


# 학사일정 고치기(/cal/edit): 학교 계정 로그인 + 사진에서 읽기 + 표로 고치기. 고친 것은 알림 보관 묶음에 같이 담김 (caledit.py)
caledit.init(app, neis, today,
             (hashlib.sha256(("cal:" + NEIS_KEY).encode()).digest() if NEIS_KEY else os.urandom(32)),
             lambda: (TERM_TITLE, TERM_MONTHS, TERM),
             lambda kind, text: sec_note(kind, text), lambda: sec_ip())


@app.route("/api/timetable", methods=["GET"])
def api_timetable():
    # 앱 화면의 시간표: ?g=학년&c=반&d=YYYYMMDD(그 날이 든 주, 없으면 이번 주·주말이면 다음 주)
    classes = tt_classes()
    out = {"classes": {str(k): v for k, v in classes.items()}, "today": today().strftime("%Y%m%d")}
    try:
        g, c = int(request.args.get("g", "0")), int(request.args.get("c", "0"))
    except ValueError:
        g = c = 0
    if not tt_valid(g, c, classes):
        return jsonify(out)
    t = today()
    day = t + timedelta(days=7 - t.weekday()) if t.weekday() >= 5 else t
    d = request.args.get("d", "")
    if re.fullmatch(r"\d{8}", d):
        try:
            want = datetime.strptime(d, "%Y%m%d").date()
            if abs((want - t).days) <= 400:
                day = want
            else:
                sec_note("odd", "시간표 날짜를 아주 멀리 물음: " + d)
        except ValueError:
            pass
    mon = day - timedelta(days=day.weekday())
    fri = mon + timedelta(days=4)
    out.update({"g": g, "c": c, "mon": mon.strftime("%Y%m%d"),
                "prev": (mon - timedelta(days=7)).strftime("%Y%m%d"), "next": (mon + timedelta(days=7)).strftime("%Y%m%d"),
                "range": f"{mon.month}월 {mon.day}일 ~ " + (f"{fri.month}월 " if fri.month != mon.month else "") + f"{fri.day}일",
                "days": []})
    try:
        for x in tt_week(g, c, mon):
            dd = x["date"]
            n = max(x["periods"]) if x["periods"] else 0
            out["days"].append({"date": dd.strftime("%Y%m%d"), "wd": WEEK[dd.weekday()], "md": f"{dd.month}/{dd.day}",
                                "p": [x["periods"].get(i, "") for i in range(1, n + 1)]})
    except Exception as e:
        print("[오류] 시간표", repr(e))
        out["error"] = True
    return jsonify(out)


# ---------- 급식 알림 (웹 푸시) ----------
# 구독 정보는 서버 메모리에 두고, GitHub Actions 가 틈틈이(실제로는 한 시간쯤마다) 암호화된 묶음으로 받아 저장소(push-data 가지)에 보관함.
# 서버는 켜질 때 그 묶음을 스스로 읽어 복구하고, 꺼질 때(새 배포 등)는 새 서버에 지금 묶음을 바로 넘겨줌(아직 보관 안 된 새 구독이 사라지지 않게).
# 잠들지 않도록 10분마다 자기 주소를 한 번씩 부르며, 매분 시작 무렵 시계를 보고 7시·11시·17시가 되면 직접 알림을 보냄.
# 알림 주소가 끝나면(404·410: 브라우저에서 알림을 끄거나 지움) '끝난 주소'로 적어 두어, 보관 묶음에서 되살아나 계속 실패하는 일이 없게 함.
# 앱 화면은 열 때마다 자기 구독을 서버에 다시 알려 주고, 끝난 주소라는 답을 받으면 스스로 새로 구독함(아이폰은 버튼 한 번).
# 받을 끼니는 기기마다 고름(로그인 없이 그 기기의 구독에 적어 둠): 구독 기록의 m = "2"(점심만), "12"(아침·점심) …, 없으면 모든 끼니.
# 고른 것(m)과 고른 때(mt)는 보관 묶음에도 같이 들어가서 서버가 다시 켜져도 남고, 두 묶음을 합칠 때는 나중에 고른 것이 이김.
# 알림 시각이 되면 그 끼니를 고른 기기 모두에 한꺼번에(SEND_WORKERS 대씩 동시에) 보냄. 메뉴는 몇 분 전에 미리 받아 둠.
# 알림 열쇠는 NEIS_KEY 에서 만들어 따로 넣을 것이 없음.

SUBS = {}        # endpoint -> {"endpoint", "keys", "t": 이 구독이 살아 있다고 마지막으로 확인한 때(초), "m": 고른 끼니, "mt": 고른 때(초)}
SENT = {}        # "날짜-끼니" -> True (같은 알림을 두 번 보내지 않기 위함)
GONE = {}        # 끝난 알림 주소의 해시 -> 끝난 때(초). 보관 묶음에서 되살아나지 않게 함 (GONE_DAYS 일이 지나면 잊음)
LAST = {}        # 알림 주소의 해시 -> 그 기기에 마지막으로 보낸 끼니 알림 {"k", "w", "s", "r", "a"} (메모리에만 둠. 앱의 '마지막 알림' 표시용)
SLOTS = []       # 최근 끼니 알림 결과 (/api/push/status 에서 확인)
NOMEAL = {}      # "날짜-끼니" -> 나이스에 그 끼니 급식이 없다고 처음 본 때 (몇 분 뒤 한 번 더 보고 끝냄)
TICK = {"busy": False, "neis": 0.0, "sending": 0}
BACKUP = {"ok": False, "from": "", "at": "", "saved": ""}   # 보관 묶음을 읽었는지(읽기 전에는 묶음을 내주지 않음), 마지막으로 묶음을 내준 때
LAST_BLOB = {"hash": "", "text": ""}
VAPID_CACHE = {}
PUSH_LOCK = threading.RLock()
PUSH_TLS = threading.local()
SELF_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")
PUSH_HOST = SELF_URL.replace("https://", "") or "ushs-student.onrender.com"
INSTANCE = os.environ.get("RENDER_INSTANCE_ID", "") or hashlib.sha256(os.urandom(16)).hexdigest()[:10]
STARTED = datetime.now(KST).strftime("%m-%d %H:%M:%S")
PUSH_HOSTS = ("fcm.googleapis.com", ".push.services.mozilla.com", ".notify.windows.com", ".push.apple.com")
GONE_DAYS = 400           # 끝난 주소를 기억하는 날 수. 보안(12/16): 저장소가 공개라 push-data 가지의 아주 예전 묶음을 다시 보내 끝난 구독을 되살리지 못하게 길게 (45→400일)
MEAL_TTL = 2 * 3600       # 휴대폰이 꺼져 있다가 2시간 안에 켜지면 그때라도 받음 (그보다 늦은 끼니 알림은 버림)
RETRY_WAITS = (15, 60)    # 알림 서비스가 잠깐 안 될 때(시간 초과·429·5xx) 다시 보내기 전에 기다리는 초
MEAL_KEY = re.compile(r"^\d{8}-\d$")
MEAL_ALL = "".join(s[0] for s in PUSH_SLOTS)   # "123". 끼니를 고른 적이 없는 기기는 모든 끼니를 받음
MAX_SUBS = 3000           # 급식 알림을 받을 수 있는 기기 수 (학교 전체 인원의 몇 배)
SEND_WORKERS = 16         # 한꺼번에 보내는 기기 수. 알림 서비스에 넘기는 일만 하므로 많을수록 모두에게 거의 동시에 감
PRE_MIN = 5               # 알림 몇 분 전부터 그 끼니 메뉴를 미리 받아 둘지 (정각에는 전국의 급식 알림이 몰려 나이스가 느려지기 쉬움)
PRE = {}         # "날짜-끼니" -> (받은 때, 메뉴 목록 또는 급식이 없으면 None): 미리 받아 둔 메뉴
REJECT = {}      # 알림 서비스 주소가 PUSH_HOSTS 에 없어서 받지 못한 구독: 서비스 이름 -> 횟수 (새 브라우저를 PUSH_HOSTS 에 더할지 볼 때)


def push_on():
    return PUSH_LIB and bool(NEIS_KEY)


def push_secret(tag):
    return hashlib.sha256((tag + ":" + NEIS_KEY).encode()).digest()


def vapid_keys():
    if "keys" not in VAPID_CACHE:
        n = int.from_bytes(push_secret("vapid"), "big") % (2 ** 255) + 1
        key = ec.derive_private_key(n, ec.SECP256R1())
        raw = base64.urlsafe_b64encode(n.to_bytes(32, "big")).decode().rstrip("=")
        pub = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        VAPID_CACHE["keys"] = (raw, base64.urlsafe_b64encode(pub).decode().rstrip("="))
    return VAPID_CACHE["keys"]


def vapid_header(endpoint):
    # 알림 서비스(주소의 앞부분)마다 VAPID 서명을 한 번 만들어 6시간 동안 다시 씀(유효 기간 12시간).
    # 애플은 서명(JWT)을 한 시간에 한 번보다 자주 바꾸지 말고 유효 기간은 하루를 넘기지 말라고 함
    p = urlparse(endpoint)
    aud = p.scheme + "://" + p.netloc
    now = time.time()
    with PUSH_LOCK:
        hit = VAPID_CACHE.get(aud)
        if hit and now - hit[0] < 6 * 3600:
            return hit[1]
        if "signer" not in VAPID_CACHE:
            VAPID_CACHE["signer"] = Vapid.from_string(private_key=vapid_keys()[0])
        hdr = VAPID_CACHE["signer"].sign({"sub": "https://" + PUSH_HOST, "aud": aud, "exp": int(now) + 12 * 3600})
        VAPID_CACHE[aud] = (now, hdr)
        return hdr


def fernet():
    return Fernet(base64.urlsafe_b64encode(push_secret("blob")))


def push_session():
    # 일꾼마다 연결을 하나씩 두고 다시 씀(알림 서비스와의 연결을 매번 새로 맺지 않음)
    s = getattr(PUSH_TLS, "s", None)
    if s is None:
        s = PUSH_TLS.s = requests.Session()
    return s


def push_service_ok(host):
    host = (host or "").lower()
    return any(host == h.lstrip(".") or (h.startswith(".") and host.endswith(h)) for h in PUSH_HOSTS)


def push_endpoint_ok(ep):
    # 보안(12/7): "https://나쁜곳#.push.apple.com" · "https://나쁜곳?.push.apple.com" · "https://x@..." 처럼 꾸며
    # 서버가 엉뚱한 곳으로 요청을 보내게(SSRF) 하지 못하게, 주소를 제대로 풀어서 진짜 받는 곳(hostname)만 본다
    try:
        u = urlparse(ep)
    except Exception:
        return False
    return (u.scheme == "https" and bool(u.hostname) and u.netloc.lower() == u.hostname and not u.fragment
            and push_service_ok(u.hostname) and "\\" not in ep and not re.search(r"\s", ep))


def valid_sub(s):
    try:
        ep = s["endpoint"]
        if not push_endpoint_ok(ep):
            old = ep.split("/")[2] if ep.count("/") >= 2 else ""
            if ep.startswith("https://") and any(old.endswith(h) for h in PUSH_HOSTS):   # 예전 검사는 통과했을 꾸민 주소
                sec_note("forge", "알림 구독 주소를 꾸며 서버가 다른 곳으로 요청을 보내게 하려 함: " + ep[:120])
            return False
        return len(ep) < 1000 and len(s["keys"]["p256dh"]) < 200 and len(s["keys"]["auth"]) < 100
    except Exception:
        return False


def unknown_service(s):
    """구독을 받지 못한 까닭이 '목록에 없는 알림 서비스'이면 그 서비스 이름(예: 어떤 브라우저의 알림 서버), 아니면 "" """
    try:
        ep = str(s.get("endpoint") or "")
        host = (urlparse(ep).hostname or "")[:80]
    except Exception:
        return ""
    if not ep.startswith("https://") or not host or push_service_ok(host):
        return ""
    with PUSH_LOCK:
        if host in REJECT or len(REJECT) < 50:
            REJECT[host] = REJECT.get(host, 0) + 1
    return host


def clean_sub(s, t=None):
    r = {"endpoint": s["endpoint"], "keys": {"p256dh": s["keys"]["p256dh"], "auth": s["keys"]["auth"]}}
    if num(t):
        r["t"] = num(t)
    return r


def num(v):
    try:
        return int(v or 0)
    except (TypeError, ValueError):
        return 0


def pick_of(v):
    """기기가 고른 끼니를 정리함: 급식 코드(1 아침 · 2 점심 · 3 저녁)를 차례대로 담은 글자("2", "12" …). 잘못되었거나 비었으면 None"""
    if not isinstance(v, str) or not 0 < len(v) <= 10 or any(c not in MEAL_ALL for c in v):
        return None
    return "".join(c for c in MEAL_ALL if c in v)


def pick_get(rec):
    # 이 기기가 받을 끼니 (고른 적이 없으면 모든 끼니)
    return pick_of(rec.get("m")) or MEAL_ALL


def copy_pick(dst, src):
    # src 에 적힌 끼니 고르기(m, 고른 때 mt)를 dst 로 옮김. 고른 적이 없으면 그대로 둠
    m = pick_of(src.get("m"))
    if m:
        dst["m"], dst["mt"] = m, num(src.get("mt"))


def hour_text(h):
    hh, mm = int(h), int(round((h - int(h)) * 60))
    return str(hh - 12 if hh > 12 else hh) + "시" + (f" {mm}분" if mm else "")


def pick_text(m, sep=" · "):
    """고른 끼니와 시각을 글로: "아침 7시 · 점심 11시" """
    return sep.join(s[1] + " " + hour_text(s[2]) for s in PUSH_SLOTS if s[0] in m)


def ep_id(ep):
    return hashlib.sha256(str(ep).encode("utf-8")).hexdigest()[:24]


def is_gone(ep, t=0):
    # 끝난 주소로 적힌 뒤에 다시 살아 있다고 확인된 적이 없으면 True
    g = GONE.get(ep_id(ep))
    return g is not None and g >= num(t)


def forget(ep, store=None):
    # 끝난 주소: 목록에서 지우고 '끝난 주소'로 적어 둠
    with PUSH_LOCK:
        (SUBS if store is None else store).pop(ep, None)
        GONE[ep_id(ep)] = int(time.time())


def push_state():
    day = today().strftime("%Y%m%d")
    for k in [k for k in SENT if not k.startswith(day)]:
        del SENT[k]
    for k in [k for k in QSENT if not k.startswith(day)]:
        del QSENT[k]
    for k in [k for k in NOMEAL if not k.startswith(day)]:
        del NOMEAL[k]
    old = int(time.time()) - GONE_DAYS * 86400
    for k in [k for k, t in GONE.items() if t < old]:
        del GONE[k]
    state = {"subs": [SUBS[k] for k in sorted(SUBS)], "sent": sorted(SENT)}
    if QSUBS:   # 울곽 퀴즈 알림으로 이은 휴대폰 (없으면 넣지 않음)
        state["quiz"] = [QSUBS[k] for k in sorted(QSUBS)]
    if GONE:
        state["gone"] = dict(GONE)
    if TT_USERS:   # 챗봇 시간표: 사용자(해시)별로 고른 학년·반
        state["tt"] = dict(TT_USERS)
    cal = caledit.state()
    if cal:        # /cal/edit 에서 고친 학사일정 (고친 적 없으면 넣지 않음)
        state["cal"] = cal
    return json.dumps(state, sort_keys=True, separators=(",", ":"))


PUSH_LOG = []    # 최근 전송 결과 (어디로 보냈는지는 적지 않고 성공·실패 이유만 적음). /api/push/status 에서 확인


def push_note(title, result):
    with PUSH_LOCK:
        PUSH_LOG.append({"time": datetime.now(KST).strftime("%m-%d %H:%M:%S"), "title": title, "result": result})
        del PUSH_LOG[:-40]
    print("[알림]", title, result)


def note_last(eid, payload, result):
    # 끼니 알림만 기기별로 기억함 (앱 화면의 '마지막 알림' 표시용)
    k = str(payload.get("k") or "")
    if not MEAL_KEY.match(k):
        return
    now = time.time()
    with PUSH_LOCK:
        LAST[eid] = {"k": k, "w": payload.get("w", ""), "s": int(now), "ts": now, "r": result, "a": 0}
        if len(LAST) > 6000:
            for x in sorted(LAST, key=lambda x: LAST[x]["s"])[:1000]:
                del LAST[x]


def last_view(last):
    if not last:
        return None
    d = datetime.fromtimestamp(last["s"], KST)
    return {"day": f"{d.month}월 {d.day}일", "w": last.get("w", ""), "at": d.strftime("%H:%M"), "r": last["r"], "seen": bool(last.get("a"))}


def send_push(sub, payload, store=None, ttl=3600, topic=None, quiet=False):
    """한 기기에 알림 하나를 보냄. 돌려주는 값: "ok" | "gone"(끝난 주소라 지움) | "retry"(잠깐 문제, 다시 보낼 만함) | "fail" """
    service = sub["endpoint"].split("/")[2]
    title = payload.get("title", "")
    try:
        headers = dict(vapid_header(sub["endpoint"]))
        headers["Urgency"] = "high"
        if topic:
            headers["Topic"] = topic   # 휴대폰이 꺼져 있는 동안 쌓인 같은 종류 알림은 마지막 것만 받게 함
        r = WebPusher(clean_sub(sub), requests_session=push_session()).send(
            json.dumps(payload, ensure_ascii=False).encode("utf-8"), headers, ttl=ttl, timeout=10)
        code, text = r.status_code, (r.text or "").strip()[:120]
    except Exception as e:
        code, text = 0, repr(e)[:120]
    if code in (200, 201, 202):
        result = "ok"
    elif code in (404, 410):
        result = "gone"
        forget(sub["endpoint"], store)   # 브라우저에서 알림을 끄거나 지운 구독. 다시 살아나지 않게 적어 둠
    elif code == 0 or code == 429 or code >= 500:
        result = "retry"
    else:
        result = "fail"
    note_last(ep_id(sub["endpoint"]), payload, result)
    if result == "ok":
        if not quiet:
            push_note(title, "성공 (" + service + ")")
    elif result == "gone":
        push_note(title, "끝난 주소라 지움 " + str(code) + " (" + service + ")")
    else:
        push_note(title, "실패 " + (str(code) + " " if code else "") + "(" + service + ") " + text)
    return result


def send_batch(jobs, label, store=None, ttl=3600, topic=None, stat=None):
    """여러 기기에 한꺼번에(SEND_WORKERS 대씩 동시에) 보냄. 잠깐 실패한 것은 15초·60초 뒤에 다시 보내 봄.
    stat 에는 보낸 결과와, 모든 기기를 알림 서비스에 넘기기까지 걸린 초(sec)를 적음 (한 대씩 차례로 보내지 않는다는 확인용)"""
    count = {"ok": 0, "gone": 0, "fail": 0}
    todo = list(jobs)
    t0 = time.time()
    with PUSH_LOCK:
        TICK["sending"] += 1
    try:
        for i in range(len(RETRY_WAITS) + 1):
            if not todo:
                break
            if i:
                time.sleep(RETRY_WAITS[i - 1])
            with ThreadPoolExecutor(max_workers=min(SEND_WORKERS, len(todo))) as ex:
                res = list(ex.map(lambda j: send_push(j[0], j[1], store, ttl, topic, quiet=True), todo))
            again = []
            for job, r in zip(todo, res):
                if r == "retry":
                    again.append(job)
                else:
                    count[r] += 1
            todo = again
            if stat is not None:
                with PUSH_LOCK:
                    stat.update(ok=count["ok"], gone=count["gone"], fail=count["fail"] + len(todo))
                    if not i:
                        stat["sec"] = round(time.time() - t0, 2)
        count["fail"] += len(todo)
    finally:
        with PUSH_LOCK:
            TICK["sending"] -= 1
    msg = "보냄 " + str(count["ok"]) + " / " + str(len(jobs))
    if count["gone"]:
        msg += " · 끝난 주소 " + str(count["gone"]) + "개 지움"
    if count["fail"]:
        msg += " · 실패 " + str(count["fail"])
    push_note(label, msg)
    return count


def merge_blob(text, source=""):
    # 보관 묶음을 지금 목록에 합침(합집합). 끝난 주소는 되살리지 않고, 이미 끝난 것으로 적힌 주소는 지금 목록에서도 지움
    lines = text.strip().split("\n")
    data = json.loads(fernet().decrypt(lines[-1].encode()).decode())
    with PUSH_LOCK:
        for h, t in (data.get("gone") or {}).items():
            try:
                t = int(t)
            except (TypeError, ValueError):
                continue
            if isinstance(h, str) and len(h) <= 64 and t > GONE.get(h, -1):
                GONE[h] = t
        for store in (SUBS, QSUBS):
            for ep in [ep for ep, s in store.items() if is_gone(ep, s.get("t"))]:
                del store[ep]
        for s in data.get("subs", []):
            if not valid_sub(s) or is_gone(s["endpoint"], s.get("t")):
                continue
            cur = SUBS.get(s["endpoint"])
            if cur is None:
                if len(SUBS) < MAX_SUBS:
                    rec = clean_sub(s, s.get("t"))
                    copy_pick(rec, s)
                    SUBS[s["endpoint"]] = rec
                continue
            if num(s.get("t")) > num(cur.get("t")):
                cur["t"] = num(s["t"])
            # 끼니 고르기: 지금 것이 고른 적이 없거나, 묶음 쪽이 나중에 고른 것이면 묶음 것으로 (서버가 바뀌는 사이에 고친 것이 사라지지 않게)
            if pick_of(s.get("m")) and (not pick_of(cur.get("m")) or num(s.get("mt")) > num(cur.get("mt"))):
                copy_pick(cur, s)
        for k in data.get("sent", []):
            SENT[str(k)] = True
        sec_merge(data.get("sec"))
        caledit.merge(data.get("cal"))   # 고친 학사일정: 나중에 고친 쪽이 이김
        tt = data.get("tt")
        if isinstance(tt, dict):   # 지금 서버에서 새로 고른 반이 보관된 것보다 앞섬
            for h, v in tt.items():
                if isinstance(h, str) and len(h) <= 40 and isinstance(v, str) and TT_PAT.match(v) and len(TT_USERS) < TT_USERS_MAX:
                    TT_USERS.setdefault(h, v)
        for s in data.get("quiz", []):   # 울곽 퀴즈 알림. 지금 서버에 있는 것(새로 이은 번호)이 보관된 것보다 앞섬
            pid = str(s.get("p") or "")
            if valid_sub(s) and QUIZ_ID.match(pid) and len(QSUBS) < 3000 and not is_gone(s["endpoint"], s.get("t")):
                QSUBS.setdefault(s["endpoint"], quiz_rec(s, pid, s.get("t"), s.get("a")))
        if source:
            BACKUP.update(ok=True, at=datetime.now(KST).strftime("%m-%d %H:%M:%S"))
            BACKUP["from"] = source
        return len(SUBS)


def meal_menu(day, code):
    """끼니 알림용 급식 조회(저장해 둔 답을 쓰지 않음). 메뉴 목록, 또는 그 끼니 급식이 없으면 None. 나이스 오류면 예외"""
    q = {"Type": "json", "pIndex": 1, "pSize": 100, "ATPT_OFCDC_SC_CODE": ATPT_CODE, "SD_SCHUL_CODE": school_code(), "MLSV_YMD": day}
    if NEIS_KEY:
        q["KEY"] = NEIS_KEY
    data = requests.get("https://open.neis.go.kr/hub/mealServiceDietInfo", params=q, timeout=10).json()
    box = data.get("mealServiceDietInfo")
    if box:
        rows = box[1].get("row", []) if len(box) > 1 else []
        for row in rows:
            if str(row.get("MMEAL_SC_CODE")) == code:
                return menu_items(row.get("DDISH_NM")) or None
        return None
    res = (data.get("RESULT") or {}).get("CODE", "")
    if res == "INFO-200":   # 해당하는 데이터가 없음
        return None
    raise RuntimeError("나이스 " + (res or "응답 이상"))


def wants(code):
    # 이 끼니(급식 코드)를 고른 기기들 (PUSH_LOCK 안에서 부를 것)
    return [s for s in SUBS.values() if code in pick_get(s)]


def meal_prefetch(now=None):
    # 알림 PRE_MIN 분 전부터 그 끼니 메뉴를 미리 받아 둠. 정각에는 받아 둔 메뉴로 곧바로 보냄
    # (받아 둔 것이 없거나 '급식 없음'이었으면 정각에 나이스에 다시 물어봄)
    now = now or datetime.now(KST)
    mins = now.hour * 60 + now.minute
    slot = next((s for s in PUSH_SLOTS if round(s[2] * 60) - PRE_MIN <= mins < round(s[2] * 60)), None)
    if not slot:
        return None
    day = now.strftime("%Y%m%d")
    key = day + "-" + slot[0]
    with PUSH_LOCK:
        hit = PRE.get(key)
        if SENT.get(key) or (hit and (hit[1] or time.time() - hit[0] < 150)) or not wants(slot[0]):
            return None
    try:
        menu = meal_menu(day, slot[0])
    except Exception as e:
        print("[알림] 메뉴 미리 받기 실패 (정각에 다시 물어봄)", repr(e))
        return None
    with PUSH_LOCK:
        for k in [k for k in PRE if not k.startswith(day)]:
            del PRE[k]
        PRE[key] = (time.time(), menu)
    return menu


def meal_push_tick(now=None):
    # 지금이 알림 시간이면 그 끼니를 고른 기기 모두에 그 끼니 급식을 한 번만 보냄.
    # 받을 기기가 없거나 급식 조회에 실패하면 다음 1분에 다시 시도함
    now = now or datetime.now(KST)
    h = now.hour + now.minute / 60
    slot = next((s for s in PUSH_SLOTS if s[2] <= h < s[3]), None)
    if not slot:
        return {"ok": True, "sent": 0, "why": "알림 시간이 아님"}
    day = now.strftime("%Y%m%d")
    key = day + "-" + slot[0]
    with PUSH_LOCK:
        if SENT.get(key):
            return {"ok": True, "sent": 0, "why": "이미 보냄"}
        if not wants(slot[0]):
            return {"ok": True, "sent": 0, "why": "이 끼니를 고른 기기 없음"}
        if TICK["busy"]:
            return {"ok": True, "sent": 0, "why": "보내는 중"}
        if not BACKUP["ok"] and h < slot[2] + 0.34:
            return {"ok": True, "sent": 0, "why": "보관된 구독을 읽는 중"}   # 일부에게만 보내고 끝나는 것을 막으려고 20분까지 기다림
        if key in NOMEAL and time.time() - NOMEAL[key] < 240:
            return {"ok": True, "sent": 0, "why": "급식 없음(잠시 뒤 다시 확인)"}
        if time.time() - TICK["neis"] < 40:
            return {"ok": True, "sent": 0, "why": "잠시 뒤 다시"}
        TICK["busy"], TICK["neis"] = True, time.time()
        pre = PRE.get(key)
    try:
        if pre and pre[1] and time.time() - pre[0] < 20 * 60:
            menu = pre[1]   # 몇 분 전에 미리 받아 둔 메뉴
        else:
            try:
                menu = meal_menu(day, slot[0])
            except Exception as e:
                print("[알림] 급식 조회 실패", repr(e))
                return {"ok": False, "why": "급식 조회 실패"}
        with PUSH_LOCK:
            if SENT.get(key):
                return {"ok": True, "sent": 0, "why": "이미 보냄"}
            if not menu:
                if key not in NOMEAL:   # 나이스가 잠깐 비어 있는 경우도 있어서 4분 뒤에 한 번 더 봄
                    NOMEAL[key] = time.time()
                    return {"ok": True, "sent": 0, "why": "급식 없음(잠시 뒤 다시 확인)"}
                SENT[key] = True
                SLOTS.append({"k": key, "n": slot[1], "at": now.strftime("%m-%d %H:%M:%S"), "to": 0, "ok": 0, "gone": 0, "fail": 0, "seen": 0, "why": "급식 없음"})
                del SLOTS[:-12]
                return {"ok": True, "sent": 0, "why": "급식 없음"}
            SENT[key] = True
            targets = wants(slot[0])   # 이 끼니를 고른 기기만 (나이스를 묻는 사이에 바뀐 것까지 반영)
            stat = {"k": key, "n": slot[1], "at": now.strftime("%m-%d %H:%M:%S"), "to": len(targets), "ok": 0, "gone": 0, "fail": 0, "seen": 0}
            SLOTS.append(stat)
            del SLOTS[:-12]
        payload = {"title": "오늘 " + slot[1] + " 급식", "body": ", ".join(menu), "tag": "meal-" + key, "url": "/#meal", "k": key, "w": slot[1], "at": int(time.time())}   # at: 보낸 때(휴대폰이 늦게 받으면 화면에 그렇다고 적음)
        threading.Thread(target=send_batch, args=([(s, payload) for s in targets], payload["title"]),
                         kwargs={"ttl": MEAL_TTL, "topic": "meal", "stat": stat}, daemon=True).start()
        return {"ok": True, "sent": len(targets)}
    finally:
        with PUSH_LOCK:
            TICK["busy"] = False


def restore_from_github():
    # 저장소에 보관된 묶음을 읽어 합침. 주소 뒤의 t 는 깃허브가 잠깐 저장해 둔 예전 묶음을 받지 않으려고 붙임
    try:
        r = requests.get(PUSH_BACKUP_URL, params={"t": int(time.time())}, timeout=15)
        if r.status_code == 404:
            BACKUP.update(ok=True, at=datetime.now(KST).strftime("%m-%d %H:%M:%S"))
            BACKUP["from"] = "보관된 것 없음"
            return
        r.raise_for_status()
        if not r.text.strip():
            BACKUP.update(ok=True, at=datetime.now(KST).strftime("%m-%d %H:%M:%S"))
            BACKUP["from"] = "보관된 것 없음"
            return
        print("[알림] 보관된 구독 복구:", merge_blob(r.text, "github"), "명 · 울곽 퀴즈", len(QSUBS), "대 · 끝난 주소", len(GONE), "개")
    except InvalidToken:
        print("[알림] 보관된 구독을 풀지 못함 (NEIS_KEY 가 바뀌었으면 모두 다시 구독해야 함)")
        BACKUP.update(ok=True, at=datetime.now(KST).strftime("%m-%d %H:%M:%S"))
        BACKUP["from"] = "풀지 못함"
    except Exception as e:
        print("[알림] 구독 복구 실패 (곧 다시 시도)", repr(e))


def push_keeper():
    # 서버가 켜져 있는 동안 계속 도는 일꾼
    KEEPER["on"] = True
    restore_from_github()
    RESTORED.set()
    n = 0
    while True:
        try:
            meal_prefetch()
        except Exception as e:
            print("[알림] 메뉴 미리 받기 오류", repr(e))
        try:
            if not BACKUP["ok"] and n % 3 == 2:
                restore_from_github()
            meal_push_tick()
            if SELF_URL and n % 10 == 0:
                requests.get(SELF_URL + "/status", timeout=20)   # 15분 동안 아무도 안 쓰면 잠드는 것을 막음
        except Exception as e:
            print("[알림] 일꾼 오류", repr(e))
        n += 1
        time.sleep(61 - time.time() % 60)   # 매분 1초 무렵에 깨어남 (7:00:01 에 보내도록)


def handoff():
    # 서버가 꺼질 때(새 배포·재시작) 지금 묶음을 새 서버에 넘겨줌. 보관 묶음은 한 시간쯤 늦을 수 있어서, 그사이 새로 켠 사람의 구독이 사라지지 않게 함
    if not (push_on() and SELF_URL):
        return
    end = time.time() + 22   # Render 는 30초 뒤에 강제로 끄므로 그 안에 끝냄
    while TICK["sending"] and time.time() < end - 16:   # 보내는 중이던 알림은 조금 기다려 마저 보냄
        time.sleep(0.5)
    with PUSH_LOCK:
        if not SUBS and not QSUBS and not GONE and not SEC_LOG and not TT_USERS and not caledit.has_data():
            return
        st = json.loads(push_state())
        with SEC_LOCK:
            # 보안 기록도 새 서버에 넘김 (게시판이 아직 못 가져간 기록이 재시작으로 사라지지 않게, 12/7)
            # 게시판이 이미 가져간 기록은 넘기지 않음: 넘기면 새 서버가 새 번호를 매겨 게시판 시트에 같은 기록이 또 쌓임 (12/21)
            st["sec"] = [e for e in SEC_LOG if e["i"] > SEC_PULLED[0]][-500:]
        text = "handoff\n" + fernet().encrypt(json.dumps(st, ensure_ascii=False).encode()).decode() + "\n"
    while time.time() < end - 1:
        try:
            r = requests.post(SELF_URL + "/api/push/restore?from=" + INSTANCE, data=text.encode(),
                              headers={"Content-Type": "text/plain"}, timeout=min(6, end - time.time()))
            j = r.json() if r.status_code == 200 else {}
            if j.get("ok") and j.get("me") != INSTANCE:
                print("[알림] 새 서버에 구독을 넘겨줌:", j.get("subs"), "명")
                return
        except Exception:
            pass
        time.sleep(1.5)
    print("[알림] 새 서버에 구독을 넘겨주지 못함 (보관 묶음에서 복구됨)")


def json_body():
    # 보낸 JSON 이 객체가 아니면(목록·글자 등) 빈 것으로 봄
    d = request.get_json(silent=True)
    return d if isinstance(d, dict) else {}


@app.route("/sw.js", methods=["GET"])
def sw():
    return SW, 200, {"Content-Type": "application/javascript; charset=utf-8", "Cache-Control": "no-cache"}


@app.route("/api/push/key", methods=["GET"])
def push_key():
    if not push_on():
        return jsonify({"on": False})
    return jsonify({"on": True, "key": vapid_keys()[1], "slots": [[s[1], s[2]] for s in PUSH_SLOTS],
                    "meals": [{"c": s[0], "n": s[1], "t": hour_text(s[2])} for s in PUSH_SLOTS]})


@app.route("/api/push/subscribe", methods=["POST"])
def push_subscribe():
    # 앱 화면이 열릴 때마다(그리고 새로 구독할 때) 부름. fresh = 방금 새로 만든 구독, hello = 사용자가 직접 켬(확인 알림을 보냄)
    # m = 이 기기에서 고른 끼니("12" 등), set = 사용자가 끼니를 바꿨으니 서버에 적힌 것을 m 으로 바꾸라는 뜻.
    # set 이 없으면 서버에 적힌 것을 그대로 두고 돌려줌(화면이 그것을 이 기기의 값으로 삼음). 단 서버에 고른 것이 없으면 m 을 적음
    s = json_body()
    if not push_on() or not valid_sub(s):
        bad = unknown_service(s)
        return jsonify({"ok": False, "why": "service"} if bad else {"ok": False}), 400
    ep, now = s["endpoint"], int(time.time())
    eid = ep_id(ep)
    fresh = bool(s.get("fresh") or s.get("hello"))
    want = pick_of(s.get("m"))
    with PUSH_LOCK:
        if not fresh and eid in GONE:
            return jsonify({"ok": False, "gone": True})   # 이 기기의 구독은 끝났음 → 화면이 새로 구독함
        cur = SUBS.get(ep)
        if cur is None and len(SUBS) >= MAX_SUBS:
            return jsonify({"ok": False, "full": True}), 400
    if cur is None and not sec_newsub_ok():
        return jsonify({"ok": False, "why": "잠시 뒤에 다시"}), 429
    with PUSH_LOCK:
        cur = SUBS.get(ep)
        prev = None
        if fresh:
            GONE.pop(eid, None)
            old = str(s.get("old") or "")
            if old and old != ep and old in SUBS:   # 브라우저가 구독을 바꿈: 예전 주소는 끝난 것으로
                prev = SUBS.pop(old)
                GONE[ep_id(old)] = now
        new = cur is None
        rec = clean_sub(s, now if (new or fresh or not cur.get("t")) else cur["t"])
        if want and (s.get("set") or new or not pick_of(cur.get("m"))):
            rec["m"], rec["mt"] = want, now      # 이 기기에서 고른 끼니
        elif not new:
            copy_pick(rec, cur)                  # 서버에 적힌 것을 그대로
        elif prev is not None:
            copy_pick(rec, prev)                 # 브라우저가 구독을 바꿈(서비스 워커가 알려 줌): 예전 구독에서 고른 끼니를 이어받음
        SUBS[ep] = rec
        last = last_view(LAST.get(eid))
    m = pick_get(rec)
    if new and s.get("hello"):   # 방금 알림을 켠 사람에게는 잘 켜졌는지 바로 알 수 있게 한 번 보내 줌
        hello = {"title": "급식 알림이 켜졌어요", "body": "급식이 있는 날 " + pick_text(m, ", ") + "에 알려 드릴게요.", "tag": "hello", "url": "/#meal"}
        threading.Thread(target=send_push, args=(rec, hello), daemon=True).start()
    out = {"ok": True, "known": not new, "m": m}
    if last:
        out["last"] = last
    return jsonify(out)


@app.route("/api/push/unsubscribe", methods=["POST"])
def push_unsubscribe():
    s = json_body()
    ep = str(s.get("endpoint") or "")
    if ep.startswith("https://") and len(ep) < 1000:
        forget(ep)
    return jsonify({"ok": True})


@app.route("/api/push/test", methods=["POST"])
def push_test():
    s = json_body()
    ep = str(s.get("endpoint") or "")
    with PUSH_LOCK:
        sub = SUBS.get(ep)
        gone = bool(ep) and ep_id(ep) in GONE
    if not push_on() or not sub:
        return jsonify({"ok": False, "gone": gone}), (200 if gone else 400)
    if not quiz_rate("m:" + ep, 10):
        return jsonify({"ok": False, "why": "잠시 뒤에 다시"}), 429
    body = "이 기기로 급식 알림이 잘 와요. 급식이 있는 날 " + pick_text(pick_get(sub), ", ") + "에 알려 드릴게요."
    r = send_push(sub, {"title": "급식 알림 시험", "body": body, "tag": "test", "url": "/#meal"})
    return jsonify({"ok": r == "ok", "gone": r == "gone"})


@app.route("/api/push/ack", methods=["POST"])
def push_ack():
    # 서비스 워커가 끼니 알림을 받으면 알려 줌 → 기기까지 도착한 수와, 알림 서비스에 넘긴 뒤 기기에 닿기까지 걸린 초(lat)를 셈 (상태 확인용)
    d = json_body()
    ep, k = str(d.get("endpoint") or ""), str(d.get("k") or "")
    if ep and MEAL_KEY.match(k):
        now = time.time()
        with PUSH_LOCK:
            last = LAST.get(ep_id(ep))
            if last and last["k"] == k and not last["a"]:
                last["a"] = int(now)
                st = next((x for x in SLOTS if x["k"] == k), None)
                if st:
                    st["seen"] += 1
                    lat = st.setdefault("lat", [])
                    if last.get("ts") and len(lat) < 500:
                        lat.append(round(max(0.0, now - last["ts"]), 1))
    return "", 204


@app.route("/api/push/status", methods=["GET"])
def push_status():
    with PUSH_LOCK:
        svc, meals, picks = {}, {s[1]: 0 for s in PUSH_SLOTS}, {}
        for ep, rec in SUBS.items():
            host = ep.split("/")[2]
            svc[host] = svc.get(host, 0) + 1
            m = pick_get(rec)
            name = "·".join(s[1] for s in PUSH_SLOTS if s[0] in m)
            picks[name] = picks.get(name, 0) + 1
            for s in PUSH_SLOTS:
                if s[0] in m:
                    meals[s[1]] += 1
        slots = []
        for x in SLOTS[-10:]:
            y = dict(x)
            if y.get("lat"):
                y["lat"] = sorted(y["lat"])   # 기기마다 알림 서비스에 넘긴 뒤 닿기까지 걸린 초 (작은 것부터)
            slots.append(y)
        out = {"on": push_on(), "now": datetime.now(KST).strftime("%m-%d %H:%M:%S"), "started": STARTED,
               "subs": len(SUBS), "meals": meals, "picks": picks, "services": svc, "gone": len(GONE), "sent": sorted(SENT),
               "slots": slots, "quiz": len(QSUBS), "qsent": len(QSENT),
               "backup": {"restored": BACKUP["from"] or "아직", "at": BACKUP["at"], "saved": BACKUP["saved"]},
               "log": PUSH_LOG[-30:]}
        if REJECT:
            out["rejected"] = dict(REJECT)   # 목록에 없는 알림 서비스라 받지 못한 구독 (브라우저 종류 확인용)
    return jsonify(out), 200, {"Cache-Control": "no-store"}


@app.route("/api/push/blob", methods=["GET"])
def push_blob():
    # GitHub Actions 가 받아 가서 보관함. 켜진 뒤 보관 묶음을 아직 못 읽었으면 내주지 않음(일부만 든 묶음으로 보관본을 덮어쓰지 않게)
    if not push_on() or not BACKUP["ok"]:
        return "", 200, {"Content-Type": "text/plain"}
    with PUSH_LOCK:
        state = push_state()
        BACKUP["saved"] = datetime.now(KST).strftime("%m-%d %H:%M:%S")
        if not SUBS and not SENT and not QSUBS and not GONE and not TT_USERS and not caledit.has_data():
            return "", 200, {"Content-Type": "text/plain"}
        h = hashlib.sha256(state.encode()).hexdigest()[:16]
        if LAST_BLOB["hash"] != h:
            LAST_BLOB["hash"] = h
            LAST_BLOB["text"] = h + "\n" + fernet().encrypt(state.encode()).decode() + "\n"
        return LAST_BLOB["text"], 200, {"Content-Type": "text/plain", "Cache-Control": "no-store"}


@app.route("/api/push/restore", methods=["POST"])
def push_restore():
    # GitHub Actions(from=actions) 또는 꺼지는 예전 서버(from=그 서버 번호)가 묶음을 돌려줌
    if not push_on():
        return jsonify({"ok": False}), 400
    src = request.args.get("from", "")[:40]
    try:
        n = merge_blob(request.get_data(as_text=True), "actions" if src == "actions" else ("예전 서버" if src else "post"))
    except (InvalidToken, ValueError, IndexError, KeyError, TypeError, AttributeError):
        return jsonify({"ok": False}), 400
    return jsonify({"ok": True, "subs": n, "me": INSTANCE})


@app.route("/cron/meal-push", methods=["GET"])
def cron_meal_push():
    if not push_on():
        return jsonify({"ok": False})
    return jsonify(meal_push_tick())


# ---------- 울곽 퀴즈 알림 (웹 푸시) ----------
# 게시판의 울곽 퀴즈에서 '휴대폰 알림'에 동의한 사람이 /quiz/?p=번호 페이지를 열어 이 휴대폰을 이음(알림 허용).
# 급식 알림과는 따로 구독함(서비스 워커 /quiz/sw.js, 범위 /quiz/). 계정은 받지 않고 퀴즈가 만든 번호(p, 22글자)만 둠.
# 알림 시각이 되면 게시판이 '오늘 아직 안 한 사람'의 번호·이어 온 날 수·복습할 문제 수를 /api/quiz/push 로 보내 주고, 이 서버는 그 번호로 이은 휴대폰에 보냄.
# 번호는 그 학생과 게시판만 알고, 보내는 글은 이 서버가 정한 것(quiz_text)뿐이며, 알림 시각에만 한 번씩 받으므로 따로 비밀 열쇠를 두지 않음.

QSUBS = {}       # endpoint -> {"endpoint", "keys", "p": 번호, "t": 이은 때}
QSENT = {}       # "날짜-때-번호" -> True (게시판이 다시 보내도 같은 알림을 두 번 보내지 않기 위함)
QTRY = {}        # 시험 알림을 보낸 때 (너무 자주 못 보내게)
QUIZ_ID = re.compile(r"^[A-Za-z0-9_-]{16,40}$")
RESTORED = threading.Event()   # 서버가 켜진 뒤 보관된 구독을 다 읽었는지 (그 전에 온 알림 요청은 잠깐 기다림)
KEEPER = {}                    # 일꾼(push_keeper)이 돌고 있는지


def quiz_rec(s, pid, t=None, app=False):
    r = clean_sub(s)
    r["p"] = pid
    if app:   # 울곽 퀴즈 앱 안에서 바로 이은 기기 (누르면 앱으로 열림). 없으면 예전 /quiz/ 페이지에서 이은 기기
        r["a"] = 1
    r["t"] = int(t or time.time())
    return r


def quiz_devices(pid):
    return [r for r in list(QSUBS.values()) if r.get("p") == pid]


def quiz_wait():
    if KEEPER.get("on"):
        RESTORED.wait(20)


QUIZ_MOODS = ("happy", "fire", "cool", "plead", "sad", "cry", "angry", "sleepy", "peek", "shield", "ghost")
QUIZ_MILE = (7, 14, 30, 50, 100, 150, 200, 300, 365, 500, 1000)


def quiz_pick(seed, opts):
    return opts[zlib.crc32(seed.encode("utf-8")) % len(opts)]


def quiz_text(slot, keep, due, day, shields=None, saved=False, gap=0, lost=0, pid=""):
    """알림 글 (제목, 내용, 표정). 시간이 갈수록(아침 → 저녁 → 밤), 안 온 날이 길수록 듀공이 점점 드라마틱해짐.
    keep = 어제까지 이어 온 날 수(오늘 하면 keep+1일째), due = 복습할 문제 수, shields = 남은 실드 수(모르면 None), saved = 어제를 실드가 지켜 줬는지,
    gap = 마지막으로 레슨을 한 뒤 지난 날 수(0 = 처음이거나 모름), lost = 끊긴 연속 일수. 표정은 QUIZ_MOODS 가운데 하나(/quiz/m/표정.png)
    학생에게 상처 주는 말은 쓰지 않음: 듀공이 혼자 서운해하고 오버할 뿐, 학생을 탓하거나 겁주지 않음"""
    pick = lambda opts: quiz_pick(day + slot + pid, opts)
    sh = shields if isinstance(shields, int) else None
    nxt = keep + 1
    rv = f" 복습할 문제 {due}개도 같이 기다려요." if due else ""
    if slot == "am":
        if keep and saved:
            return pick([
                (f"🛡️ 어젯밤 듀공이 몰래 실드를 썼어요", f"{keep}일 기록은 무사해요. 대신 깃털이 좀 빠졌어요… 오늘은 직접 지켜 줄 거죠?"),
                (f"🛡️ 휴, {keep}일 기록 지켰다!", "어제는 실드가 대신 막아 줬어요. 듀공 깃털 아직 따끔해요 🪶 오늘은 레슨 하나로!"),
            ]) + ("shield",)
        if nxt in QUIZ_MILE:
            return f"🎉 오늘 하면 {nxt}일 달성!", f"듀공이 축하 케이크 미리 사 놨어요. 레슨 하나면 {nxt}일 배지 받아요. 놓치면 케이크는 듀공이 혼자 먹어요 🎂", "cool"
        if keep >= 30:
            return pick([
                (f"😎 {keep}일 연속. 이 정도면 전설", f"듀공도 선글라스 꼈어요. 오늘 하나만 하면 {nxt}일. 멋있는 사람은 오늘도 멋있게."),
                (f"😎 {keep}일째 불꽃, 실화예요?", "울곽에서 제일 꾸준한 사람이 여기 있었네요. 오늘도 가볍게 한 판?"),
            ]) + ("cool",)
        if keep:
            return pick([
                (f"🔥 {keep}일째 불타는 중!", f"듀공이 아침부터 신났어요. 오늘 레슨 하나면 {nxt}일째!"),
                (f"🔥 오늘도 같이 하는 거 맞죠?", f"{keep}일 동안 매일 왔잖아요. 오늘 빠지면 듀공 서운해서 못 자요."),
                (f"좋은 아침! 🔥 {keep}일째", f"이 불꽃, 오늘도 키워 볼까요? 레슨 하나는 3분이면 끝나요."),
            ]) + ("fire",)
        if gap >= 7:
            return pick([
                ("듀공이 점점 투명해지고 있어요…", f"{gap}일 동안 아무도 안 와서 도감이 하얗게 바래 가요. 레슨 하나면 다시 색이 돌아와요."),
                ("👻 아직 듀공 기억하나요?", f"{gap}일째 듀공은 문제만 닦고 있어요. 하나만 풀어 주면 바로 살아나요."),
            ]) + ("ghost",)
        if lost:
            return pick([
                (f"😭 {lost}일 기록이… 사라졌어요", "괜찮아요, 듀공은 안 울었어요. (거짓말) 오늘 1일부터 다시 같이 가요."),
                (f"🔥 {lost}일의 불꽃이 꺼졌어요", "듀공이 재 속에서 불씨 하나 찾았어요. 레슨 하나면 다시 붙어요."),
            ]) + ("cry",)
        if gap >= 3:
            return pick([
                ("저 잊은 거 아니죠…? 🥺", f"{gap}일째 듀공 혼자 퀴즈 풀고 있어요. 혼자 풀면 재미없어요."),
                ("듀공이 문 앞에서 기다려요", f"{gap}일 만이에요. 오늘 레슨 하나로 다시 시작해요."),
            ]) + ("plead",)
        if due:
            return pick([
                (f"👀 어제 틀린 문제 {due}개가 쳐다보고 있어요", "지금 복수하면 영원히 내 것. 복습도 레슨으로 쳐 줘요."),
                (f"👀 듀공이 오답 노트를 펼쳤어요", f"{due}문제만 다시 풀면 깔끔해져요. 비밀은 지켜 줄게요."),
            ]) + ("peek",)
        return pick([
            ("좋은 아침! 듀공 출근했어요 ☕", "오늘의 울곽 퀴즈 준비 끝. 레슨 하나는 몇 분이면 끝나요."),
            ("👀 듀공이 지켜보고 있어요", "아, 감시하는 거 아니에요. 응원하는 거예요. 오늘 레슨 하나 어때요?"),
            ("오늘의 퀴즈 배달 왔어요 📦", "아침에 하나 풀어 두면 하루가 가벼워요. 듀공 보증."),
        ]) + ("happy",)
    if slot == "pm":
        if keep and sh:
            return pick([
                (f"🥺 {keep}일 기록 지켜 줄 거죠?", f"오늘 안 하면 듀공이 깃털을 뽑아 실드를 만들어야 해요(남은 실드 {sh}개). 깃털 지켜 줘요 🪶" + rv),
                (f"🔥 {keep}일 불꽃, 오늘은 아직이에요", "실드는 아껴 두는 게 진짜 멋이래요. 저녁 먹고 레슨 하나!" + rv),
            ]) + ("plead",)
        if keep:
            return pick([
                (f"😢 {keep}일 기록이 떨고 있어요", "밤 12시가 지나면 0일이에요. 실드도 없어요. 듀공 혼자서는 못 지켜요…" + rv),
                (f"😢 듀공 지금 손톱 깨무는 중", f"{keep}일 기록이 오늘 밤에 끊길 수도 있어요. 레슨 하나면 끝나요." + rv),
            ]) + ("sad",)
        if gap >= 7:
            return (f"듀공이 {gap}일째 기다리다 반투명해졌어요", "이대로면 진짜 유령 돼요 👻 레슨 하나만 풀어서 살려 줘요." + rv, "ghost")
        if lost or gap >= 3:
            return pick([
                ("듀공이 울면서 문제 만드는 중 😭", "다 만들었는데 풀 사람이 없어요… 하나만 풀어 줄래요?" + rv),
                ("아무도 듀공을 이렇게 오래 두고 간 적은 없었어요", "농담이에요. 근데 진짜 보고 싶어요. 레슨 하나만!" + rv),
            ]) + ("cry",)
        return pick([
            ("듀공이 하루 종일 기다렸어요 🥺", "문제를 반짝반짝 닦아 놨어요. 저녁 먹고 딱 하나만 풀어요." + rv),
            ("이건 그냥 알림이 아니에요 💌", "듀공의 손편지예요. 내용: 퀴즈 하나만 해 주세요. 끝." + rv),
            ("오늘 퀴즈 안 하면 듀공 시무룩해져요", "시무룩한 듀공은 문제를 더 어렵게 낸다는 소문이… (거짓말) 하나만 해요!" + rv),
        ]) + ("plead",)
    if keep and sh == 0:
        return pick([
            ("🔥 마지막 기회!", f"{keep}일 기록, 1시간 남았어요. 실드도 없어요. 듀공 눈빛 보이죠? 진심이에요."),
            (f"⚠️ {keep}일 기록 위험! 1시간 남음", "지금 레슨 하나면 살아요. 안 하면… 듀공은 아무 말도 안 할 거예요. 눈으로만."),
        ]) + ("angry",)
    if keep and sh:
        return pick([
            ("⏰ 오늘이 1시간 남았어요", f"지금 레슨 하나면 실드를 아껴요. 안 하면 듀공 깃털 하나가 {keep}일 기록 대신 사라져요 🪶 (남은 실드 {sh}개)"),
            (f"⏰ {keep}일 불꽃, 자기 전에 한 판?", f"실드 {sh}개가 있긴 한데… 듀공 깃털이 아까워요. 레슨 하나면 끝!"),
        ]) + ("plead",)
    if keep:
        return f"⏰ {keep}일 연속 기록, 1시간 남았어요!", "지금 울곽 퀴즈 레슨 하나면 기록을 지킬 수 있어요. 듀공이 마지막으로 부탁해요 🙏", "angry"
    return pick([
        ("😴 듀공 이제 자러 가요…", "같이 하나만 풀고 잘래요? 오늘 하면 내일 아침에 🔥 1일이 생겨요."),
        ("😴 자기 전에 딱 하나만", "듀공은 하나 풀고 자면 꿀잠 잔대요. 같이 꿀잠 자요 🌙"),
    ]) + ("sleepy",)


def quiz_payload(title, body, tag="uq-nag", mood="happy"):
    # icon = 듀공 얼굴(표정), image = 펼치면 보이는 큰 그림(안드로이드·윈도). 예전 서비스 워커는 둘을 모르고 기본 아이콘을 씀
    m = mood if mood in QUIZ_MOODS and mood in QUIZ_ART else "happy"
    return {"title": title, "body": body, "tag": tag, "url": QUIZ_URL, "icon": f"/quiz/m/{m}.png?v=1", "image": f"/quiz/m/{m}_b.png?v=1"}


def send_jobs(jobs, store):
    send_batch(jobs, "울곽 퀴즈 알림", store)


def quiz_rate(key, sec):
    now = time.time()
    with PUSH_LOCK:
        for k in [k for k, t in QTRY.items() if now - t > 600]:
            del QTRY[k]
        if now - QTRY.get(key, 0) < sec:
            return False
        QTRY[key] = now
    return True


@app.route("/quiz/", methods=["GET"])
def quiz_page():
    pid = request.args.get("p", "")
    if not QUIZ_ID.match(pid):
        pid = ""
    mani = "/quiz/manifest.json" + ("?p=" + pid if pid else "")
    html = QUIZ_PAGE.replace("__PID__", pid).replace("__QUIZ__", QUIZ_URL).replace("__MANI__", mani)
    return html, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}


@app.route("/quiz/sw.js", methods=["GET"])
def quiz_sw():
    return QUIZ_SW, 200, {"Content-Type": "application/javascript; charset=utf-8", "Cache-Control": "no-cache"}


@app.route("/quiz/manifest.json", methods=["GET"])
def quiz_manifest():
    # 아이폰은 이 페이지를 홈 화면에 추가해야 알림을 받음. 홈 화면에서 열 때도 번호가 따라오게 시작 주소에 넣음
    pid = request.args.get("p", "")
    start = "/quiz/" + ("?p=" + pid if QUIZ_ID.match(pid) else "")
    return jsonify({
        "name": "울곽 퀴즈 알림", "short_name": "울곽 퀴즈", "id": "/quiz/", "start_url": start, "scope": "/quiz/",
        "display": "standalone", "background_color": "#ffffff", "theme_color": "#e9963c",
        "icons": [{"src": "/quiz/icon.png", "sizes": "192x192", "type": "image/png", "purpose": "any"}],
    })


@app.route("/quiz/icon.png", methods=["GET"])
def quiz_icon():
    return base64.b64decode(QUIZ_ICON_B64 or ICON_B64), 200, {"Content-Type": "image/png", "Cache-Control": "public, max-age=604800"}


@app.route("/quiz/m/<name>.png", methods=["GET"])
def quiz_art(name):
    b64 = QUIZ_ART.get(name)
    if not b64:
        return "", 404
    return base64.b64decode(b64), 200, {"Content-Type": "image/png", "Cache-Control": "public, max-age=2592000"}


@app.route("/api/quiz/subscribe", methods=["POST"])
def quiz_subscribe():
    d = request.get_json(silent=True) or {}
    pid, s = str(d.get("p") or ""), d.get("sub") or {}
    if not push_on() or not QUIZ_ID.match(pid) or not valid_sub(s):
        return jsonify({"ok": False}), 400
    ep = s["endpoint"]
    quiz_wait()
    if any(r.get("a") for r in quiz_devices(pid)):   # 퀴즈 앱에서 이미 이음 → 예전 방식으로는 다시 잇지 않음 (같은 알림이 두 번 오지 않게)
        forget(ep, QSUBS)
        return jsonify({"ok": True, "moved": True})
    with PUSH_LOCK:
        old = QSUBS.get(ep)
        if not old and len(QSUBS) >= 3000:
            return jsonify({"ok": False}), 400
    if not old and not sec_newsub_ok():
        return jsonify({"ok": False, "why": "잠시 뒤에 다시"}), 429
    with PUSH_LOCK:
        old = QSUBS.get(ep)
        same = bool(old and old.get("p") == pid)
        revived = GONE.pop(ep_id(ep), None) is not None   # 끝난 주소로 적혀 있었는데 휴대폰이 다시 이음 → 다시 살아 있는 것으로
        rec = QSUBS[ep] = quiz_rec(s, pid, old.get("t") if same and not revived else None)
    if d.get("hello") and not same:   # 방금 이은 휴대폰에는 잘 이어졌는지 바로 알 수 있게 한 번 보내 줌
        threading.Thread(target=send_push, args=(rec, quiz_hello(), QSUBS), daemon=True).start()
    return jsonify({"ok": True, "n": len(quiz_devices(pid))})


def quiz_hello():
    return quiz_payload("듀공이랑 친구 됐어요! 🎉", "내일 아침 7시에 만나요. 그날 퀴즈를 안 하면 저녁 6시 30분과 밤 11시에 듀공이 (조금 드라마틱하게) 다시 찾아와요.", "uq-hello", "happy")


QUIZ_DEVS = 8    # 한 사람이 이을 수 있는 기기 수 (넘으면 가장 오래된 것부터 지움)


@app.route("/api/quiz/link", methods=["POST"])
def quiz_link():
    # 울곽 퀴즈 앱 안에서 알림을 켬(게시판 서버가 부름, board_only). 알림을 받는 서비스 워커가 퀴즈와 같은 주소에 있어야 눌렀을 때 설치한 앱으로 열림.
    # {"p": 번호} → 구독에 쓸 공개 열쇠, {"p": 번호, "sub": 구독, "hello": 1} → 그 기기를 이음
    d = request.get_json(silent=True) or {}
    pid, s = str(d.get("p") or ""), d.get("sub")
    if not push_on() or not QUIZ_ID.match(pid):
        return jsonify({"ok": False}), 400
    if not s:
        return jsonify({"ok": True, "key": vapid_keys()[1]})
    if not isinstance(s, dict) or not valid_sub(s):
        return jsonify({"ok": False, "why": unknown_service(s) if isinstance(s, dict) else ""}), 400
    quiz_wait()
    ep = s["endpoint"]
    with PUSH_LOCK:
        old = QSUBS.get(ep)
        if not old and len(QSUBS) >= 3000:
            return jsonify({"ok": False}), 400
        GONE.pop(ep_id(ep), None)
        same = bool(old and old.get("p") == pid)
        rec = QSUBS[ep] = quiz_rec(s, pid, old.get("t") if same else None, True)
        mine = sorted((r for r in quiz_devices(pid) if r is not rec), key=lambda r: num(r.get("t")), reverse=True)
        keep = [r for r in mine if r.get("a")][:QUIZ_DEVS - 1]
        for r in mine:   # 예전 페이지에서 이은 것은 지움: 같은 휴대폰에 알림이 두 번 오지 않게
            if r not in keep:
                forget(r["endpoint"], QSUBS)
    if d.get("hello") and not same:
        threading.Thread(target=send_push, args=(rec, quiz_hello(), QSUBS), daemon=True).start()
    return jsonify({"ok": True, "n": len(quiz_devices(pid))})


@app.route("/api/quiz/unsubscribe", methods=["POST"])
def quiz_unsubscribe():
    d = request.get_json(silent=True) or {}
    ep = str(d.get("endpoint") or "")
    if ep.startswith("https://") and len(ep) < 1000:
        forget(ep, QSUBS)
    return jsonify({"ok": True})


@app.route("/api/quiz/status", methods=["GET"])
def quiz_status():
    # 퀴즈 화면(다른 주소)에서도 물을 수 있게 열어 둠. 그 번호로 이은 기기 수만 알려 줌
    pid = request.args.get("p", "")
    quiz_wait()
    devs = quiz_devices(pid) if QUIZ_ID.match(pid) else []
    resp = jsonify({"ok": push_on(), "n": len(devs), "a": sum(1 for r in devs if r.get("a"))})   # a = 퀴즈 앱 안에서 이은 기기
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/api/quiz/test", methods=["POST"])
def quiz_test():
    # 알림 페이지의 '시험 알림 보내기': 이 기기에만
    d = request.get_json(silent=True) or {}
    rec = QSUBS.get(str(d.get("endpoint") or ""))
    if not push_on() or not rec:
        return jsonify({"ok": False}), 400
    if not quiz_rate("e:" + rec["endpoint"], 15):
        return jsonify({"ok": False, "why": "잠시 뒤에 다시"}), 429
    ok = send_push(rec, quiz_payload("👀 듀공 시험 방송 중", "이 휴대폰으로 알림이 잘 와요. 누르면 울곽 퀴즈가 열려요.", "uq-test", "peek"), QSUBS) == "ok"
    return jsonify({"ok": ok})


BOARD_PUSH_HASH = "81dcffcf5ff7ad13026483838b0e732026b5250e747e994be33bb52704ed017c"   # 게시판 서버만 아는 열쇠의 지문 (열쇠는 적지 않음)


def from_board():
    # 알림을 보내라고 부른 곳이 정말 게시판 서버인지 (열쇠를 X-Push-Key 머리말로 보냄)
    k = request.headers.get("X-Push-Key") or ""
    return bool(k) and hmac.compare_digest(hashlib.sha256(k.encode()).hexdigest(), BOARD_PUSH_HASH)


@app.before_request
def board_only():
    # 게시판 서버만 부르는 알림 주소는 열쇠가 맞아야 열림
    if request.path in ("/api/quiz/push", "/api/quiz/ping", "/api/quiz/link", "/api/study/push") and not from_board():
        return jsonify({"ok": False}), 403


@app.route("/api/quiz/ping", methods=["POST"])
def quiz_ping():
    # 울곽 퀴즈의 '시험 알림 보내기'(게시판 서버가 부름): 그 번호로 이은 기기 모두에
    d = request.get_json(silent=True) or {}
    pid = str(d.get("p") or "")
    if not push_on() or not QUIZ_ID.match(pid):
        return jsonify({"ok": False}), 400
    quiz_wait()
    devs = quiz_devices(pid)
    if devs and quiz_rate("p:" + pid, 15):
        p = quiz_payload("👀 듀공 시험 방송 중", "휴대폰 알림이 잘 와요. 누르면 울곽 퀴즈가 열려요.", "uq-test", "peek")
        threading.Thread(target=send_jobs, args=([(r, p) for r in devs], QSUBS), daemon=True).start()
    return jsonify({"ok": True, "n": len(devs)})


@app.route("/api/quiz/push", methods=["POST"])
def quiz_push():
    # 게시판(울곽 퀴즈)이 알림 시각에 부름: {"slot": "am"|"pm"|"nt", "day": "YYYYMMDD", "list": [{"p": 번호, "k": 이어 온 날 수, "d": 복습할 문제 수, "s": 남은 실드 수, "y": 어제를 실드가 지켜 줬으면 1, "g": 마지막 레슨 뒤 지난 날 수, "l": 끊긴 연속 일수}]}
    # s·y 는 게시판 버전 47 부터 (없으면 예전 글)
    if not push_on():
        return jsonify({"ok": False, "why": "알림이 꺼져 있음"}), 503
    quiz_wait()
    d = request.get_json(silent=True) or {}
    slot, day, items = d.get("slot"), str(d.get("day") or ""), d.get("list")
    now = datetime.now(KST)
    mins = now.hour * 60 + now.minute
    win = QUIZ_SLOTS.get(slot) if isinstance(slot, str) else None
    if not win or day != now.strftime("%Y%m%d") or not (win[0] - 3 <= mins < win[1]) or not isinstance(items, list) or len(items) > 5000:
        return jsonify({"ok": False, "why": "알림 시각이 아니거나 내용이 이상함"}), 400
    jobs, got, dup = [], 0, 0
    with PUSH_LOCK:
        by = {}
        for r in QSUBS.values():
            by.setdefault(r.get("p"), []).append(r)
        for it in items:
            if not isinstance(it, dict):
                continue
            pid = str(it.get("p") or "")
            devs = by.get(pid) if QUIZ_ID.match(pid) else None
            if not devs:
                continue
            key = day + "-" + slot + "-" + pid
            if QSENT.get(key):
                dup += 1
                continue
            QSENT[key] = True
            got += 1
            try:
                keep, due = max(0, min(9999, int(it.get("k") or 0))), max(0, min(999, int(it.get("d") or 0)))
            except (TypeError, ValueError):
                keep, due = 0, 0
            try:
                sh = None if it.get("s") is None else max(0, min(99999, int(it.get("s"))))
            except (TypeError, ValueError):
                sh = None
            try:
                gap, lost = max(0, min(9999, int(it.get("g") or 0))), max(0, min(9999, int(it.get("l") or 0)))
            except (TypeError, ValueError):
                gap, lost = 0, 0
            title, body, mood = quiz_text(slot, keep, due, day, sh, bool(it.get("y")), gap, lost, pid)
            jobs += [(r, quiz_payload(title, body, mood=mood)) for r in devs]
    if jobs:
        threading.Thread(target=send_jobs, args=(jobs, QSUBS), daemon=True).start()
    print("[퀴즈 알림]", slot, "받은 번호", len(items), "· 보낼 사람", got, "· 기기", len(jobs), "· 이미 보냄", dup)
    return jsonify({"ok": True, "got": got, "sent": len(jobs), "dup": dup})


# ---------- 울곽 공부 알림 (12/8) ----------
# 울곽 공부(게시판 주소 + ?app=study)의 계획·일정·공부 알림. 울곽 퀴즈와 같은 번호·같은 구독(QSUBS)을 씀 → 휴대폰을 따로 이을 필요 없음.
# 언제·누구에게 보낼지는 게시판(StudyApp.js 의 studyTick_)이 정하고, 이 서버는 글을 만들어 보내기만 함. 글은 study_text() 에서 고침
STUDY_URL = BOARD_URL + "?app=study"
STUDY_KIND = {"exam": "시험", "perf": "수행평가", "hw": "과제", "etc": "일정"}
SSENT = {}       # "날짜-번호-알림 이름" -> True (같은 알림을 두 번 보내지 않기 위함)


def study_clean(v, n=40):
    return re.sub(r"[\x00-\x1f\x7f]", " ", str(v or ""))[:n].strip()


def study_num(v, hi=9999):
    try:
        return max(-1, min(hi, int(v or 0)))
    except (TypeError, ValueError):
        return 0


def study_text(it):
    # (제목, 내용, 듀공 표정). 게시판 StudyApp.js 의 spMsg_(메일 글)와 같은 결
    k, x, n, m, g = it.get("k"), study_clean(it.get("x")), study_num(it.get("n")), study_num(it.get("m")), study_num(it.get("g"))
    if k == "ev":
        if n == 0:
            return "📅 오늘이에요: " + x, "듀공이 응원 깃발 들고 기다려요. 지금까지 한 만큼 충분히 할 수 있어요 💪", "fire"
        if n == 1:
            return "⏰ 내일 " + x + "!", "오늘 밤 마지막으로 한 번 훑어볼까요? 포모도로 하나면 돼요.", "peek"
        return "🗓️ " + x + " D-" + str(n), STUDY_KIND.get(it.get("c"), "일정") + "까지 " + str(n) + "일 남았어요. 오늘 계획에 한 줄 넣어 두면 미래의 내가 고마워해요.", "happy"
    if k == "td":
        return "✅ 지금 할 일: " + x, (str(n) + "분 계획이에요. " if n > 0 else "") + "듀공이 타이머 켜 놓고 기다려요 ⏱️", "happy"
    if k == "nd":
        if n >= 2:
            return "🔥 " + str(n) + "일 연속 공부 중!", "오늘도 이어 갈까요? 오늘 " + str(m) + "분 했어요. 포모도로 하나(25분)면 불꽃이 살아요.", "fire"
        if m > 0:
            return "📚 오늘 " + str(m) + "분 했어요", "목표 " + str(g) + "분까지 조금만 더! 듀공이 옆에서 같이 할게요.", "happy"
        return "📚 오늘 공부, 아직이에요", "듀공이 책 펴 놓고 기다리는 중… 🥺 25분만 같이 해요.", "plead"
    if k == "mb":
        parts = []
        if m > 0:
            parts.append("할 일 " + str(m) + "개")
        if x:
            parts.append(x + (" 오늘!" if n == 0 else " D-" + str(n)))
        return "☀️ 오늘의 공부 계획", " · ".join(parts) + "\n오늘도 듀공이랑 한 칸씩 채워 봐요.", "happy"
    return "울곽 공부", "듀공이 기다려요.", "happy"


def study_payload(title, body, tag, mood):
    p = quiz_payload(title, body, tag, mood)
    p["url"] = STUDY_URL
    return p


@app.route("/api/study/push", methods=["POST"])
def study_push():
    # 게시판(울곽 공부)이 부름: {"day": "YYYYMMDD", "list": [{"p": 번호, "id": 알림 이름, "k": ev|td|nd|mb, "x": 글, "n", "m", "g", "c"}]}
    # 시험 알림: {"test": 1, "p": 번호}
    if not push_on():
        return jsonify({"ok": False, "why": "알림이 꺼져 있음"}), 503
    quiz_wait()
    d = request.get_json(silent=True) or {}
    if d.get("test"):
        pid = str(d.get("p") or "")
        if not QUIZ_ID.match(pid):
            return jsonify({"ok": False}), 400
        devs = quiz_devices(pid)
        if devs and quiz_rate("s:" + pid, 15):
            p = study_payload("👀 듀공 시험 방송 중", "울곽 공부 알림이 잘 와요. 누르면 울곽 공부가 열려요.", "us-test", "peek")
            threading.Thread(target=send_jobs, args=([(r, p) for r in devs], QSUBS), daemon=True).start()
        return jsonify({"ok": True, "n": len(devs)})
    day, items = str(d.get("day") or ""), d.get("list")
    if day != datetime.now(KST).strftime("%Y%m%d") or not isinstance(items, list) or len(items) > 3000:
        return jsonify({"ok": False, "why": "날짜가 다르거나 내용이 이상함"}), 400
    jobs, got, dup = [], 0, 0
    with PUSH_LOCK:
        for k in [k for k in SSENT if not k.startswith(day)]:
            del SSENT[k]
        by = {}
        for r in QSUBS.values():
            by.setdefault(r.get("p"), []).append(r)
        for it in items:
            if not isinstance(it, dict):
                continue
            pid, nid = str(it.get("p") or ""), re.sub(r"[^A-Za-z0-9-]", "", str(it.get("id") or ""))[:24]
            devs = by.get(pid) if QUIZ_ID.match(pid) else None
            if not devs or not nid or it.get("k") not in ("ev", "td", "nd", "mb"):
                continue
            key = day + "-" + pid + "-" + nid
            if SSENT.get(key):
                dup += 1
                continue
            SSENT[key] = True
            got += 1
            title, body, mood = study_text(it)
            jobs += [(r, study_payload(title, body, "us-" + nid, mood)) for r in devs]
    if jobs:
        threading.Thread(target=send_batch, args=(jobs, "울곽 공부 알림", QSUBS), daemon=True).start()
    print("[공부 알림] 받은 것", len(items), "· 보낼 것", got, "· 기기", len(jobs), "· 이미 보냄", dup)
    return jsonify({"ok": True, "got": got, "sent": len(jobs), "dup": dup})


@app.route("/api/map", methods=["GET"])
def api_map():
    return jsonify(MAP), 200, {"Cache-Control": "public, max-age=3600"}


# 지도에서 누르면 뜨는 사진 (12/16 사용자: 유전실험실의 우파루파·해파리, 고양이집). 사진은 mapimg/ 에 1000px JPEG 로 줄여 둠.
# 어떤 방에 어떤 사진이 뜨는지는 page.py 의 MAP_PICS 에 적음. 이름은 정해 둔 것만 줌(경로 바꿔치기 막기)
MAP_PIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mapimg")
MAP_PIC_NAMES = {f[:-4] for f in os.listdir(MAP_PIC_DIR) if f.endswith(".jpg")} if os.path.isdir(MAP_PIC_DIR) else set()


@app.route("/map/pic/<name>.jpg", methods=["GET"])
def map_pic(name):
    if name not in MAP_PIC_NAMES:
        return "", 404
    with open(os.path.join(MAP_PIC_DIR, name + ".jpg"), "rb") as f:
        data = f.read()
    return data, 200, {"Content-Type": "image/jpeg", "Cache-Control": "public, max-age=86400"}


# 3D 학교(/3d): 화면은 campus3d.py, three.js 는 vendor/ 에 둔 묶음을 이 서버가 직접 줌(다른 사이트(CDN)에 기대지 않음).
# 한 번 읽어 gzip 으로 줄여 두고(600KB → 150KB), 브라우저가 받을 수 있으면 줄인 것을 줌. 주소에 ?v= 가 붙어 있어 오래 보관해도 됨
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "three-campus.min.js"), "rb") as _f:
    THREE_JS = _f.read()
THREE_JS_GZ = gzip.compress(THREE_JS, 9)


@app.route("/3d", methods=["GET"])
@app.route("/3d/", methods=["GET"])
def campus_3d():
    return CAMPUS_PAGE, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache"}


@app.route("/3d/three.js", methods=["GET"])
def campus_three():
    hd = {"Content-Type": "application/javascript; charset=utf-8", "Cache-Control": "public, max-age=2592000, immutable", "Vary": "Accept-Encoding"}
    if "gzip" in (request.headers.get("Accept-Encoding") or ""):
        hd["Content-Encoding"] = "gzip"
        return THREE_JS_GZ, 200, hd
    return THREE_JS, 200, hd


@app.route("/api/news", methods=["GET"])
def api_news():
    try:
        return jsonify({"items": news_items()})
    except Exception as e:
        print("[오류] 기사", repr(e))
        return jsonify({"items": None})


@app.route("/manifest.json", methods=["GET"])
def manifest():
    return jsonify({
        "name": SCHOOL_NAME, "short_name": APP_SHORT_NAME, "start_url": "/", "display": "standalone",
        "background_color": "#ffffff", "theme_color": "#e9963c",
        "icons": [{"src": "/icon.png?v=2", "sizes": "192x192", "type": "image/png", "purpose": "any"}],
    })


@app.route("/icon.png", methods=["GET"])
def icon():
    return base64.b64decode(ICON_B64), 200, {"Content-Type": "image/png", "Cache-Control": "public, max-age=604800"}


# ---------- 챗봇 주소(라우트) ----------

@app.route("/status", methods=["GET"])
def status():
    code = SCHOOL_CODE or "아직 못 찾음"
    key = "등록됨" if NEIS_KEY else "없음(조회 개수 제한)"
    n = len(live_links())
    hit = cache.get("links")
    src = "게시판에서 고친 목록" if (LINKS_FROM and hit and hit[1]) else "기본 목록"
    return (f"{SCHOOL_NAME} 서버 작동 중\n학교코드: {code}\n나이스 인증키: {key}\n바로가기: {src} {n}개\n"
            "앱: /\n챗봇 미리보기: /test?q=내일 급식\n카카오 스킬 URL 끝: /skill"), 200, {"Content-Type": "text/plain; charset=utf-8"}


UTTER_MAX = 200   # 학생 말은 앞의 200자만 봄 (아주 긴 글로 서버를 느리게 하지 못하게)


@app.route("/skill", methods=["POST"])
def skill():
    data = request.get_json(silent=True) or {}
    utter = (data.get("userRequest", {}).get("utterance") or "").strip()[:UTTER_MAX]
    block = (data.get("intent") or {}).get("name", "")
    user = ((data.get("userRequest") or {}).get("user") or {}).get("id", "")
    try:
        return jsonify(handle(utter, block, str(user)[:200]))
    except requests.Timeout:
        return jsonify(reply([simple_text("나이스 서버 응답이 늦어요. 잠시 뒤 다시 물어봐 주세요.")]))
    except Exception as e:
        print("[오류]", repr(e))
        return jsonify(reply([simple_text("잠시 문제가 생겼어요. 조금 뒤에 다시 시도해 주세요.")]))


@app.route("/test", methods=["GET"])
def test():
    q = request.args.get("q", "")[:UTTER_MAX]
    b = request.args.get("block", "")
    try:
        # 보안(12/16): 아무나 /test?u=... 로 남의 '고른 반' 기억을 바꾸거나 5000칸을 채우지 못하게, u 는 우리 작업 표시가 있을 때만
        return jsonify(handle(q, b, request.args.get("u", "")[:40] if sec_self() else ""))
    except Exception as e:
        # 오류 내용은 서버 기록(Render Logs)에만 남김. 나이스 연결 오류에는 인증키가 든 주소가 함께 적히므로 화면에 그대로 보여 주면 안 됨
        print("[오류] /test", repr(e))
        return jsonify({"오류": "잠시 문제가 생겼어요. 조금 뒤에 다시 해 보세요."}), 500


# ---------- 보안 감시 (12/7) ----------
# 수상한 요청(관리용 주소 찔러보기, 스크립트 끼워 넣기, 짧은 시간에 너무 많은 요청, 이상한 내용으로 거절된 요청)만 골라
# 시각 · IP · 브라우저(User-Agent) · 주소를 메모리에 최근 1000개까지 적어 둔다. 평범한 요청은 적지 않는다.
# 서버가 다시 켜지면 지워지므로, 게시판(앱스크립트)이 10분마다 /sec/events 로 가져가 마스터 전용 '보안 감시' 화면과 시트에 보관한다.
# /sec/events 는 게시판 코드에만 적힌 열쇠가 있어야 열린다(여기에는 그 열쇠의 해시만 둔다).
import hmac
from collections import deque

SEC_HASH = "19ade067faaaa08335e4e3d78dbbe9c618936fa89d091d7e780b44c743d3b121"
SEC_LOG = deque(maxlen=1000)
SEC_LOCK = threading.Lock()
SEC_RATE = {}          # IP → [이 분(分) 번호, 요청 수, 이미 적었는지]
SEC_SEQ = [0]
SEC_PULLED = [0]   # 게시판이 열쇠로 가져간 이 서버 기록의 마지막 번호 (재시작 때 이것보다 뒤 기록만 넘김)
SEC_OLD = " (재시작 전 서버 기록)"
SEC_PATH = re.compile(r"(\.env|\.git|wp-|wordpress|phpmyadmin|\.php|/admin|/config|/etc/passwd|\.\./|%2e%2e|/server-status|\.aspx?|/cgi-bin|/\.aws|/actuator|/vendor/)", re.I)
SEC_INJ = re.compile(r"(<\s*script|javascript:|on(error|load|mouseover)\s*=|<\s*iframe|union\s+select|'\s*or\s+'?1'?\s*=\s*'?1|;\s*drop\s+table|\$\{jndi:|\{\{.*\}\}|__proto__)", re.I)
SEC_BOT = re.compile(r"(sqlmap|nikto|nmap|masscan|zgrab|nuclei|dirbuster|gobuster|ffuf|wfuzz|acunetix|burp|headlesschrome|zap/|wpscan|feroxbuster|dirb|whatweb|wafw00f|commix|hydra|xray|dalfox|katana|jaeles|w3af|arachni|skipfish|openvas|nessus|qualys|netsparker|invicti|appscan|phantomjs|selenium|puppeteer|playwright)", re.I)
# AI 크롤러·AI 브라우저 에이전트·AI 보안 스캐너(Astra 등). 이름을 숨기면 못 잡으므로 '없는 주소를 마구 찔러보기'(sec_after)로도 본다
SEC_AI = re.compile(r"(astra|browser-use|browseruse|agentql|skyvern|multion|stagehand|browserbase)", re.I)
# AI 비서가 사람 대신 페이지를 읽기만 하는 것(ChatGPT·Claude 에게 "이 사이트 봐 줘")과 AI 크롤러. 공격은 아니라 '참고'로만 적는다(메일 X, 12/8 사용자 요청).
# 이런 요청이 숨은 주소를 찌르거나 끼워 넣기를 하면 그건 scan·inject 로 따로 적힌다
SEC_AIVIEW = re.compile(r"(chatgpt-user|claude-user|perplexity-user|mistralai-user|oai-searchbot|claude-searchbot|gptbot|claudebot|claude-web|anthropic-ai|perplexitybot|bytespider|ccbot|google-extended|cohere-ai|meta-externalagent|applebot-extended)", re.I)
# 우리(주인·프로젝트의 Claude) 작업 표시: 헤더 X-Ushs-Self 또는 주소 끝 ?_self= 에 비밀 값을 붙이면 기록하지 않는다. 여기엔 해시만 둔다(값은 프로젝트 메모 security-monitor.md)
SEC_SELF_HASH = "3ddeeb213fdbaba750e6ee18b36e8c6b80919acdc02c1c696d2e1de14e50c6bf"
# 브라우저가 아닌 프로그램(스크립트·명령줄). 앱은 브라우저로만 쓰므로 이런 이름이면 누가 직접 요청을 만들어 보내는 것
SEC_SCRIPT = re.compile(r"^(curl|wget|python-requests|python-urllib|python-httpx|aiohttp|httpx|go-http-client|node-fetch|axios|undici|okhttp|java/|apache-httpclient|libwww-perl|scrapy|powershell|winhttp|postmanruntime|insomnia|httpie|rest-client|ruby|guzzle|php)", re.I)
SEC_TRAP = "/internal-export/"   # robots.txt 에만 적어 둔 가짜 숨은 주소. 사람·앱은 절대 안 가고, 스캐너·AI 도구가 robots.txt 를 읽고 찾아온다
SEC_SKIP = ("/cron/", "/api/push/blob", "/api/push/restore", "/api/quiz/push", "/api/quiz/ping", "/api/quiz/link", "/api/study/push", "/skill", "/sec/events")   # 서버끼리 부르는 주소는 요청 수를 세지 않음


def sec_ip():
    # 보안(12/7 실제로 확인): X-Forwarded-For 의 맨 앞은 보내는 사람이 마음대로 적을 수 있다(Render 는 지우지 않고 뒤에 붙이기만 함).
    # 그래서 Render 앞단(Cloudflare)이 덮어쓰는 True-Client-IP 를 먼저 보고, 없으면 X-Forwarded-For 의 '끝에서 두 번째'(Cloudflare 가 본 주소)를 쓴다.
    # (학교 와이파이면 모두 같은 학교 주소로 보일 수 있음)
    tc = (request.headers.get("True-Client-IP") or request.headers.get("CF-Connecting-IP") or "").strip()
    if tc:
        return tc[:64]
    parts = [x.strip() for x in request.headers.get("X-Forwarded-For", "").split(",") if x.strip()]
    if len(parts) >= 2:
        return parts[-2][:64]
    return (parts[0] if parts else (request.remote_addr or ""))[:64]


def sec_fake_ip():
    # 보내는 사람이 X-Forwarded-For 맨 앞에 적은 주소가 진짜 주소와 다르면 그 값(IP 를 꾸미려 한 흔적)
    try:
        first = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()[:64]
        return first if first and first != sec_ip() else ""
    except Exception:
        return ""


SEC_CAPN = {}   # (IP, 종류, 10분 번호) → 적은 수. 한 사람이 같은 종류로 1000칸을 채워 다른 증거를 밀어내지 못하게 20개까지
SEC_404 = {}    # IP → [10분 번호, 없는 주소 수]


def sec_note(kind, detail=""):
    try:
        ck = (sec_ip(), kind, int(time.time() // 600))
        with SEC_LOCK:
            if len(SEC_CAPN) > 5000:
                SEC_CAPN.clear()
            n = SEC_CAPN[ck] = SEC_CAPN.get(ck, 0) + 1
        if n > 20:
            return
        if n == 20:
            detail = str(detail)[:200] + " (같은 IP·같은 종류가 10분에 20번을 넘어 이후는 생략)"
        SEC_SEQ[0] += 1
        ev = {"i": SEC_SEQ[0], "t": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"), "k": kind,
              "ip": sec_ip(), "ua": (request.headers.get("User-Agent") or "")[:300],
              "lang": (request.headers.get("Accept-Language") or "")[:40],
              "m": request.method, "p": request.full_path.rstrip("?")[:300], "d": str(detail)[:300], "s": INSTANCE}
        fk = sec_fake_ip()
        if fk:
            ev["d"] = (ev["d"] + " · IP 를 " + fk + " 로 꾸미려 함")[:340]
        with SEC_LOCK:
            SEC_LOG.append(ev)
        sec_net_tag(ev)
        print("[보안]", kind, ev["ip"], ev["p"][:120])
    except Exception:
        pass


# 보안(12/16): VPN·데이터센터(클라우드 서버) 주소 표시. 기록에 남는 수상한 요청만, IP 의 역방향 이름(PTR)을 무료 DNS 로 물어 봄
# (밖의 유료 IP 조회 서비스에 학생 IP 를 보내지 않음). 집·학교·휴대폰 통신사 주소는 보통 해당 없음. 확실한 판정이 아니라 '의심' 표시
SEC_NET = {}   # IP → 표시 글 ("" = 해당 없음)
SEC_NET_POOL = ThreadPoolExecutor(max_workers=2)
SEC_NET_WORDS = re.compile(r"(vpn|proxy|tor-?exit|torexit|nordvpn|expressvpn|surfshark|mullvad|proton|privateinternetaccess|cyberghost|windscribe|"
                           r"amazonaws|compute\.internal|googleusercontent|bc\.googleusercontent|cloudapp\.net|azure|digitalocean|linode|akamai|vultr|choopa|"
                           r"ovh|hetzner|contabo|m247|datacamp|cdn77|leaseweb|scaleway|oraclecloud|aliyun|alibaba|tencent|hostinger|ionos|"
                           r"servers?\.|vps|dedicated|colo|hosting|hosted-by|datacenter|data-center|clients\.your-server)", re.I)


def sec_net_look(ip):
    import socket
    try:
        host = socket.gethostbyaddr(ip)[0].lower()
    except Exception:
        return ""
    m = SEC_NET_WORDS.search(host)
    return ("VPN·데이터센터 의심(" + host[:60] + ")") if m else ""


def sec_net_tag(ev):
    # 기록을 늦추지 않게 뒤에서 물어 보고, 답이 오면 그 기록의 설명(d)에 덧붙임. 같은 IP 는 다시 묻지 않음
    ip = ev.get("ip") or ""
    if not ip or sec_render_check_ip(ip):
        return

    def work():
        tag = SEC_NET.get(ip)
        if tag is None:
            tag = sec_net_look(ip)
            if len(SEC_NET) > 3000:
                SEC_NET.clear()
            SEC_NET[ip] = tag
        if tag:
            with SEC_LOCK:
                ev["d"] = (ev["d"] + " · " + tag)[:400]
    try:
        if ip in SEC_NET:
            work()
        else:
            SEC_NET_POOL.submit(work)
    except Exception:
        pass


def sec_render_check_ip(ip):
    return ip.startswith(("127.", "10.", "192.168.", "::1")) or bool(re.match(r"^172\.(1[6-9]|2\d|3[01])\.", ip))


SEC_NEWSUB = {}   # IP → [10분 번호, 새 구독 수]
SEC_NEWSUB_MAX = 60   # 한 IP 에서 10분에 새로 만들 수 있는 알림 구독 (학교 와이파이는 모두 같은 IP 라 넉넉히)


def sec_newsub_ok():
    # 가짜 구독을 마구 만들어 자리(최대 3000)를 채우면 진짜 학생이 알림을 못 켠다(서비스 거부). 한 IP 의 새 구독 수를 막는다
    ip, w = sec_ip(), int(time.time() // 600)
    with SEC_LOCK:
        r = SEC_NEWSUB.get(ip)
        if not r or r[0] != w:
            if len(SEC_NEWSUB) > 5000:
                SEC_NEWSUB.clear()
            r = SEC_NEWSUB[ip] = [w, 0]
        r[1] += 1
        n = r[1]
    if n == SEC_NEWSUB_MAX + 1:
        sec_note("rate", "10분에 알림 구독을 %d개 넘게 새로 만들려 함 (자리 채우기 공격)" % SEC_NEWSUB_MAX)
    return n <= SEC_NEWSUB_MAX


def sec_self():
    try:
        k = request.headers.get("X-Ushs-Self") or request.args.get("_self") or ""
        return bool(k) and hmac.compare_digest(hashlib.sha256(k.encode()).hexdigest(), SEC_SELF_HASH)
    except Exception:
        return False


def sec_render_check(path, ua):
    # Render 가 서버가 살아 있는지 보는 요청(안쪽 주소에서, 또는 Go 프로그램이 첫 화면만 봄)은 공격이 아님 (12/7 실제 기록에서 확인)
    ip = sec_ip()
    if ip.startswith(("127.", "10.", "192.168.", "::1")) or re.match(r"^172\.(1[6-9]|2\d|3[01])\.", ip):
        return True
    return path == "/" and ua.startswith("Go-http-client/")


def sec_merge(evs):
    # 꺼지는 예전 서버가 넘겨준 보안 기록을 이 서버 번호로 다시 매겨 붙임 (게시판은 서버가 바뀌면 새 서버 기록을 처음부터 가져감)
    if not isinstance(evs, list):
        return
    with SEC_LOCK:
        have = {(e.get("t"), e.get("p"), e.get("ip"), e.get("k")) for e in SEC_LOG}
        for e in evs[-500:]:
            if not isinstance(e, dict) or e.get("s") == INSTANCE:
                continue
            key = (e.get("t"), e.get("p"), e.get("ip"), e.get("k"))
            if key in have:
                continue
            have.add(key)
            SEC_SEQ[0] += 1
            x = {k: str(e.get(k, ""))[:340] for k in ("t", "k", "ip", "ua", "lang", "m", "p", "d")}
            x.update(i=SEC_SEQ[0], s=INSTANCE)
            x["d"] = (x["d"].replace(SEC_OLD, "") + SEC_OLD)[:360]   # 여러 번 재시작해도 꼬리말은 한 번만
            SEC_LOG.append(x)


@app.before_request
def sec_watch():
    try:
        path = request.path or ""
        if sec_self():
            return None   # 우리 작업 (기록·요청 수 세기 모두 안 함)
        if path.startswith(SEC_SKIP):
            # 서버끼리 부르는 주소: 요청 수는 세지 않지만, 게시판만 부르는 알림 주소를 다른 곳(브라우저·curl 등)에서 부르면 적어 둔다
            if path in ("/api/quiz/push", "/api/quiz/ping", "/api/quiz/link", "/api/study/push") and not from_board():
                sec_note("forge", "게시판 서버만 부르는 알림 주소를 다른 곳에서 부름")
            return None
        full = request.full_path or ""
        try:
            from urllib.parse import unquote
            full_d = unquote(unquote(full))
        except Exception:
            full_d = full
        if SEC_PATH.search(full_d):
            sec_note("scan", "관리용·숨은 파일 주소를 찔러봄")
        elif SEC_INJ.search(full_d):
            sec_note("inject", "주소에 스크립트·SQL 끼워 넣기 모양")
        elif request.method == "POST" and request.content_length and request.content_length < 200000:
            body = request.get_data(cache=True, as_text=True) or ""
            if SEC_INJ.search(body):
                sec_note("inject", "보낸 내용에 스크립트·SQL 끼워 넣기 모양: " + body[:120])
        ua = request.headers.get("User-Agent") or ""
        if path.startswith(SEC_TRAP):
            sec_note("trap", "robots.txt 에만 적힌 가짜 숨은 주소를 찾아옴 (스캐너·AI 해킹 도구가 흔히 함)")
        if SEC_AI.search(ua):
            sec_note("ai", "AI 도구 이름: " + SEC_AI.search(ua).group(0))
        elif SEC_AIVIEW.search(ua):
            sec_note("aiview", "AI 비서·크롤러가 페이지를 읽음: " + SEC_AIVIEW.search(ua).group(0))
        elif SEC_BOT.search(ua):
            sec_note("bot", "해킹 도구·자동 프로그램 이름: " + SEC_BOT.search(ua).group(0))
        elif (not ua.strip() or SEC_SCRIPT.search(ua)) and path != "/status" and not sec_render_check(path, ua):   # /status 는 GitHub Actions 가 curl 로 서버를 깨우는 곳
            sec_note("script", "브라우저가 아닌 프로그램으로 접속: " + (ua[:60] or "(이름 없음)"))
        ip, minute = sec_ip(), int(time.time() // 60)
        with SEC_LOCK:
            r = SEC_RATE.get(ip)
            if not r or r[0] != minute:
                if len(SEC_RATE) > 5000:
                    SEC_RATE.clear()
                r = SEC_RATE[ip] = [minute, 0, False]
            r[1] += 1
            spike = r[1] > 150 and not r[2]
            if spike:
                r[2] = True
        if spike:
            sec_note("rate", "1분에 150번 넘게 요청")
    except Exception:
        pass
    return None


@app.after_request
def sec_after(resp):
    try:
        p = request.path or ""
        if sec_self():
            return resp
        if resp.status_code == 404 and not p.startswith(SEC_SKIP):
            ip, w = sec_ip(), int(time.time() // 600)
            with SEC_LOCK:
                r = SEC_404.get(ip)
                if not r or r[0] != w:
                    if len(SEC_404) > 5000:
                        SEC_404.clear()
                    r = SEC_404[ip] = [w, 0]
                r[1] += 1
                n = r[1]
            if n == 15:
                sec_note("scan", "10분에 없는 주소를 15번 넘게 찔러봄 (이름을 숨긴 스캐너·AI 도구일 수 있음)")
        if p.startswith("/api/") and resp.status_code in (400, 403, 405, 413, 429) and not p.startswith(SEC_SKIP):
            sec_note("bad", "거절된 요청 %d" % resp.status_code)
        elif p == "/api/push/restore" and resp.status_code == 400 and push_on():
            sec_note("forge", "알림 구독 보관 묶음을 열쇠 없이 되돌리려 함 (위조 묶음)")
    except Exception:
        pass
    return resp


@app.route("/robots.txt", methods=["GET"])
def robots():
    # AI 크롤러는 오지 말고, 모두 api·관리 주소는 긁지 말라는 안내. SEC_TRAP 은 일부러 적어 둔 함정(실제로는 없음)
    ai = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-User", "anthropic-ai", "PerplexityBot", "Bytespider", "CCBot", "Google-Extended", "cohere-ai"]
    txt = "".join("User-agent: %s\nDisallow: /\n\n" % a for a in ai)
    txt += "User-agent: *\nDisallow: /api/\nDisallow: /cron/\nDisallow: /sec/\nDisallow: /test\nDisallow: %s\n" % SEC_TRAP
    return txt, 200, {"Content-Type": "text/plain; charset=utf-8", "Cache-Control": "public, max-age=3600"}


@app.route(SEC_TRAP + "<path:rest>", methods=["GET", "POST"])
@app.route(SEC_TRAP, methods=["GET", "POST"])
def sec_trap(rest=""):
    return "", 404


@app.route("/sec/events", methods=["GET"])
def sec_events():
    k = request.headers.get("X-Sec-Key", "")
    if not k or not hmac.compare_digest(hashlib.sha256(k.encode()).hexdigest(), SEC_HASH):
        sec_note("key", "보안 기록 주소를 열쇠 없이 열려고 함")
        return "", 404
    try:
        since = int(request.args.get("since", "0"))
    except ValueError:
        since = 0
    with SEC_LOCK:
        out = [e for e in SEC_LOG if e["i"] > since or e["s"] != request.args.get("s", "")]
        if out and "s" in request.args:   # 게시판은 늘 s 를 붙여 부름 (s 없이 보는 건 사람이 살펴보는 것이라 표시 안 함)
            SEC_PULLED[0] = max(SEC_PULLED[0], max(e["i"] for e in out))   # 게시판이 받아 간 곳까지 표시
    return jsonify({"s": INSTANCE, "n": SEC_SEQ[0], "ev": out[-500:]}), 200, {"Cache-Control": "no-store"}


# Render 처럼 "python app.py" 로 켜는 서버와 내 컴퓨터에서 쓰임. Vercel 에서는 이 부분이 실행되지 않음
# Render 는 PORT 라는 이름으로 문 번호를 정해 주므로 그 번호를 받아 씀 (없으면 5000)
if __name__ == "__main__":
    if push_on():
        threading.Thread(target=push_keeper, daemon=True).start()

        def bye(sig, frame):
            # Render 는 새 배포로 넘어갈 때 예전 서버에 SIGTERM 을 보내고 30초 기다림. 그동안 지금 구독 묶음을 새 서버에 넘겨줌
            if BYE:
                return
            BYE.append(1)
            try:
                handoff()
            finally:
                os._exit(0)

        BYE = []
        try:
            signal.signal(signal.SIGTERM, bye)
        except Exception:
            pass
    if LINKS_FROM:
        threading.Thread(target=live_links, daemon=True).start()   # 바로가기 목록을 미리 읽어 둠
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False, threaded=True)
