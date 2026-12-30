"""tools/content.py 로 index.html 과 lessons/*.html 을 만든다.  사용: python tools/build.py"""
import json
from html import escape as e
from pathlib import Path

from content import CH

ROOT = Path(__file__).resolve().parent.parent
DAY = {"A": "월, 목", "B": "화, 금", "C": "수, 일", "D": "매일"}
HITS = ("dead", "bad", "gone", "pause", "cut", "block", "slow", "lossy", "off", "fill")


def hits(var):
    """장애 단계에서 건드린 부품. 지도에서 고를 때 쓴다."""
    r = []
    for ph, _, _, st in var["steps"]:
        if ph == "fault":
            r += [k for k, x in st.items() if x.split("|")[0].split(":")[0] in HITS and k not in r]
    return r


def head(title, up):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+KR:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/lesson.css">
</head>
<body>
<div class="shell">
"""


def side(cur, up):
    o = f'<nav class="side" aria-label="목차"><a class="home" href="{up}index.html">장애 주입 교안</a><ol>'
    for i, c in enumerate(CH, 1):
        me = c["slug"] == cur
        o += f'<li><a href="{up}lessons/{c["slug"]}.html"{" aria-current=page" if me else ""}>{i}. {c["nav"]}</a>'
        if me:
            o += "<ol>" + "".join(f'<li><a href="#{k["key"]}">{e(k["title"])}</a></li>' for k in c["cases"]) + "</ol>"
        o += "</li>"
    return o + "</ol></nav>\n<main>\n"


FOOT = "</main></div>\n<script src=\"{up}assets/rig.js\"></script>\n</body>\n</html>\n"


def case(k):
    vs = k["vars"]
    ids = "".join(f'<span><span class="id">{x["id"]}</span> {DAY[x["day"]]}</span>' for x in vs)
    tabs = ""
    if len(vs) > 1:
        tabs = '<div class="vars" role="group" aria-label="스크립트 고르기">' + "".join(
            f'<button aria-pressed="{str(i == 0).lower()}"><span class="mono">{x["id"]}</span><br>{e(x["label"])}</button>' for i, x in enumerate(vs)) + "</div>"
    data = json.dumps([dict(id=x["id"], base=x["base"], steps=x["steps"]) for x in vs], ensure_ascii=False).replace("</", "<\\/")
    inv = f'<p class="inv"><b>시험 무효를 가려내기.</b> {k["inv"]}</p>' if k.get("inv") else ""
    return f"""<article class="case" id="{k["key"]}">
<div class="ids">{ids}</div>
<h2>{e(k["title"])}</h2>
{tabs}<div class="play"></div>
<script type="application/json">{data}</script>
<div class="facts">
<div><h3>어떻게 만드나</h3><p>{k["how"]}</p></div>
<div><h3>왜 필요한가</h3><p>{k["why"]}</p></div>
<div><h3>통과 기준</h3><ul>{"".join(f"<li>{x}</li>" for x in k["ok"])}</ul></div>
<div><h3>되돌리기</h3><p>{k["undo"]}</p></div>
</div>
{inv}<details><summary>핵심 코드 보기</summary><pre><code>{e(k["code"])}</code></pre></details>
</article>
"""


KEY = """<ul class="key"><li style="--c:var(--ok)"><i></i>정상</li><li style="--c:var(--bad)"><i></i>장애</li><li style="--c:var(--warn)"><i></i>느림, 대기, 주의</li><li style="--c:var(--fix)"><i></i>복구 중</li></ul>"""


def lesson(i, c):
    q, opts, right, ans = c["quiz"]
    n = sum(len(k["vars"]) for k in c["cases"])
    o = head(f'{i}. {c["title"]} · 장애 주입 교안', "../") + side(c["slug"], "../")
    o += f'<h1>{e(c["title"])}</h1>\n<p class="lead">{c["lead"]}</p>\n<p>이 단원의 스크립트는 {n}개다. 그림 아래의 단계를 눌러 가며 본다.</p>\n{KEY}\n'
    o += '<div class="quiz"><h3>먼저 예측해 보기</h3><p>' + e(q) + '</p><div class="opts">' + "".join(
        f'<button{" data-ok" if j == right else ""}>{e(x)}</button>' for j, x in enumerate(opts)) + f'</div><p class="ans" hidden aria-live="polite">{e(ans)}</p></div>\n'
    o += "".join(case(k) for k in c["cases"])
    o += "<section><h2>확인 문제</h2>" + "".join(
        f'<div class="qa"><p><b>{e(a)}</b></p><details><summary>답 보기</summary><p>{e(b)}</p></details></div>' for a, b in c["qa"]) + "</section>\n"
    prev = f'<a href="{CH[i-2]["slug"]}.html">이전: {CH[i-2]["title"]}</a>' if i > 1 else '<a href="../index.html">처음으로</a>'
    nxt = f'<a href="{CH[i]["slug"]}.html">다음: {CH[i]["title"]}</a>' if i < len(CH) else '<a href="../index.html">전체 목록으로</a>'
    return o + f'<div class="pager">{prev}{nxt}</div>\n' + FOOT.format(up="../")


def index():
    rows = [dict(id=x["id"], day=x["day"], ch=c["slug"], nav=c["nav"], t=k["title"] + (f' ({x["label"]})' if x["label"] else ""), hit=hits(x))
            for c in CH for k in c["cases"] for x in k["vars"]]
    n = len(rows)
    o = head("장애 주입 교안: 복제 소프트웨어를 일부러 망가뜨리는 법", "") + side("", "")
    o += f"""<h1>정기 테스트는 매일 밤 무엇을 어떻게 망가뜨리나</h1>
