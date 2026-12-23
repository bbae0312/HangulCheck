"""Static reports. The browser only filters the rows scored by Python."""
from html import escape
import json
from pathlib import Path
from string import Template

from .core import STATUSES

LABEL = {"regression": "새 오류", "fixed": "개선", "persistent": "기존 오류",
         "passed": "정답 유지", "missing": "누락"}
CATEGORIES = {"TIME": "시각", "MONTH": "월", "COUNT": "수량", "CODE": "코드"}


def percent(n, d):
    return f"{n/d:.1%}" if d else "—"


def console_summary(data):
    s = data["summary"]
    n = s["paired"]
    title = "HangulCheck demo" if data.get("demo") else "HangulCheck"
    return (f"{title} | paired {n}/{s['total']} | "
            f"{percent(s['baseline_correct'], n)} -> {percent(s['candidate_correct'], n)}\n"
            + " | ".join(f"{key} {s[key]}" for key in STATUSES))


def render_row(row):
    status = row["status"]
    category = row["category"]
    def prediction(side):
        value = row[side]
        return escape(value) if value is not None else '<em>출력 없음</em>'
    return (
        f'<tr data-status="{status}" data-category="{escape(category)}">'
        f'<td><span class="tag {status}">{LABEL[status]}</span>'
        f'<small>{escape(row["id"])} · {escape(CATEGORIES.get(category, category))}</small></td>'
        f'<td data-name="입력">{escape(row["input"])}</td>'
        f'<td data-name="기준">{prediction("baseline")}</td>'
        f'<td data-name="변경">{prediction("candidate")}</td>'
        f'<td data-name="허용"><span>{"<br>".join(map(escape, row["accepted"]))}</span></td></tr>'
    )


def render_html(data):
    s = data["summary"]
    n = s["paired"]
    if s["missing"]:
        headline = f'출력 {s["missing"]}건이 누락됐어요'
    elif s["regression"]:
        headline = f'새로 틀린 문장이 {s["regression"]}건 있어요'
    else:
        headline = "새로 틀린 문장이 없어요"
    tabs = "".join(
        f'<button type="button" data-key="{key}" aria-pressed="{str(key=="all").lower()}">'
        f'{label} <b>{count}</b></button>'
        for key, label, count in [("all","전체",s["total"])] +
        [(key, LABEL[key], s[key]) for key in STATUSES]
    )
    options = "".join(f'<option value="{escape(c)}">{escape(CATEGORIES.get(c, c))}</option>'
                      for c in data["categories"])
    ordered = sorted(data["rows"], key=lambda row: STATUSES.index(row["status"]))
    template = Template(Path(__file__).with_name("report.html").read_text(encoding="utf-8"))
    return template.substitute(
        mode="학습용 예문 · 모의 규칙" if data.get("demo") else "CSV 비교 결과",
        total=s["total"], n=n, headline=headline,
        before=percent(s["baseline_correct"], n), after=percent(s["candidate_correct"], n),
        b=s["baseline_correct"], a=s["candidate_correct"], fixed=s["fixed"],
        errors=s["regression"], tabs=tabs, options=options,
        rows="".join(map(render_row, ordered)),
    )


def write_report(data, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out/"report.html").write_text(render_html(data), encoding="utf-8")
    (out/"report.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8")
