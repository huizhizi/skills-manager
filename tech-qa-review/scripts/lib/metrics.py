# -*- coding: utf-8 -*-
"""
metrics.py —— 技术周报的统计与盲区分析(纯标准库,无副作用)。

笔记(dict)约定字段:
    question, answer, category, tags(list[str]), recorded_at(str),
    status(str: 待复习/已掌握/存疑), status_updated_at(str), 分类来源(str), source(str), note(str)

对外主函数:compute(notes, config, today=None) -> dict
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from collections import defaultdict


DEFAULT_THRESHOLDS = {
    "similarity": 0.62,
    "small_sample_size": 5,
    "small_sample_similarity": 0.75,
    "stale_days": 14,
    "tag_min_freq": 2,
    "mastery_low_ratio": 0.5,
    "weak_category_min": 3,
    "weak_category_ratio": 0.4,
    "min_sample": 3,
}

_WORD = re.compile(r"[a-z0-9]+")
_PUNCT = re.compile(r"[^\w\u4e00-\u9fff\s]", re.UNICODE)


def get_thresholds(config: dict) -> dict:
    t = dict(DEFAULT_THRESHOLDS)
    user = (config or {}).get("thresholds", {})
    if isinstance(user, dict):
        for k in t:
            if k in user:
                try:
                    t[k] = float(user[k]) if isinstance(t[k], float) else int(user[k])
                except (TypeError, ValueError):
                    pass
    return t


def parse_date(value) -> date | None:
    if not value:
        return None
    s = str(value).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z",
                "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    if s.endswith("Z"):
        try:
            return datetime.fromisoformat(s[:-1] + "+00:00").date()
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(s).date()
    except ValueError:
        return None


def normalize(text: str) -> str:
    s = unicodedata.normalize("NFKC", str(text)).lower()
    s = _PUNCT.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def tokens(text: str) -> set[str]:
    s = normalize(text)
    out = set(_WORD.findall(s))
    for seg in re.findall(r"[\u4e00-\u9fff]+", s):
        if len(seg) == 1:
            out.add(seg)
        else:
            out.update(seg[i:i + 2] for i in range(len(seg) - 1))
    return out


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


class _DSU:
    def __init__(self, n: int):
        self.p = list(range(n))

    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def _status(note: dict) -> str:
    return str(note.get("status", "")).strip() or "待复习"


def _tags(note: dict) -> list[str]:
    v = note.get("tags", [])
    if isinstance(v, list):
        return [str(t).strip() for t in v if str(t).strip()]
    if isinstance(v, str) and v.strip():
        return [t.strip() for t in re.split(r"[,，、]", v) if t.strip()]
    return []


def compute(notes: list[dict], config: dict | None = None, today: date | None = None) -> dict:
    """计算全部指标与盲区。返回 dict 供 report_template 渲染。"""
    th = get_thresholds(config or {})
    notes = [n for n in (notes or []) if isinstance(n, dict)]
    today = today or date.today()
    n_total = len(notes)

    # 基础统计
    status_count = defaultdict(int)
    for n in notes:
        status_count[_status(n)] += 1
    n_mastered = status_count.get("已掌握", 0)
    n_pending = status_count.get("待复习", 0)
    n_doubt = status_count.get("存疑", 0)
    mastery_rate = round(n_mastered / n_total, 4) if n_total else 0.0

    # 本周新增(近 7 天)
    this_week = []
    for n in notes:
        d = parse_date(n.get("recorded_at"))
        if d and 0 <= (today - d).days <= 7:
            this_week.append(n)
    this_week.sort(key=lambda x: parse_date(x.get("recorded_at")) or date.min, reverse=True)

    # 分类统计
    cat_groups = defaultdict(list)
    for n in notes:
        cat_groups[str(n.get("category", "")).strip() or "其他"].append(n)
    cat_stats = []
    for cat, items in cat_groups.items():
        mastered = sum(1 for x in items if _status(x) == "已掌握")
        rate = mastered / len(items) if items else 0.0
        weak = len(items) >= th["weak_category_min"] and rate < th["weak_category_ratio"]
        cat_stats.append({
            "name": cat, "count": len(items), "mastered": mastered,
            "rate": round(rate, 4), "weak": weak,
        })
    cat_stats.sort(key=lambda x: (-x["count"], x["name"]))

    # 标签统计
    tag_freq = defaultdict(int)
    tag_mastered = defaultdict(int)
    for n in notes:
        for t in set(_tags(n)):
            tag_freq[t] += 1
            if _status(n) == "已掌握":
                tag_mastered[t] += 1
    tag_stats = []
    for t, freq in tag_freq.items():
        rate = tag_mastered[t] / freq if freq else 0.0
        tag_stats.append({"name": t, "freq": freq, "rate": round(rate, 4)})
    tag_stats.sort(key=lambda x: (-x["freq"], x["name"]))

    low_sample = n_total < th["min_sample"]

    # 盲区 1:重复踩坑(相似度聚类)
    duplicate_clusters = []
    if not low_sample:
        sim_th = th["small_sample_similarity"] if n_total < th["small_sample_size"] else th["similarity"]
        toks = [tokens(n.get("question", "")) for n in notes]
        dsu = _DSU(n_total)
        for i in range(n_total):
            for j in range(i + 1, n_total):
                if jaccard(toks[i], toks[j]) >= sim_th:
                    dsu.union(i, j)
        groups = defaultdict(list)
        for i in range(n_total):
            groups[dsu.find(i)].append(i)
        for idxs in groups.values():
            if len(idxs) >= 2:
                items = [notes[i] for i in idxs]
                items.sort(key=lambda x: parse_date(x.get("recorded_at")) or date.min)
                duplicate_clusters.append({
                    "size": len(items),
                    "questions": [str(x.get("question", "")).strip() for x in items],
                    "rec_ids": [str(x.get("id", "")) for x in items],
                })
        duplicate_clusters.sort(key=lambda x: -x["size"])
        duplicate_clusters = duplicate_clusters[:5]

    # 盲区 2:久置未复习
    stale = []
    buckets = defaultdict(int)
    for n in notes:
        if _status(n) not in ("待复习", "存疑"):
            continue
        d = parse_date(n.get("recorded_at"))
        if not d:
            continue
        age = (today - d).days
        if age < 7:
            buckets["<7天"] += 1
        elif age < 14:
            buckets["7-13天"] += 1
        elif age < 30:
            buckets["14-29天"] += 1
        else:
            buckets["≥30天"] += 1
        if age >= th["stale_days"]:
            stale.append({
                "question": str(n.get("question", "")).strip(),
                "age": age,
                "category": str(n.get("category", "")).strip(),
                "status": _status(n),
            })
    stale.sort(key=lambda x: -x["age"])
    stale = stale[:5]

    # 盲区 3:高频未掌握标签
    weak_tags = []
    if not low_sample:
        for t in tag_stats:
            if t["freq"] >= th["tag_min_freq"] and t["rate"] < th["mastery_low_ratio"]:
                weak_tags.append(t)
        weak_tags = weak_tags[:10]

    # 盲区 4:存疑清单
    doubts = [
        {"question": str(n.get("question", "")).strip(),
         "category": str(n.get("category", "")).strip(),
         "recorded_at": str(n.get("recorded_at", ""))}
        for n in notes if _status(n) == "存疑"
    ]
    doubts.sort(key=lambda x: x["recorded_at"], reverse=True)

    n_blind = len(duplicate_clusters) + len(stale) + len(weak_tags) + len(doubts)
    return {
        "generated_at": today.isoformat(),
        "total": n_total,
        "this_week": len(this_week),
        "this_week_notes": this_week,
        "pending": n_pending,
        "mastered": n_mastered,
        "doubt": n_doubt,
        "mastery_rate": mastery_rate,
        "blind_count": n_blind,
        "low_sample": low_sample,
        "thresholds": th,
        "categories": cat_stats,
        "tags": tag_stats,
        "duplicate_clusters": duplicate_clusters,
        "stale": stale,
        "stale_buckets": dict(buckets),
        "weak_tags": weak_tags,
        "doubts": doubts,
        "notes": notes,
    }
