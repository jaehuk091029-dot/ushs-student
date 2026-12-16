# -*- coding: utf-8 -*-
# 학사일정 고치기 (/cal/edit, 2026-12-16)
#
# 누가: 학교 구글 계정(@ushs.hs.kr)으로 로그인한 사람 가운데
#   - 주인(아래 OWNER_HASHES 또는 Render 환경 변수 CAL_OWNERS 에 적은 메일): 언제나 고칠 수 있고, 편집할 사람을 정함
#   - 주인이 넣어 준 편집자 (또는 주인이 '학교 계정이면 누구나'를 켜 두면 학교 계정 누구나)
# 무엇을: 앱의 "학사일정"(학기 학사일정표)을 학교 일정표 사진에서 자동으로 읽어 넣고, 표에서 한 줄씩 고침.
#   사진 읽기(OCR)는 편집하는 사람의 브라우저 안에서 tesseract.js 로 함 → 서버 비용·API 요금 0원.
# 어디에: 급식 알림 구독과 같은 암호화 보관 묶음(push-data 가지, push_state 의 "cal")에 담겨 서버가 다시 켜져도 남음.
#   고친 적이 없으면 app.py 의 TERM_TITLE·TERM_MONTHS·TERM 을 그대로 씀.
# 로그인 확인: 울곽 코드와 같은 Firebase 프로젝트(ushs-code)의 구글 로그인. 서버는 받은 표(idToken)를 구글에 물어 메일을 확인한 뒤
#   12시간짜리 자체 표(서명)를 줌. Firebase 웹 설정 값은 원래 공개해도 되는 값임.

import hashlib
import hmac
import base64
import json
import os
import re
import threading
import time
from datetime import datetime, timedelta, date

import requests
from flask import request, jsonify

FB_CONFIG = {
    "apiKey": "AIzaSyCCRgR5ZmhOuWgWGy4hVt-f4mpFpN7JvQI",
    "authDomain": "ushs-code.firebaseapp.com",
    "projectId": "ushs-code",
    "appId": "1:923223350772:web:2b5b8964e351ef4d696da1",
}
SCHOOL_DOMAIN = "@ushs.hs.kr"
# 주인 메일은 코드에 그대로 적지 않고 sha256("ushs-cal-owner:" + 메일) 만 둠. 주인을 더하려면 Render 환경 변수 CAL_OWNERS 에 메일을 쉼표로
OWNER_HASHES = {"c474cce7444b00a58cd54b571129f4e7088c1325d6fd966cc34af8ab6595176f"}
KINDS = ("", "휴일", "시험")
MAX_ITEMS = 400
MAX_EDITORS = 60
TOKEN_HOURS = 12
LINKISH = re.compile(r"(https?:|www\.|://|[a-z0-9-]+\.(com|net|org|kr|io|me|ly|gl|co|app|xyz|site|link|info|top|to|gg)\b|\b(bit\.ly|t\.co|han\.gl|me2\.do|vo\.la|url\.kr)\b)", re.I)

CAL = {}                    # 고친 일정 (비어 있으면 app.py 의 기본 TERM)
CAL_LOCK = threading.Lock()
RATE = {}                   # (종류, 누구) -> [10분 번호, 수]
CTX = {}                    # app.py 가 넘겨줌: neis, today, secret, default, note


# ---------- 공통 ----------

def owner_of(email):
    email = (email or "").strip().lower()
    env = {e.strip().lower() for e in os.environ.get("CAL_OWNERS", "").split(",") if e.strip()}
    return email in env or hashlib.sha256(("ushs-cal-owner:" + email).encode()).hexdigest() in OWNER_HASHES


def role_of(email):
    if owner_of(email):
        return "owner"
    with CAL_LOCK:
        if email in (CAL.get("editors") or []) or (CAL.get("open") and email.endswith(SCHOOL_DOMAIN)):
            return "editor"
    return ""


def secret():
    return CTX.get("secret") or b"x"


def make_token(email):
    exp = int(time.time()) + TOKEN_HOURS * 3600
    body = email + "|" + str(exp)
    sig = hmac.new(secret(), body.encode(), hashlib.sha256).hexdigest()[:32]
    return base64.urlsafe_b64encode((body + "|" + sig).encode()).decode()