<p class="lead">Windows 서버의 디스크를 다른 서버로 실시간 복제하는 소프트웨어가 있다. 정기 테스트는 이 소프트웨어에 일부러 장애를 일으키고 스스로 회복하는지 본다. 장애를 일으키는 스크립트 {n}개를 그림으로 설명한다.</p>

<section><h2>실험 장치에서 망가뜨릴 곳을 골라 보기</h2>
<p>부품이나 연결선을 누르면 그곳을 건드리는 스크립트가 나온다. 서버 전체의 장애는 서버 이름 쪽 빈 곳을 누른다.</p>
<div class="map"><div class="scroll" id="map"></div><div id="hits" aria-live="polite"></div></div>
<table><caption hidden>부품 설명</caption><tbody>
<tr><td><b>파일 필터</b></td><td>커널에서 파일 쓰기를 지켜보고 변경을 알려 준다.</td></tr>
<tr><td><b>저널 수집기</b></td><td>필터가 알려 준 변경을 순서대로 모아 엔진에 넘긴다.</td></tr>
<tr><td><b>복제 엔진</b></td><td>변경을 실시간 연결로 보내고, 대상에서는 받아서 적용한다.</td></tr>
<tr><td><b>초기복제</b></td><td>처음 한 번 디스크를 통째로 옮긴다. 끝나면 물러난다.</td></tr>
<tr><td><b>에이전트</b></td><td>서버마다 하나씩 있다. 지시를 받아 실행하고 상태를 보고한다.</td></tr>
<tr><td><b>관리 서버</b></td><td>시작, 중지, 복구를 지시한다. 데이터는 지나가지 않는다.</td></tr>
</tbody></table></section>

<section><h2>단원</h2><ol class="chap">"""
    for i, c in enumerate(CH, 1):
        o += f'<li><span class="n">{i}</span><div><a href="lessons/{c["slug"]}.html">{e(c["title"])}</a><p>{e(c["desc"])}</p></div><span class="c">스크립트 {sum(len(k["vars"]) for k in c["cases"])}개</span></li>'
    o += """</ol></section>

<section><h2>모든 스크립트가 따르는 다섯 가지 원칙</h2>
<table><tbody>
<tr><td><b>정상에서 시작</b></td><td>장애를 넣기 직전에 상태를 다시 확인한다. 이미 고장 나 있었다면 시험이 아니다.</td></tr>
<tr><td><b>대상은 하나</b></td><td>끊을 연결이나 죽일 프로세스를 정확히 하나로 좁힌다. 0개나 여러 개면 멈춘다.</td></tr>
<tr><td><b>장애 중에도 쓰기</b></td><td>장애 구간에 쓴 데이터가 있어야 유실을 찾을 수 있다.</td></tr>
<tr><td><b>반드시 원상 복구</b></td><td>오류가 나도 실행되는 자리에 되돌리는 코드를 둔다.</td></tr>
<tr><td><b>상태를 믿지 않고 비교</b></td><td>"정상"이라는 보고만으로 통과시키지 않는다. 표지 파일의 해시나 폴더 전체를 비교한다.</td></tr>
</tbody></table>
<p>전체 비교는 볼륨마다 내용, 크기, 속성, 시각, ACL(Access Control List, 접근 권한), ADS(Alternate Data Stream, 숨은 부가 데이터)까지 본다.</p></section>

