#!/usr/bin/env python3
"""시안 검사기 — 시안 HTML이 시안 규칙을 지키는지 기계로 확인한다.

    python3 tools/check_mockup.py <시안.html> [<명세서.md> ...]   # 파일 검사 (0 = 통과, 1 = 실패)
    python3 tools/check_mockup.py --changed <코드 레포 폴더>       # git에서 바뀐 시안·명세서를 모두 검사
    python3 tools/check_mockup.py --hook post|stop                # Claude Code 훅(표준 입력 JSON). 실패면 exit 2

규칙 원본: 코드 레포 CLAUDE.md "시안 규칙", templates/시안.html 머리 주석.
표준 패턴 목록: docs/앱_표준_패턴.md (후보의 '표준 근거'가 가리키는 P-번호).
검사하는 것은 '형식'이다. 후보가 정말 좋은지는 사람이 본다. 메시지는 Claude가 읽고 바로 고칠 수 있게 쓴다.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

TEAM = Path(__file__).resolve().parent.parent
CATALOG = TEAM / "docs" / "앱_표준_패턴.md"
STATUS_WORDS = ("결정 전", "확인", "미확인", "기본값(Claude)")
CAND_LABELS = [("누르면 이렇게 이어져요", "유저 플로우"), ("화면을 열어야", "화면을 열어야만 보이는 것(개수·배치·누른 뒤 모습)"),
               ("얻는 것", "얻는 것 / 포기하는 것"), ("포기하는 것", "얻는 것 / 포기하는 것"), ("표준 근거", "표준 근거(P-번호)")]
SPEC_HEADS = ["채택", "차선", "탈락", "이유", "값", "플로우", "상태"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
EMPTY = {"", "-", "—", "(받기 전)", "받기 전", "묻지 않음"}


# ---------- 아주 작은 DOM ----------
class Node:
    def __init__(self, tag, attrs, parent=None, line=0):
        self.tag, self.attrs, self.parent, self.kids, self.line, self.data = tag, dict(attrs), parent, [], line, []

    def cls(self):
        return (self.attrs.get("class") or "").split()

    def text(self):
        out = list(self.data)
        for k in self.kids:
            if isinstance(k, Node):
                if k.tag not in ("script", "style"):
                    out.append(k.text())
            else:
                out.append(k)
        return re.sub(r"\s+", " ", " ".join(out)).strip()

    def walk(self):
        for k in self.kids:
            if isinstance(k, Node):
                yield k
                yield from k.walk()

    def find(self, pred):
        return [n for n in self.walk() if pred(n)]


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.cur, self.scripts, self.styles, self._raw = self.root, [], [], None

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur, self.getpos()[0])
        self.cur.kids.append(n)
        if tag in ("script", "style"):
            self._raw = (tag, n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.kids.append(Node(tag, attrs, self.cur, self.getpos()[0]))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent
        if self._raw and self._raw[0] == tag:
            self._raw = None

    def handle_data(self, d):
        if self._raw:
            tag, n = self._raw
            (self.scripts if tag == "script" else self.styles).append((n, d))
        else:
            self.cur.kids.append(d)


def parse(path):
    b = Builder()
    b.feed(Path(path).read_text(encoding="utf-8"))
    return b


def decision_elements(root):
    """정할 중심 요소 = id가 el-… 인 section, 또는 후보(.cand)를 품은 section.element. 기본값 묶음·명세 패널은 제외."""
    return [n for n in root.find(lambda n: n.tag == "section")
            if n.attrs.get("id", "").startswith("el-")
            or ("element" in n.cls() and n.find(lambda k: "cand" in k.cls()))]


def catalog_ids():
    if not CATALOG.exists():
        return set()
    return set(re.findall(r"\bP-\d{2,3}\b", CATALOG.read_text(encoding="utf-8")))


# ---------- 시안 HTML ----------
def check_html(path, errs, warns):
    p = Path(path)
    b = parse(p)
    root, ids = b.root, catalog_ids()
    E = lambda code, where, msg: errs.append(f"[{code}] {p.name}{(' ' + where) if where else ''}: {msg}")
    W = lambda code, where, msg: warns.append(f"[{code}] {p.name}{(' ' + where) if where else ''}: {msg}")
    is_detail = "/세부/" in p.as_posix() or "\\세부\\" in str(p)

    if not root.find(lambda n: n.tag == "meta" and n.attrs.get("name") == "viewport"):
        E("M01", "", '<meta name="viewport" content="width=device-width, initial-scale=1"> 이 없어요')

    # 외부 연결 금지
    for n in root.find(lambda n: n.tag in ("script", "link", "img", "iframe", "source", "video", "audio")):
        u = n.attrs.get("src") or n.attrs.get("href") or ""
        if re.match(r"^(https?:)?//", u):
            E("M02", f"줄 {n.line}", f"외부 연결 {u} — 시안은 파일 하나로 열려야 해요. 내용을 파일 안에 넣으세요")

    # 색은 :root 토큰으로만
    css = "\n".join(d for _, d in b.styles)
    body_css = re.sub(r":root\s*\{[^}]*\}", "", css)
    inline = [(n.line, n.attrs.get("style", "")) for n in root.find(lambda n: "style" in n.attrs)]
    allowed = {"#fff", "#ffffff", "#000", "#000000"}
    bad = sorted({h.lower() for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", body_css)} - allowed)
    for line, s in inline:
        for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", s):
            if h.lower() not in allowed:
                bad.append(f"{h}(줄 {line})")
    if bad:
        E("M03", "", f"토큰 밖 색 {', '.join(bad[:6])} — :root 에 이름 있는 변수(--이름)로 올리고 var(--이름)으로 쓰세요")

    # 스크립트 문법
    node = shutil.which("node")
    js = "\n;\n".join(d for n, d in b.scripts if not n.attrs.get("src"))
    if js.strip() and node:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run([node, "--check", f.name], capture_output=True, text=True, encoding="utf-8")
        os.unlink(f.name)
        if r.returncode:
            E("M04", "", "스크립트 문법 오류: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    elif js.strip():
        W("M04", "", "node가 없어 스크립트 문법은 확인하지 못했어요")

    # 결정 요소
    els = decision_elements(root)
    if not els:
        E("M10", "", '<section class="element" id="el-…"> 가 하나도 없어요. 정할 중심 요소마다 하나씩 두세요')
    selects = root.find(lambda n: n.tag == "select")
    sel_vals = [{o.attrs.get("value", "") for o in s.find(lambda n: n.tag == "option")} for s in selects]
    spec = next(iter(root.find(lambda n: n.attrs.get("id") == "spec")), None)
    seen = set()
    for el in els:
        eid = el.attrs.get("id", "")
        where = f"#{eid or '(id 없음)'}"
        if not eid.startswith("el-"):
            E("M11", where, 'id 가 "el-"로 시작해야 해요(명세서 확인 목록이 #el-… 로 가리켜요)')
        if eid in seen:
            E("M11", where, "같은 id가 두 번 있어요")
        seen.add(eid)
        cands = el.find(lambda n: "cand" in n.cls())
        kind = el.attrs.get("data-kind", "")
        need = 4 if kind == "continuous" else 3
        if len(cands) < need:
            E("M12", where, f"후보 화면이 {len(cands)}개예요. {'연속값은 기준(0%) + 3단계 = 4개' if need == 4 else '3개'} 이상 나란히 두세요")
        rec = [c for c in cands if "recommended" in c.cls()]
        if len(rec) != 1:
            E("M13", where, f'추천(class="cand recommended")이 {len(rec)}개예요. 정확히 하나만')
        elif "추천 이유" not in rec[0].text():
            E("M13", where, '추천 후보에 "추천 이유"가 없어요')
        cids, newp = [], 0
        for c in cands:
            cid = c.attrs.get("data-id", "")
            cw = f"{where} 후보 {cid or '(data-id 없음)'}"
            if not cid:
                E("M14", cw, "data-id 가 없어요")
            cids.append(cid)
            t = c.text()
            for key, label in CAND_LABELS:
                if key not in t:
                    E("M15", cw, f'"{label}" 칸이 없어요')
            m = re.search(r"표준 근거\s*:?\s*(.{0,80})", t)
            if m:
                refs = re.findall(r"\bP-\d{2,3}\b", m.group(1))
                if "새 패턴" in m.group(1):
                    newp += 1
                elif not refs:
                    E("M16", cw, '"표준 근거"에 docs/앱_표준_패턴.md 의 P-번호가 없어요(목록에 없으면 "새 패턴: 이유")')
                elif ids:
                    for r_ in refs:
                        if r_ not in ids:
                            E("M16", cw, f"{r_} 는 앱_표준_패턴.md 에 없는 번호예요")
            if not c.find(lambda n: "phone" in n.cls()):
                E("M17", cw, '휴대폰 틀(class="phone")이 없어요. 후보는 말이 아니라 화면으로 보여 줘요')
            inter = c.find(lambda n: n.tag in ("button", "select", "input", "a", "textarea")
                           or any(k.startswith("data-") and k not in ("data-id",) for k in n.attrs))
            if not inter:
                E("M18", cw, "눌러 볼 수 있는 것이 없어요. 누르면 바뀌는 모습(다음 화면·안내·펼침)을 하나 이상 넣으세요")
        if newp > 1:
            E("M16", where, f'"새 패턴" 후보가 {newp}개예요. 앱 표준에서 고르고 새 패턴은 하나까지만')
        if len(set(cids)) != len(cids):
            E("M14", where, "후보 data-id 가 겹쳐요")
        chosen = el.attrs.get("data-chosen", "")
        st_node = next(iter(el.find(lambda n: "status" in n.cls() or "data-status" in n.attrs)), None)
        st = st_node.text() if st_node else ""
        if not st_node:
            E("M19", where, '제목에 상태 표시(<span class="status">결정 전</span>)가 없어요')
        elif not any(w in st for w in STATUS_WORDS):
            E("M19", where, f'상태 "{st}" — {" / ".join(STATUS_WORDS)} 중 하나로 쓰세요')
        if chosen and chosen not in cids:
            E("M20", where, f'data-chosen="{chosen}" 인 후보가 없어요')
        if chosen and "결정 전" in st and "data-status" not in (st_node.attrs if st_node else {}):
            E("M20", where, "채택안(data-chosen)이 있는데 상태가 '결정 전'이에요")
        if "확인" in st and not chosen and "미확인" not in st:
            E("M20", where, "상태가 '확인'인데 data-chosen 이 비어 있어요")
        if chosen and not any(set(c for c in cids if c) <= v for v in sel_vals):
            E("M21", where, "탈락안을 다시 볼 선택 상자(<select>, 옵션 값 = 후보 data-id 전부)가 없어요. 후보는 지우지 않아요")
        # 명세 패널 행
        if spec is not None:
            rows = spec.find(lambda n: n.tag == "tr" and n.attrs.get("data-el") == eid)
            if not rows:
                E("M31", where, f'명세 패널에 이 요소의 행(<tr data-el="{eid}">)이 없어요')
            else:
                cells = rows[0].find(lambda n: n.tag in ("td", "th"))
                heads = [h.text() for h in spec.find(lambda n: n.tag == "th")]
                rowtxt = rows[0].text()
                if "확인" in st and "미확인" not in st:
                    ri = next((i for i, h in enumerate(heads) if "이유" in h), None)
                    reason = cells[ri].text() if ri is not None and ri < len(cells) else ""
                    if reason.strip() in EMPTY:
                        E("M32", where, "상태가 '확인'인데 명세 패널 '이유(사용자 말)' 칸이 비어 있어요. 번호·\"추천대로\"만으로는 확인이 아니에요")
                    ci = next((i for i, h in enumerate(heads) if h.strip().startswith("차선")), None)
                    if ci is not None and ci < len(cells) and cells[ci].text().strip() in ("", "—", "-"):
                        E("M32", where, '확인된 요소의 차선 칸이 비어 있어요(없으면 "없음")')
                if not any(w in rowtxt for w in STATUS_WORDS):
                    E("M33", where, "명세 패널 행에 상태 낱말이 없어요")
    if spec is None:
        E("M30", "", '명세 패널 <section id="spec"> 이 없어요')
    else:
        heads = " ".join(h.text() for h in spec.find(lambda n: n.tag == "th"))
        miss = [h for h in SPEC_HEADS if h not in heads]
        if miss:
            E("M30", "#spec", f"명세 패널 표 머리에 {', '.join(miss)} 칸이 없어요")
    if is_detail:
        ex = next(iter(root.find(lambda n: n.attrs.get("id") == "except")), None)
        if ex is None:
            E("M40", "", '세부 시안에는 "잘 안 될 때" 화면 <section id="except"> 가 있어야 해요(1B 3단계)')
        elif len(ex.find(lambda n: n.tag == "button")) < 4:
            E("M40", "#except", "예외 장면 버튼이 4개보다 적어요(인터넷 끊김·하나도 없음·두 번 누름·로그인 안 함)")
        if not root.find(lambda n: n.attrs.get("id") == "fullflow"):
            E("M41", "", '세부 시안에는 "처음부터 끝까지" <section id="fullflow"> 가 있어야 해요')
    return b, els


def quotes(s):
    return [q.strip() for q in re.findall(r'"([^"]{8,})"|“([^”]{8,})”', s) for q in q if q]


def norm(s):
    return re.sub(r"[\s*`|]+", "", s)


def paired_docs(html):
    """시안과 짝인 명세 문서: <meta name="명세" content="상대경로">, 없으면 세부/<STEP>_시안.html ↔ 세부/<STEP>.md"""
    b = parse(html)
    out = [Path(html).parent / m.attrs["content"] for m in b.root.find(lambda n: n.tag == "meta" and n.attrs.get("name") == "명세" and n.attrs.get("content"))]
    if not out and Path(html).name.endswith("_시안.html"):
        sib = Path(html).with_name(Path(html).name[: -len("_시안.html")] + ".md")
        if sib.exists():
            out.append(sib)
    return [p for p in out]


def check_cross(html, errs, warns):
    b = parse(html)
    docs = paired_docs(html)
    if not docs:
        if "/specs/" in Path(html).resolve().as_posix():
            errs.append(f"[X01] {Path(html).name}: 짝이 되는 명세서를 못 찾았어요. 세부/<STEP>.md 를 두거나 <meta name=\"명세\" content=\"상대경로\"> 를 넣으세요")
        return
    for d in docs:
        if not d.exists():
            errs.append(f"[X01] {Path(html).name}: <meta name=\"명세\"> 가 가리키는 {d} 가 없어요")
            continue
        md = norm(d.read_text(encoding="utf-8"))
        spec = next(iter(b.root.find(lambda n: n.attrs.get("id") == "spec")), None)
        for el in decision_elements(b.root):
            st = " ".join(n.text() for n in el.find(lambda n: "status" in n.cls()))
            if "확인" not in st or "미확인" in st:
                continue
            eid = el.attrs.get("id", "")
            row = spec.find(lambda n: n.tag == "tr" and n.attrs.get("data-el") == eid) if spec is not None else []
            for q in quotes(row[0].text() if row else ""):
                if norm(q)[:40] not in md:
                    errs.append(f"[X02] {Path(html).name} #{eid}: 명세 패널의 사용자 말 \"{q[:30]}…\" 이 {d.name} 에 없어요. 시안과 문서의 이유는 같은 말이어야 해요")
                    break


def check_md(md, errs, warns):
    """명세서의 확인 목록에서 '확인' 행은 시안 요소(#el-…)를 가리켜야 한다(결정 요소마다 시안)."""
    p = Path(md)
    text = p.read_text(encoding="utf-8")
    m = re.search(r"^##\s*[\d\-.]*\s*확인 목록.*?$(.*?)(?=^## )", text, re.S | re.M)
    if not m:
        return
    htmls = list(p.parent.glob("*시안*.html")) + list((p.parent / "세부").glob("*시안*.html"))
    htmls += [p.parent / h for h in re.findall(r"\(([^)\s]+시안[^)\s]*\.html)", text)]
    known = set()
    for h in htmls:
        if h.exists():
            known |= {n.attrs.get("id") for n in decision_elements(parse(h).root)}
    for line in m.group(1).splitlines():
        if not line.startswith("|") or re.match(r"^\|\s*(:?-+|#)\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not any(c.startswith("확인") for c in cells):
            continue
        refs = re.findall(r"#(el-[\w\-]+)", line)
        name = cells[1] if len(cells) > 1 else line[:30]
        if not refs:
            errs.append(f"[X10] {p.name} 확인 목록 '{name}': 확인된 중심 요소인데 시안 요소(#el-…)를 가리키지 않아요. 시안으로 보여 주고 정한 것만 '확인'이에요")
        for r_ in refs:
            if r_ not in known:
                errs.append(f"[X11] {p.name} 확인 목록 '{name}': #{r_} 가 이 기능의 시안 HTML에 없어요")


def run(paths):
    errs, warns = [], []
    for f in paths:
        f = Path(f)
        if not f.exists():
            continue
        if f.suffix == ".html":
            check_html(f, errs, warns)
            check_cross(f, errs, warns)
        elif f.suffix == ".md":
            check_md(f, errs, warns)
    return errs, warns


def changed(repo):
    r = subprocess.run(["git", "-c", "core.quotepath=off", "status", "--porcelain", "-uall"], cwd=repo,
                       capture_output=True, text=True, encoding="utf-8")
    out = []
    for line in r.stdout.splitlines():
        f = line[3:].strip().strip('"')
        if f.endswith("시안.html") or (f.startswith("specs/") and f.endswith(".md")):
            out.append(Path(repo) / f)
    return out


def report(errs, warns, head):
    lines = [head] + errs + (["(참고)"] + warns if warns else [])
    return "\n".join(lines)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--hook"]:
        mode = a[1] if len(a) > 1 else "post"
        try:
            ev = json.load(sys.stdin)
        except Exception:
            return 0
        proj = ev.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or "."
        if mode == "post":
            f = (ev.get("tool_input") or {}).get("file_path", "")
            if not (f.endswith("시안.html")):
                return 0
            errs, warns = [], []
            check_html(f, errs, warns)   # 고치는 중에는 형식만 본다. 문서와의 대조는 차례 끝(stop)에서
            if errs:
                print(report(errs, warns, f"✖ 시안 검사 실패 {len(errs)}건 — 지금 고치세요(코드 레포 CLAUDE.md "시안 규칙"):"), file=sys.stderr)
                return 2
            return 0
        # stop: 이번에 바뀐 시안·명세서 전체 + 대조. 두 번째 막힘이면 알리기만 한다(무한 반복 방지)
        files = changed(proj)
        if not files:
            return 0
        errs, warns = run(files)
        if not errs:
            return 0
        msg = report(errs, warns, f"✖ 시안·명세서 검사 실패 {len(errs)}건 — 끝내기 전에 고치세요:")
        if ev.get("stop_hook_active"):
            print(json.dumps({"systemMessage": msg[:1500]}, ensure_ascii=False))
            return 0
        print(msg, file=sys.stderr)
        return 2
    if a[:1] == ["--changed"]:
        files = changed(a[1] if len(a) > 1 else ".")
    else:
        files = a
    if not files:
        print("검사할 시안·명세서가 없어요.")
        return 0
    errs, warns = run(files)
    print(report(errs, warns, "✔ 시안 검사 통과" if not errs else f"✖ 시안 검사 실패 {len(errs)}건"))
    return 1 if errs else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