def read_token():
    t = request.headers.get("X-Cal-Token", "")
    try:
        email, exp, sig = base64.urlsafe_b64decode(t.encode()).decode().rsplit("|", 2)
        good = hmac.new(secret(), (email + "|" + exp).encode(), hashlib.sha256).hexdigest()[:32]
        if hmac.compare_digest(sig, good) and int(exp) > time.time():
            return email
    except Exception:
        pass
    return ""


def limited(kind, who, n):
    w = int(time.time() // 600)
    with CAL_LOCK:
        if len(RATE) > 3000:
            RATE.clear()
        r = RATE.get((kind, who))
        if not r or r[0] != w:
            r = RATE[(kind, who)] = [w, 0]
        r[1] += 1
        return r[1] > n


def note(kind, text):
    try:
        CTX["note"](kind, text)
    except Exception:
        pass


def iso_ok(s):
    try:
        d = datetime.strptime(str(s), "%Y-%m-%d").date()
        return d if 2000 <= d.year <= 2100 else None
    except Exception:
        return None


def clean_items(rows, links_ok=False):
    # 보낸 표를 검사해서 [[시작, 끝, 이름, 종류], ...] 로. 잘못된 줄이 있으면 (None, 몇째 줄·이유)
    if not isinstance(rows, list) or len(rows) > MAX_ITEMS:
        return None, "줄 수가 너무 많아요 (최대 %d줄)" % MAX_ITEMS
    out, seen = [], set()
    for i, r in enumerate(rows, 1):
        if not isinstance(r, (list, tuple)) or len(r) < 3:
            return None, "%d번째 줄 모양이 잘못됐어요" % i
        s, e = iso_ok(r[0]), iso_ok(r[1] or r[0])
        name = re.sub(r"\s+", " ", str(r[2] or "")).strip()[:60]
        kind = str(r[3] if len(r) > 3 else "").strip()
        if not s or not e:
            return None, "%d번째 줄 날짜를 읽지 못했어요" % i
        if e < s:
            return None, "%d번째 줄 끝나는 날이 시작하는 날보다 앞이에요" % i
        if (e - s).days > 120:
            return None, "%d번째 줄 기간이 너무 길어요 (120일까지)" % i
        if not name:
            return None, "%d번째 줄 이름이 비었어요" % i
        if not links_ok and LINKISH.search(name):
            # 보안(12/16): 학사일정은 모든 학생 앱·챗봇에 보이므로 주소를 넣어 가짜 사이트로 꾀는 데(피싱) 쓰이지 않게 주소 모양은 받지 않음
            return None, "%d번째 줄 이름에 인터넷 주소는 넣을 수 없어요" % i
        if kind not in KINDS:
            kind = ""
        key = (s, e, name)
        if key in seen:
            continue
        seen.add(key)
        out.append([s.isoformat(), e.isoformat(), name, kind])
    out.sort(key=lambda x: (x[0], x[1], x[2]))
    return out, ""


def clean_months(m):
    try:
        a = datetime.strptime(str(m[0]), "%Y-%m").date()
        b = datetime.strptime(str(m[1]), "%Y-%m").date()
    except Exception:
        return None
    if b < a or (b.year - a.year) * 12 + b.month - a.month > 11 or not 2000 <= a.year <= 2100:
        return None
    return [a.strftime("%Y-%m"), b.strftime("%Y-%m")]


def default_doc():
    title, months, term = CTX["default"]()
    items = []
    for row in term:
        when = str(row[0])
        a, _, b = when.partition("~")
        items.append([a.strip(), (b.strip() or a.strip()), str(row[1]), str(row[2]) if len(row) > 2 else ""])
    return {"title": title, "months": list(months), "items": items}


def current():
    # app.py 의 term_info 가 씀: (제목, (첫 달, 마지막 달), [("시작~끝", 이름, 종류), ...])
    with CAL_LOCK:
        if CAL.get("items") is not None and CAL.get("months"):
            rows = [((s if s == e else s + "~" + e), n, k) for s, e, n, k in CAL["items"]]
            return CAL.get("title") or "", tuple(CAL["months"]), rows
    return None


# ---------- 보관 묶음 (app.py 의 push_state·merge_blob·handoff 가 부름) ----------

def state():
    with CAL_LOCK:
        return json.loads(json.dumps(CAL)) if CAL else None


def merge(d):
    # 보관 묶음에 든 것이 지금 것보다 나중에 고친 것이면 그것으로 바꿈
    if not isinstance(d, dict):
        return
    try:
        at = int(d.get("at") or 0)
        items, err = clean_items(d.get("items") or [], links_ok=True)   # 보관된 것은 예전 규칙으로 저장됐을 수 있음
        months = clean_months(d.get("months") or [])
        if err or not months:
            return
        doc = {
            "at": at,
            "title": str(d.get("title") or "")[:40],
            "months": months,
            "items": items,
            "editors": [str(x).lower()[:80] for x in (d.get("editors") or []) if isinstance(x, str) and x.lower().endswith(SCHOOL_DOMAIN)][:MAX_EDITORS],
            "open": bool(d.get("open")),
            "by": str(d.get("by") or "")[:80],
            "log": [x for x in (d.get("log") or []) if isinstance(x, dict)][:40],
            "prev": [x for x in (d.get("prev") or []) if isinstance(x, dict)][:5],
        }
    except Exception:
        return
    with CAL_LOCK:
        if at > int(CAL.get("at") or 0):
            CAL.clear()
            CAL.update(doc)


def has_data():
    with CAL_LOCK:
        return bool(CAL)


# ---------- 화면에 줄 것 ----------

def public_doc(email, role):
    with CAL_LOCK:
        base = json.loads(json.dumps(CAL)) if CAL else None
    doc = base or default_doc()
    out = {
        "email": email, "role": role,
        "title": doc.get("title", ""), "months": doc.get("months"), "items": doc.get("items"),
        "at": int((base or {}).get("at") or 0), "by": (base or {}).get("by", ""),
        "log": (base or {}).get("log", [])[:30],
        "canUndo": bool((base or {}).get("prev")),
        "today": CTX["today"]().isoformat(),
    }
    if role == "owner":
        out["editors"] = (base or {}).get("editors", [])
        out["open"] = bool((base or {}).get("open"))
    return out


def save_doc(email, title, months, items, what, acl=None):
    # 고친 것을 저장. 저장 전 모습은 prev 에 5개까지 둬서 되돌릴 수 있게 함
    with CAL_LOCK:
        old = json.loads(json.dumps(CAL)) if CAL else None
        base = old or dict(default_doc(), editors=[], open=False, log=[], prev=[])
        prev = list(base.get("prev") or [])
        if items is not None:
            prev = [{"at": int(base.get("at") or 0), "title": base.get("title", ""), "months": base.get("months"),
                     "items": base.get("items"), "by": base.get("by", "")}] + prev
        doc = {
            "at": max(int(time.time() * 1000), int(base.get("at") or 0) + 1),
            "title": base.get("title", "") if title is None else title,
            "months": base.get("months") if months is None else months,
            "items": base.get("items") if items is None else items,
            "editors": list(base.get("editors") or []),
            "open": bool(base.get("open")),
            "by": email if items is not None else base.get("by", ""),
            "log": [{"t": int(time.time() * 1000), "by": email, "what": what}] + list(base.get("log") or []),
            "prev": keep_prev(prev, email),
        }
        if acl:
            doc["editors"], doc["open"] = acl
        doc["log"] = doc["log"][:40]
        CAL.clear()
        CAL.update(doc)
        return doc["at"]


def keep_prev(prev, email):
    # 되돌리기용 예전 모습 5개. 보안(12/16): 한 사람이 6번 넘게 연달아 저장해 다른 사람이 만든 모습을 모두 밀어내면
    # (예: '학교 계정 누구나'를 켰을 때 장난 저장) 되돌릴 수 없게 되므로, 다른 사람이 만든 가장 최근 모습 하나는 늘 남김
    out = prev[:5]
    if any(p.get("by") != email for p in out):
        return out
    other = next((p for p in prev[5:] if p.get("by") != email), None)
    return out[:4] + [other] if other else out


def diff_text(old, new):
    o = {tuple(x[:3]) for x in old or []}
    n = {tuple(x[:3]) for x in new or []}
    a, d = len(n - o), len(o - n)
    parts = []
    if a:
        parts.append("%d줄 더함·바꿈" % a)
    if d:
        parts.append("%d줄 뺌·바꿈" % d)
    return ", ".join(parts) or "일정 그대로"


# ---------- 로그인 확인 ----------

def verify_id_token(tok):
    # Firebase 로그인 표를 구글에 물어 메일을 받음. 학교 계정이고 확인된 메일이어야 함
    r = requests.post("https://identitytoolkit.googleapis.com/v1/accounts:lookup",
                      params={"key": FB_CONFIG["apiKey"]}, json={"idToken": tok}, timeout=8)
    if r.status_code != 200:
        return ""
    u = (r.json().get("users") or [{}])[0]
    email = (u.get("email") or "").strip().lower()
    if not u.get("emailVerified") or not email.endswith(SCHOOL_DOMAIN):
        return ""
    return email


# ---------- 나이스에서 가져오기 ----------

def neis_items(first, last):
    out = []
    y, m = first.year, first.month
    rows = []
    while (y, m) <= (last.year, last.month):
        a = date(y, m, 1)
        b = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
        rows += CTX["neis"]("SchoolSchedule", {"AA_FROM_YMD": a.strftime("%Y%m%d"), "AA_TO_YMD": b.strftime("%Y%m%d")})
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    days = {}
    for r in rows:
        name = (r.get("EVENT_NM") or "").strip()
        if not name or "토요휴업일" in name:
            continue
        try:
            d = datetime.strptime(str(r.get("AA_YMD"))[:8], "%Y%m%d").date()
        except Exception:
            continue
        sc = r.get("SBTR_DD_SC_NM") or ""
        kind = "휴일" if ("휴업" in sc or "공휴" in sc) else ("시험" if re.search(r"고사|시험|수능|평가", name) else "")
        days.setdefault(name, {})[d] = kind
    # 같은 이름이 이어지는 날(주말을 건너뛰어도)은 한 줄로 묶음
    for name, ds in days.items():
        run = []
        for d in sorted(ds):
            if run and (d - run[-1]).days <= (3 if run[-1].weekday() == 4 else 1):
                run.append(d)
                continue
            if run:
                out.append([run[0].isoformat(), run[-1].isoformat(), name, ds[run[0]]])
            run = [d]
        if run:
            out.append([run[0].isoformat(), run[-1].isoformat(), name, ds[run[0]]])
    out.sort()
    return out


# ---------- 주소 ----------

def need(min_role="editor"):
    email = read_token()
    if not email:
        return None, (jsonify({"ok": False, "why": "login"}), 401)
    role = role_of(email)
    if not role or (min_role == "owner" and role != "owner"):
        return None, (jsonify({"ok": False, "why": "perm", "email": email}), 403)
    return (email, role), None


def init(app, neis, today, secret_bytes, default, note_fn, ip_fn=None):
    CTX.update(neis=neis, today=today, secret=secret_bytes, default=default, note=note_fn, ip=ip_fn)
    from calpage import CAL_PAGE

    @app.route("/cal/edit", methods=["GET"])
    def cal_edit_page():
        html = CAL_PAGE.replace("__FB__", json.dumps(FB_CONFIG))
        return html, 200, {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-cache"}

    @app.route("/api/cal/login", methods=["POST"])
    def cal_login():
        ip = CTX["ip"]() if CTX.get("ip") else (request.remote_addr or "")   # 보안(12/16): 앱 보안 기록과 같은 IP 읽기(꾸민 머리말 대신)
        if limited("login", ip, 30):
            note("rate", "학사일정 로그인을 10분에 30번 넘게 시도")
            return jsonify({"ok": False, "why": "busy"}), 429
        d = request.get_json(silent=True) or {}
        tok = str(d.get("idToken") or "")
        if not tok or len(tok) > 5000:
            return jsonify({"ok": False, "why": "token"}), 400
        try:
            email = verify_id_token(tok)
        except Exception:
            return jsonify({"ok": False, "why": "google"}), 502
        if not email:
            return jsonify({"ok": False, "why": "school"}), 403
        role = role_of(email)
        return jsonify({"ok": True, "email": email, "role": role, "token": make_token(email)})

    @app.route("/api/cal/data", methods=["GET"])
    def cal_data():
        # 권한이 없는 것은 공격이 아니라 흔한 일(학생이 '고치기'를 눌러 봄)이라 200 으로 답함 → 보안 기록(거절된 요청)에 안 남음
        email = read_token()
        if not email:
            return jsonify({"ok": False, "why": "login"}), 200, {"Cache-Control": "no-store"}
        role = role_of(email)
        if not role:
            return jsonify({"ok": False, "why": "perm", "email": email}), 200, {"Cache-Control": "no-store"}
        return jsonify(dict(public_doc(email, role), ok=True)), 200, {"Cache-Control": "no-store"}

    @app.route("/api/cal/save", methods=["POST"])
    def cal_save():
        who, bad = need()
        if bad:
            return bad
        email, role = who
        if limited("save", email, 40):
            return jsonify({"ok": False, "why": "busy", "msg": "잠시 뒤에 다시 저장해 주세요."}), 429
        d = request.get_json(silent=True) or {}
        items, err = clean_items(d.get("items"))
        if err:
            return jsonify({"ok": False, "why": "bad", "msg": err}), 400
        months = clean_months(d.get("months") or [])
        if not months:
            return jsonify({"ok": False, "why": "bad", "msg": "보여 줄 달(첫 달·마지막 달)을 확인해 주세요. 12달까지 돼요."}), 400
        title = re.sub(r"\s+", " ", str(d.get("title") or "")).strip()[:40] or "학사일정"
        with CAL_LOCK:
            cur_at = int(CAL.get("at") or 0)
            old_items = CAL.get("items")
        if int(d.get("base") or 0) != cur_at and not d.get("force"):
            return jsonify({"ok": False, "why": "conflict", "msg": "그사이 다른 사람이 먼저 고쳤어요. 새로 불러온 뒤 다시 고쳐 주세요."}), 409
        what = diff_text(old_items if old_items is not None else default_doc()["items"], items)
        src = str(d.get("src") or "")[:20]
        if src:
            what = src + " · " + what
        at = save_doc(email, title, months, items, what)
        return jsonify({"ok": True, "at": at})

    @app.route("/api/cal/undo", methods=["POST"])
    def cal_undo():
        who, bad = need()
        if bad:
            return bad
        email, _ = who
        if limited("save", email, 40):
            return jsonify({"ok": False, "msg": "잠시 뒤에 다시 해 주세요."}), 429
        with CAL_LOCK:
            prev = list(CAL.get("prev") or [])
        if not prev:
            return jsonify({"ok": False, "msg": "되돌릴 것이 없어요."}), 400
        p = prev[0]
        items, err = clean_items(p.get("items") or [])
        months = clean_months(p.get("months") or [])
        if err or not months:
            return jsonify({"ok": False, "msg": "예전 모습을 읽지 못했어요."}), 400
        save_doc(email, p.get("title") or "", months, items, "한 번 되돌림")
        with CAL_LOCK:   # 되돌린 것은 prev 에 다시 쌓지 않음 (되돌리기를 거듭하면 더 예전으로 감)
            CAL["prev"] = prev[1:]
        return jsonify({"ok": True})

    @app.route("/api/cal/editors", methods=["POST"])
    def cal_editors():
        who, bad = need("owner")
        if bad:
            return bad
        email, _ = who
        d = request.get_json(silent=True) or {}
        eds = []
        for x in d.get("editors") or []:
            x = str(x).strip().lower()
            if re.match(r"^[a-z0-9._%+-]{1,64}" + re.escape(SCHOOL_DOMAIN) + "$", x) and x not in eds:
                eds.append(x)
        if len(eds) > MAX_EDITORS:
            return jsonify({"ok": False, "msg": "편집할 사람은 %d명까지예요." % MAX_EDITORS}), 400
        save_doc(email, None, None, None, "편집할 사람 바꿈 (%d명%s)" % (len(eds), ", 학교 계정 누구나" if d.get("open") else ""),
                 acl=(eds, bool(d.get("open"))))
        return jsonify({"ok": True, "editors": eds, "open": bool(d.get("open"))})

    @app.route("/api/cal/neis", methods=["GET"])
    def cal_neis():
        who, bad = need()
        if bad:
            return bad
        m = clean_months([request.args.get("from", ""), request.args.get("to", "")])
        if not m:
            return jsonify({"ok": False, "msg": "달을 확인해 주세요."}), 400
        if limited("neis", who[0], 20):
            return jsonify({"ok": False, "msg": "잠시 뒤에 다시 해 주세요."}), 429
        try:
            a = datetime.strptime(m[0], "%Y-%m").date()
            b = datetime.strptime(m[1], "%Y-%m").date()
            return jsonify({"ok": True, "items": neis_items(a, b)})
        except Exception:
            return jsonify({"ok": False, "msg": "나이스에서 가져오지 못했어요. 잠시 뒤에 다시 해 주세요."}), 502
