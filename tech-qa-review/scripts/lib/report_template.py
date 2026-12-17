# -*- coding: utf-8 -*-
"""自包含 HTML 报告模板:内联 CSS/JS,零外链(满足资料库上传硬门)。"""
from __future__ import annotations

import html


def _esc(v) -> str:
    return html.escape(str(v)) if v is not None else ""


def _pct(rate: float) -> str:
    return f"{round(float(rate) * 100)}%"


def generate_html(m: dict, week: str) -> str:
    total = m["total"]
    cats = m["categories"]
    tags = m["tags"]
    notes = m["notes"]
    low = m["low_sample"]

    # 分类条形图
    max_c = max((c["count"] for c in cats), default=1) or 1
    cat_bars = "".join(
        f'<div class="bar-row"><span class="bar-label">{_esc(c["name"])}</span>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{c["count"]/max_c*100:.1f}%"></div></div>'
        f'<span class="bar-num">{c["count"]}</span>'
        f'{"<span class=badge-weak>薄弱</span>" if c["weak"] else ""}</div>'
        for c in cats
    ) or '<p class="empty">暂无数据</p>'

    # 分类折叠区
    cat_sections = []
    for c in cats:
        items = [n for n in notes if (str(n.get("category", "")).strip() or "其他") == c["name"]]
        cards = "".join(_note_card(n) for n in items)
        cat_sections.append(
            f'<details class="cat-fold"><summary>{_esc(c["name"])} · {len(items)} 条 · 掌握率 {_pct(c["rate"])}</summary>'
            f'<div class="fold-body">{cards}</div></details>'
        )
    cat_folds = "".join(cat_sections) or '<p class="empty">暂无数据</p>'

    # 本周新知识
    week_cards = "".join(_note_card(n) for n in m["this_week_notes"])

    # 重复踩坑
    if low:
        dup_html = '<p class="empty">样本不足,跳过重复踩坑分析</p>'
    elif m["duplicate_clusters"]:
        dup_html = "".join(
            f'<div class="blind-item"><b>疑似重复 · {c["size"]} 条</b><ul>'
            + "".join(f"<li>{_esc(q)}</li>" for q in c["questions"]) + "</ul></div>"
            for c in m["duplicate_clusters"]
        )
    else:
        dup_html = '<p class="empty">未发现明显重复提问</p>'

    # 久置未复习
    stale_html = "".join(
        f'<div class="blind-item"><b>{_esc(s["question"])}</b>'
        f'<span class="meta">{_esc(s["category"])} · 已搁置 {s["age"]} 天 · {_esc(s["status"])}</span></div>'
        for s in m["stale"]
    ) or '<p class="empty">暂无久置未复习的条目</p>'
    buckets = " · ".join(f'{_esc(k)}: {v}' for k, v in sorted(m["stale_buckets"].items()))

    # 高频未掌握标签
    if low:
        wt_html = '<p class="empty">样本不足,跳过标签盲区分析</p>'
    elif m["weak_tags"]:
        wt_html = "".join(
            f'<span class="chip chip-warn">#{_esc(t["name"])} · {t["freq"]}条 · 掌握率{_pct(t["rate"])}</span>'
            for t in m["weak_tags"]
        )
    else:
        wt_html = '<p class="empty">暂无高频未掌握标签</p>'

    # 存疑清单
    doubt_html = "".join(
        f'<div class="blind-item"><b>{_esc(d["question"])}</b>'
        f'<span class="meta">{_esc(d["category"])} · {_esc(d["recorded_at"])}</span></div>'
        for d in m["doubts"]
    ) or '<p class="empty">暂无存疑条目</p>'

    # 标签地图
    tag_html = "".join(
        f'<span class="chip">#{_esc(t["name"])} · {t["freq"]} · {_pct(t["rate"])}</span>'
        for t in tags[:40]
    ) or '<p class="empty">暂无标签</p>'

    # 全部笔记索引
    all_cards = "".join(_note_card(n, brief=True) for n in notes) or '<p class="empty">暂无笔记</p>'

    sample_notice = (
        '<div class="notice">样本不足(少于 3 条),盲区分析仅供参考,未做相似度聚类与标签盲区判断。</div>'
        if low else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>技术周报 {_esc(week)}</title>
<style>
:root{{--bg:#f7f8fa;--surface:#fff;--ink:#1f2329;--muted:#646a73;--line:#e5e6eb;--accent:#2563eb;--accent-soft:#eef4ff;--warn:#d97706;--warn-soft:#fff7e6;--ok:#16a34a;--red:#dc2626}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;line-height:1.6}}
.wrap{{max-width:960px;margin:0 auto;padding:32px 20px 64px}}
header h1{{font-size:28px;margin:0 0 6px}}header .sub{{color:var(--muted);font-size:14px}}
nav{{position:sticky;top:0;background:rgba(247,248,250,.95);backdrop-filter:blur(8px);padding:10px 0;margin:20px 0;border-bottom:1px solid var(--line);z-index:5;display:flex;gap:8px;flex-wrap:wrap}}
nav a{{font-size:13px;color:var(--muted);text-decoration:none;padding:4px 10px;border-radius:14px}}nav a:hover{{background:var(--accent-soft);color:var(--accent)}}
section{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:22px;margin-bottom:18px}}
h2{{font-size:18px;margin:0 0 16px;padding-left:10px;border-left:3px solid var(--accent)}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px}}
.stat{{background:var(--bg);border-radius:10px;padding:14px;text-align:center}}.stat .num{{font-size:26px;font-weight:700;color:var(--accent)}}.stat .lbl{{font-size:12px;color:var(--muted);margin-top:2px}}
.bar-row{{display:flex;align-items:center;gap:10px;margin:8px 0;font-size:13px}}.bar-label{{width:84px;text-align:right;color:var(--muted);flex-shrink:0}}.bar-track{{flex:1;background:var(--bg);border-radius:6px;height:16px;overflow:hidden}}.bar-fill{{height:100%;background:linear-gradient(90deg,#60a5fa,#2563eb);border-radius:6px}}.bar-num{{width:28px;color:var(--muted)}}
.badge-weak{{background:var(--warn-soft);color:var(--warn);font-size:11px;padding:1px 6px;border-radius:8px}}
.note{{border:1px solid var(--line);border-radius:10px;padding:14px;margin-bottom:10px;background:#fcfcfd}}.note .q{{font-weight:600;margin-bottom:6px}}.note .a{{font-size:13px;color:#374151;white-space:pre-wrap;max-height:160px;overflow:hidden}}.note .meta{{font-size:12px;color:var(--muted);margin-top:8px}}
.pill{{display:inline-block;font-size:11px;padding:1px 8px;border-radius:10px;margin-right:6px}}.pill-cat{{background:var(--accent-soft);color:var(--accent)}}.pill-status{{background:#f3f4f6;color:#4b5563}}.pill-doubt{{background:#fee2e2;color:var(--red)}}
.blind-item{{border-left:3px solid var(--warn);background:var(--warn-soft);border-radius:0 8px 8px 0;padding:10px 14px;margin-bottom:8px;font-size:13px}}.blind-item ul{{margin:6px 0 0;padding-left:18px}}.blind-item .meta{{display:block;color:var(--muted);font-size:12px;margin-top:4px}}
.subhead{{font-size:14px;font-weight:600;color:var(--muted);margin:18px 0 8px}}
.chip{{display:inline-block;background:var(--bg);border:1px solid var(--line);border-radius:14px;padding:3px 10px;font-size:12px;margin:3px 5px 3px 0;color:#374151}}.chip-warn{{background:var(--warn-soft);border-color:#fed7aa;color:var(--warn)}}
details.cat-fold{{border:1px solid var(--line);border-radius:8px;margin-bottom:8px;padding:10px 14px}}details.cat-fold summary{{cursor:pointer;font-weight:600}}details.cat-fold .fold-body{{margin-top:12px}}
.empty{{color:var(--muted);font-size:13px}}.notice{{background:var(--warn-soft);color:var(--warn);border-radius:8px;padding:10px 14px;font-size:13px;margin-bottom:16px}}
footer{{text-align:center;color:var(--muted);font-size:12px;margin-top:24px;line-height:1.8}}
@media(max-width:600px){{.wrap{{padding:20px 14px}}section{{padding:16px}}header h1{{font-size:22px}}}}
</style></head><body><div class="wrap">
<header><h1>技术周报 · {_esc(week)}</h1><div class="sub">生成日期 {_esc(m["generated_at"])} · 数据来源:主动记录的技术问答</div></header>
<nav><a href="#summary">摘要</a><a href="#new">本周新知识</a><a href="#blind">盲区雷达</a><a href="#cat">按分类查看</a><a href="#tags">标签地图</a><a href="#all">全部笔记</a><a href="#about">口径说明</a></nav>
{sample_notice}
<section id="summary"><h2>本周摘要</h2><div class="stats">
<div class="stat"><div class="num">{total}</div><div class="lbl">累计笔记</div></div>
<div class="stat"><div class="num">{m["this_week"]}</div><div class="lbl">本周新增</div></div>
<div class="stat"><div class="num">{m["pending"]}</div><div class="lbl">待复习</div></div>
<div class="stat"><div class="num">{_pct(m["mastery_rate"])}</div><div class="lbl">掌握率</div></div>
<div class="stat"><div class="num">{m["blind_count"]}</div><div class="lbl">盲区条目</div></div>
</div></section>

<section id="new"><h2>本周新知识</h2>{week_cards or '<p class="empty">本周暂无新增记录</p>'}</section>

<section id="blind"><h2>盲区雷达</h2>
<div class="subhead">重复踩坑(相似度聚类)</div>{dup_html}
<div class="subhead">久置未复习(≥14 天) · 分桶: {buckets}</div>{stale_html}
<div class="subhead">高频未掌握标签</div>{wt_html}
<div class="subhead">存疑清单</div>{doubt_html}
</section>

<section id="cat"><h2>按分类查看</h2>{cat_bars}
<div class="subhead">分类明细</div>{cat_folds}</section>

<section id="tags"><h2>知识点标签地图</h2><p class="sub">格式:#标签 · 出现次数 · 掌握率</p>{tag_html}</section>

<section id="all"><h2>全部笔记索引</h2>{all_cards}</section>

<section id="about"><h2>口径说明</h2>
<p class="sub">本报告仅基于用户主动记录的技术问答生成,未检索历史对话,也不代表全部提问。</p>
<p class="sub">盲区判定口径:重复踩坑=问题文本 Jaccard 相似度聚类;久置未复习=待复习/存疑且距记录日≥14 天;高频未掌握标签=出现≥2 次且掌握率&lt;50%;薄弱分类=笔记≥3 条且掌握率&lt;40%。样本不足 3 条时跳过聚类与标签盲区判断。</p>
<p class="sub">分类为自动初判,用户可随时在资料库表格中修改;手动修改过的条目标记为"人工",报告不再提示分类可能不准。</p>
</section>

<footer>tech-qa-review 自动生成 · 数据存储于 WorkBuddy 资料库</footer>
</div></body></html>"""


def _note_card(n: dict, brief: bool = False) -> str:
    q = _esc(n.get("question", ""))
    cat = _esc(n.get("category", ""))
    status = _esc(n.get("status", "待复习"))
    src = str(n.get("分类来源", "")).strip()
    tags = n.get("tags", [])
    if isinstance(tags, list):
        tag_html = "".join(f'<span class="pill">#{_esc(t)}</span>' for t in tags[:6])
    else:
        tag_html = ""
    status_cls = "pill-doubt" if status == "存疑" else "pill-status"
    src_html = '<span class="pill">分类:人工</span>' if src == "人工" else ""
    answer = ""
    if not brief:
        a = str(n.get("answer", ""))
        answer = f'<div class="a">{_esc(a[:900])}</div>'
    return (
        f'<div class="note"><div class="q">{q}</div>{answer}'
        f'<div class="meta"><span class="pill pill-cat">{cat}</span>'
        f'<span class="pill {status_cls}">{status}</span>{src_html}{tag_html}</div></div>'
    )