<section><h2>결과를 읽는 법</h2>
<table><tbody>
<tr><td><b>통과</b> Pass</td><td>통과 기준을 모두 만족했다.</td></tr>
<tr><td><b>실패</b> Fail</td><td>기준을 어겼다. 소프트웨어의 문제일 수 있다.</td></tr>
<tr><td><b>오류</b> Error</td><td>시험 자체가 제대로 돌지 못했다.</td></tr>
<tr><td><b>건너뜀</b> Skip</td><td>장애가 뜻대로 걸리지 않아 판정하지 않는다. 통과가 아니다.</td></tr>
</tbody></table></section>

<section><h2>스크립트 이름 읽기</h2>
<table><tbody>
<tr><td class="id">L2-N</td><td>N은 Network, 네트워크 장애</td></tr>
<tr><td class="id">L2-P</td><td>P는 Process, 프로세스 장애</td></tr>
<tr><td class="id">L2-S</td><td>S는 System, 저장소와 시스템 장애</td></tr>
<tr><td class="id">L3-D</td><td>D는 Disaster, 전원 차단 같은 재난</td></tr>
<tr><td class="id">IT-AG</td><td>Integration Test, Abnormal General. 시험용 관리 서버로 하는 통합 시험</td></tr>
<tr><td class="id">IT-MST</td><td>MST는 Master. 실제 관리 서버로 하는 통합 시험</td></tr>
<tr><td class="id">BIS, JA, FLT, MDP</td><td>차례로 초기복제(Block Initial Sync), 저널 수집기(Journal Agent), 파일 필터(Filter), 복제 엔진</td></tr>
</tbody></table>
<p>저장소의 <code>scenarios</code> 폴더에서 이 이름을 검색하면 원본 스크립트를 찾을 수 있다.</p></section>

<section><h2>전체 목록</h2>
<p>한 번에 다 돌리면 하룻밤을 넘기므로 요일별로 나눠 돈다. 토요일은 매일 도는 것만 돈다.</p>
<div class="vars" id="days" role="group" aria-label="요일로 고르기"><button aria-pressed="true">전체</button><button data-d="A" aria-pressed="false">월, 목</button><button data-d="B" aria-pressed="false">화, 금</button><button data-d="C" aria-pressed="false">수, 일</button><button data-d="D" aria-pressed="false">매일</button></div>
<div class="scroll"><table id="list"><thead><tr><th>스크립트</th><th>하는 일</th><th>단원</th><th>요일</th></tr></thead><tbody>"""
    o += "".join(f'<tr data-d="{r["day"]}"><td><a class="id" href="lessons/{r["ch"]}.html#{r["id"]}">{r["id"]}</a></td><td>{e(r["t"])}</td><td>{r["nav"]}</td><td>{DAY[r["day"]]}</td></tr>' for r in rows)
    o += f"""</tbody></table></div></section>

<section><h2>따라 해 볼 때</h2><p>여기 나오는 명령은 서버를 멈추거나 데이터를 망가뜨린다. 버려도 되는 가상 머신에서, 되돌릴 체크포인트를 만든 뒤에만 쓴다. 코드는 원리를 보여 주려고 줄인 것이라 그대로는 돌지 않는다.</p></section>
<footer>2026-12-30 정기 테스트 구성을 기준으로 정리했다. 장애를 일으키지 않는 정상 동작, 성능, 보안 시험은 뺐다.</footer>
<script type="application/json" id="all">{json.dumps(rows, ensure_ascii=False)}</script>
"""
    return o + FOOT.format(up="")


if __name__ == "__main__":
    (ROOT / "index.html").write_text(index(), encoding="utf-8", newline="\n")
    for i, c in enumerate(CH, 1):
        (ROOT / "lessons" / f'{c["slug"]}.html').write_text(lesson(i, c), encoding="utf-8", newline="\n")
    print("scripts:", sum(len(k["vars"]) for c in CH for k in c["cases"]))
