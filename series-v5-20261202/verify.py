#!/usr/bin/env python3
"""Standard-library verification script for hair-series-v5-20261202 deliverables.

Supports --input-dir and --output-dir so the same evidence package can be
independently re-verified locally (e.g. on Minis) with Python 3 stdlib only.
Note: Passing automated checks verifies structural, anchor, 0-diff, link,
lock-phrase, and hash constraints only; it NEVER claims communication,
retention, or aesthetic effectiveness.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

EXPECTED_INPUT_HASHES: dict[str, str] = {
    "AUTHOR_SERIES_INDEX.md": "a34b5656294231309a18a7d0ecd215c4b9328f5c184b61ee4dc1b4fa5f48a546",
    "BASE_FRAMEWORK.md": "7f91fdd207c01f064a1c27daf9ed07a867c6dabc602a80cbf116dfba1b2d23de",
    "BASE_MOTHER.md": "8c3322abe62cafc3f7142659c4867bc9939b474a7f3033331d54e00a36f61338",
    "BASE_TRIAL.md": "5f0322aa8a17740851a2ca988004411a711535396f62a10ac8d3cf10ca74cf59",
    "BRIEF.md": "63b4911ea9b70e584847e13f42b283f25a9af7fb1e96fe37b0a9e0bf6f4ed364",
    "SOURCES.json": "da56d0460709ea28fbc11825b5b359b7a417c28b5305229574d40b25ef168a4f",
}

ALLOWED_LOCAL_MD_LINKS = {
    "FRAMEWORK.md",
    "MOTHER.md",
    "TRIAL.md",
    "CHANGES.md",
}

# Targeted source-position anchors:
# Each anchor verifies the quote exists in the EXACT specified line range or
# 1-based raw_ASR segment range inside SOURCES.json (NOT whole-file search),
# AND is cited inside the designated output markdown file(s).
# For series_c10_c11, only the 2nd markdown table column (subtitle column) is
# searched so analysis columns can never be treated as spoken quotes.
POSITION_ANCHORS: list[dict[str, Any]] = [
    # --- Heitao Dating 1: 高智感原稿01 (2 anchors) ---
    {
        "id": "dating_01_a1",
        "group": "heitao_dating_01",
        "source_key": "original7",
        "kind": "lines",
        "start": 88,
        "end": 91,
        "quote": "头发不用太整齐",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_01_a2",
        "group": "heitao_dating_01",
        "source_key": "original7",
        "kind": "lines",
        "start": 114,
        "end": 118,
        "quote": "还有篇论文没写完的",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_01_a3",
        "group": "heitao_dating_01",
        "source_key": "original7",
        "kind": "lines",
        "start": 130,
        "end": 133,
        "quote": "像是在组织语言",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    # --- Heitao Dating 2: 浅金豹纹原稿02 / C07 (3 anchors) ---
    {
        "id": "dating_02_a1",
        "group": "heitao_dating_02_c07",
        "source_key": "original7",
        "kind": "lines",
        "start": 142,
        "end": 145,
        "quote": "容易像是妈妈带儿子出来买衣服",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "dating_02_a2",
        "group": "heitao_dating_02_c07",
        "source_key": "original7",
        "kind": "lines",
        "start": 161,
        "end": 161,
        "quote": "颜色换成浅金",
        "targets": ["FRAMEWORK.md", "TRIAL.md"],
    },
    {
        "id": "dating_02_a3",
        "group": "heitao_dating_02_c07",
        "source_key": "original7",
        "kind": "lines",
        "start": 177,
        "end": 181,
        "quote": "多逛两家店的",
        "targets": ["FRAMEWORK.md", "TRIAL.md"],
    },
    # --- Heitao Dating 3: 蓝衬马甲 / C08 (2 anchors) ---
    {
        "id": "dating_03_a1",
        "group": "heitao_dating_03_c08",
        "source_key": "series_c08_c09",
        "kind": "lines",
        "start": 4,
        "end": 4,
        "quote": "以前我每次跟这种类型的朋友出去，都不知道该做点什么，话都说不出来",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_03_a2",
        "group": "heitao_dating_03_c08",
        "source_key": "series_c08_c09",
        "kind": "lines",
        "start": 11,
        "end": 11,
        "quote": "就有了一点复古又不太拘谨的感觉",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    # --- Heitao Dating 4: 西装短 / C09 (2 anchors) ---
    {
        "id": "dating_04_a1",
        "group": "heitao_dating_04_c09",
        "source_key": "series_c08_c09",
        "kind": "lines",
        "start": 13,
        "end": 13,
        "quote": "这种类型的女生非要找你出去玩，该换什么发型？（那真是恭喜你了）",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_04_a2",
        "group": "heitao_dating_04_c09",
        "source_key": "series_c08_c09",
        "kind": "lines",
        "start": 19,
        "end": 19,
        "quote": "明明很重视这次见面，却又不太愿意承认的体面",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    # --- Heitao Dating 5: 浅金黑框 / C10 (subtitle column only, 3 anchors) ---
    {
        "id": "dating_05_a1",
        "group": "heitao_dating_05_c10",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 36,
        "end": 39,
        "quote": "秋天到了",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_05_a2",
        "group": "heitao_dating_05_c10",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 59,
        "end": 60,
        "quote": "这里的关键是发根要有支撑",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_05_a3",
        "group": "heitao_dating_05_c10",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 81,
        "end": 83,
        "quote": "把菜单先递给你的",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    # --- Heitao Dating 6: 黑发卷发散步 / C11 (subtitle column only, 3 anchors) ---
    {
        "id": "dating_06_a1",
        "group": "heitao_dating_06_c11",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 110,
        "end": 111,
        "quote": "昨天自己给自己剪了个刘海",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_06_a2",
        "group": "heitao_dating_06_c11",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 118,
        "end": 119,
        "quote": "让她觉得你是来陪她散步的",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    {
        "id": "dating_06_a3",
        "group": "heitao_dating_06_c11",
        "source_key": "series_c10_c11",
        "kind": "subtitle_col_lines",
        "start": 158,
        "end": 159,
        "quote": "要不要再走走的含蓄",
        "targets": ["FRAMEWORK.md", "MOTHER.md"],
    },
    # --- Heitao Other Character Paths (03-07) ---
    {
        "id": "heitao_other_03",
        "group": "heitao_other",
        "source_key": "original7",
        "kind": "lines",
        "start": 196,
        "end": 197,
        "quote": "那就送你一个全新的发型吧",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "heitao_other_04",
        "group": "heitao_other",
        "source_key": "original7",
        "kind": "lines",
        "start": 226,
        "end": 227,
        "quote": "本来就有我一半帅气的人",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "heitao_other_05",
        "group": "heitao_other",
        "source_key": "original7",
        "kind": "lines",
        "start": 292,
        "end": 294,
        "quote": "一个看起来 有故事的人",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "heitao_other_06",
        "group": "heitao_other",
        "source_key": "original7",
        "kind": "lines",
        "start": 312,
        "end": 314,
        "quote": "还能不能自然的回到这个方向",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "heitao_other_07",
        "group": "heitao_other",
        "source_key": "original7",
        "kind": "lines",
        "start": 340,
        "end": 342,
        "quote": "而是把他原有的优势彻底放大",
        "targets": ["FRAMEWORK.md"],
    },
    # --- Siyuan 1: C06 西装长版 (2 anchors) ---
    {
        "id": "siyuan_c06_a1",
        "group": "siyuan_c06",
        "source_key": "c06_siyuan_transcript",
        "kind": "lines",
        "start": 1,
        "end": 4,
        "quote": "经常约会的朋友们都应该知道",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "siyuan_c06_a2",
        "group": "siyuan_c06",
        "source_key": "c06_siyuan_transcript",
        "kind": "lines",
        "start": 29,
        "end": 31,
        "quote": "做出升级 而不是改变",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "siyuan_c06_a3",
        "group": "siyuan_c06",
        "source_key": "c06_siyuan_transcript",
        "kind": "lines",
        "start": 39,
        "end": 41,
        "quote": "你会马上感受到他的压迫感",
        "targets": ["FRAMEWORK.md"],
    },
    # --- Siyuan 2: S07 温义飞 play(3) (2 anchors, 1-based raw segments) ---
    {
        "id": "siyuan_wenyifei_a1",
        "group": "siyuan_s07_wenyifei",
        "source_key": "siyuan_play(3).mp4.json",
        "kind": "segments",
        "start": 17,
        "end": 18,
        "quote": "这样给到我改动的空间就非常小",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "siyuan_wenyifei_a2",
        "group": "siyuan_s07_wenyifei",
        "source_key": "siyuan_play(3).mp4.json",
        "kind": "segments",
        "start": 26,
        "end": 29,
        "quote": "我就想保留它原本的感觉",
        "targets": ["FRAMEWORK.md"],
    },
    # --- Siyuan 3: S06 灰裤三套 play(1) (2 anchors, 1-based raw segments) ---
    {
        "id": "siyuan_huiku_a1",
        "group": "siyuan_s06_huiku",
        "source_key": "siyuan_play(1).mp4.json",
        "kind": "segments",
        "start": 11,
        "end": 12,
        "quote": "没关系 我们还有plan B",
        "targets": ["FRAMEWORK.md"],
    },
    {
        "id": "siyuan_huiku_a2",
        "group": "siyuan_s06_huiku",
        "source_key": "siyuan_play(1).mp4.json",
        "kind": "segments",
        "start": 24,
        "end": 26,
        "quote": "你也要摆出一种非常忙的样子",
        "targets": ["FRAMEWORK.md"],
    },
    # --- Siyuan 4: S09 黑色多轮 play(5) (1 anchor) ---
    {
        "id": "siyuan_blackmulti_a1",
        "group": "siyuan_s09_blackmulti",
        "source_key": "siyuan_play(5).mp4.json",
        "kind": "segments",
        "start": 15,
        "end": 16,
        "quote": "不能过度整齐",
        "targets": ["FRAMEWORK.md"],
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_source_slice(sources: dict[str, Any], anchor: dict[str, Any]) -> str:
    src = sources[anchor["source_key"]]
    kind = anchor["kind"]
    start = anchor["start"]
    end = anchor["end"]

    if kind == "lines":
        parts = [
            item["text"]
            for item in src["lines"]
            if start <= item["line"] <= end
        ]
        return "\n".join(parts)

    if kind == "subtitle_col_lines":
        parts = []
        for item in src["lines"]:
            if start <= item["line"] <= end:
                text = item["text"]
                # Parse markdown table row: | unit | subtitle_col | visual | relation | boundary |
                cols = [c.strip() for c in text.strip().strip("|").split("|")]
                if len(cols) >= 2:
                    parts.append(cols[1])
        return "\n".join(parts)

    if kind == "segments":
        parts = [
            seg["text"]
            for seg in src["segments"]
            if start <= seg["index"] <= end
        ]
        return "\n".join(parts)

    raise ValueError(f"Unsupported anchor kind: {kind}")


def parse_mother_cells(text: str) -> list[dict[str, str]]:
    """Parse ## M01..M18 sections extracting heading, 原句, 槽位, 承上启下."""
    lines = text.splitlines()
    cells: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    heading_re = re.compile(r"^## (M\d{2}｜L\d+–\d+)$")

    for line in lines:
        m = heading_re.match(line)
        if m:
            if current is not None:
                cells.append(current)
            current = {
                "heading": line,
                "id": m.group(1),
                "原句": "",
                "槽位": "",
                "承上启下": "",
            }
            continue
        if current is not None:
            if line.startswith("## ") or line.startswith("---"):
                cells.append(current)
                current = None
                continue
            for key in ("原句", "槽位", "承上启下"):
                prefix = f"- {key}："
                if line.startswith(prefix):
                    current[key] = line
    if current is not None:
        cells.append(current)
    return cells


def extract_body(text: str) -> str | None:
    m = re.search(
        r"<!--\s*BODY_START\s*-->(.*?)<!--\s*BODY_END\s*-->",
        text,
        flags=re.DOTALL,
    )
    return m.group(1).strip() if m else None


def extract_module_b_table_rows(framework_text: str) -> list[list[str]]:
    """Extract data rows of the Module B 6-case comparison table."""
    m = re.search(
        r"## 模块 B（层 1）.*?(?=\n## 模块 C（层 1）)",
        framework_text,
        flags=re.DOTALL,
    )
    if not m:
        return []
    section = m.group(0)
    rows: list[list[str]] = []
    for line in section.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        # Skip header and separator rows
        if cols and (cols[0].startswith("条目") or set(cols[0]) <= {"-", ":"}):
            continue
        rows.append(cols)
    return rows


def count_chinese_chars(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def run_verification(input_dir: Path, output_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    # 1. Input hashes check
    actual_hashes: dict[str, str] = {}
    hash_mismatches: list[str] = []
    for fname, expected_hash in EXPECTED_INPUT_HASHES.items():
        fpath = input_dir / fname
        if not fpath.exists():
            hash_mismatches.append(f"missing:{fname}")
            actual_hashes[fname] = "MISSING"
        else:
            h = sha256_file(fpath)
            actual_hashes[fname] = h
            if h != expected_hash:
                hash_mismatches.append(f"mismatch:{fname}")
    checks.append(
        {
            "id": "input_hashes_unchanged",
            "category": "integrity",
            "status": "pass" if not hash_mismatches else "fail",
            "details": {
                "checked_files": len(EXPECTED_INPUT_HASHES),
                "mismatches": hash_mismatches,
            },
        }
    )

    # Load input & output files
    sources = json.loads((input_dir / "SOURCES.json").read_text(encoding="utf-8"))
    base_mother_text = (input_dir / "BASE_MOTHER.md").read_text(encoding="utf-8")

    out_texts: dict[str, str] = {}
    missing_outputs: list[str] = []
    for fname in ("FRAMEWORK.md", "MOTHER.md", "TRIAL.md", "CHANGES.md"):
        p = output_dir / fname
        if not p.exists():
            missing_outputs.append(fname)
            out_texts[fname] = ""
        else:
            out_texts[fname] = p.read_text(encoding="utf-8")

    checks.append(
        {
            "id": "required_markdown_deliverables_exist",
            "category": "deliverables",
            "status": "pass" if not missing_outputs else "fail",
            "details": {"missing": missing_outputs},
        }
    )

    fw_text = out_texts["FRAMEWORK.md"]
    mother_text = out_texts["MOTHER.md"]
    trial_text = out_texts["TRIAL.md"]
    changes_text = out_texts["CHANGES.md"]

    # 2. Heitao dating 6-case comparison completeness & C06 exclusion from Heitao table
    table_rows = extract_module_b_table_rows(fw_text)
    expected_row_markers = [
        ("高智感原稿01", "非 `C01`"),
        ("浅金豹纹原稿02", "C07"),
        ("蓝衬马甲", "C08"),
        ("西装短", "C09"),
        ("浅金黑框", "C10"),
        ("黑发卷发散步", "C11"),
    ]
    table_issues: list[str] = []
    if len(table_rows) != 6:
        table_issues.append(f"expected 6 rows in Module B table, found {len(table_rows)}")
    else:
        for idx, (row, (m1, m2)) in enumerate(zip(table_rows, expected_row_markers), start=1):
            joined = " ".join(row)
            if len(row) != 5:
                table_issues.append(f"row {idx}: expected 5 columns, got {len(row)}")
            if m1 not in row[0] or m2 not in row[0]:
                table_issues.append(f"row {idx}: missing expected markers ({m1}, {m2}) in col 0")
            if not re.search(r"L\d+", joined):
                table_issues.append(f"row {idx}: missing line anchor L<num>")
            # Ensure C06 is NOT listed as a Heitao dating candidate row (mentioning C06 relation on C09 col0 is checked cleanly)
            if idx != 4 and ("C06" in row[0] or "1000070192" in row[0]):
                table_issues.append(f"row {idx}: C06/1000070192 must not be in Heitao 6-case table")
            if "1000070192" in joined:
                table_issues.append(f"row {idx}: 1000070192 should not be inside Heitao 6-case table")
    checks.append(
        {
            "id": "heitao_dating_6_cases_complete",
            "category": "content_structure",
            "status": "pass" if not table_issues else "fail",
            "details": {
                "row_count": len(table_rows),
                "issues": table_issues,
            },
        }
    )

    # 3. Targeted source-position anchor checks (exact line/segment range + subtitle-col-only for C10/C11)
    anchor_failures: list[dict[str, Any]] = []
    verified_anchors = 0
    for anchor in POSITION_ANCHORS:
        src_slice = extract_source_slice(sources, anchor)
        in_source = anchor["quote"] in src_slice
        missing_targets = [
            tf for tf in anchor["targets"] if anchor["quote"] not in out_texts.get(tf, "")
        ]
        if in_source and not missing_targets:
            verified_anchors += 1
        else:
            anchor_failures.append(
                {
                    "id": anchor["id"],
                    "source_key": anchor["source_key"],
                    "range": f"{anchor['start']}-{anchor['end']}",
                    "in_source_exact_range": in_source,
                    "missing_in_targets": missing_targets,
                }
            )
    checks.append(
        {
            "id": "source_position_anchors",
            "category": "evidence_anchors",
            "status": "pass" if not anchor_failures else "fail",
            "details": {
                "total_anchors": len(POSITION_ANCHORS),
                "verified_anchors": verified_anchors,
                "failures": anchor_failures,
                "note": "Checked against exact line/segment ranges in SOURCES.json (C10/C11 subtitle column only).",
            },
        }
    )

    # 4. MOTHER.md 18-cell verbatim 0-diff vs BASE_MOTHER.md
    base_cells = parse_mother_cells(base_mother_text)
    new_cells = parse_mother_cells(mother_text)
    mother_diffs: list[str] = []
    if len(base_cells) != 18:
        mother_diffs.append(f"BASE_MOTHER expected 18 cells, found {len(base_cells)}")
    if len(new_cells) != 18:
        mother_diffs.append(f"MOTHER expected 18 cells, found {len(new_cells)}")
    for idx, (bc, nc) in enumerate(zip(base_cells, new_cells), start=1):
        for field in ("heading", "原句", "槽位", "承上启下"):
            if bc[field] != nc[field]:
                mother_diffs.append(
                    f"cell {idx} ({bc['id']}) diff in {field}: base={bc[field]!r} vs new={nc[field]!r}"
                )
    # Scope and series variant checks in MOTHER.md
    mother_scope_issues: list[str] = []
    for req in (
        "黑桃约会系列",
        "单篇",
        "不是黑桃全账号通用母版",
        "变量选择索引",
        "为什么不能随意拼接各片梗",
        "C08",
        "C09",
        "C10",
        "C11",
        "不含用户已确认归属思远的 `C06`",
    ):
        if req not in mother_text:
            mother_scope_issues.append(f"missing_phrase:{req}")

    checks.append(
        {
            "id": "mother_18_cells_zero_diff",
            "category": "mother_integrity",
            "status": "pass" if (not mother_diffs and not mother_scope_issues) else "fail",
            "details": {
                "base_cell_count": len(base_cells),
                "new_cell_count": len(new_cells),
                "cell_diffs": mother_diffs,
                "scope_and_variant_issues": mother_scope_issues,
            },
        }
    )

    # 5. Framework 4-layer structure, exceptions, and attribution rules
    fw_required_phrases = [
        "共通判断 → 作者／系列 → 选同类母版 → 适配素材",
        "## 模块 A（层 0）：共通叙事逻辑与使用边界",
        "## 模块 B（层 1）：黑桃约会系列专用",
        "## 模块 C（层 1）：黑桃约会系列可套主干",
        "## 模块 D（层 2）：黑桃其他人物改造写法",
        "## 模块 E（层 3）：思远独立材料与路径",
        "## 模块 F：从共通到系列／素材再写全稿的调用方式",
        "## 模块 G：三种结论分开看",
        "沿用原库归属，本轮只读文本未逐条原片核作者",
        "2026-11-27 11:38",
        "不另编新 `S` 号",
        "待复核",
        "先给具体克制动作",
        "动作之后才后置说明保留原则",
        "没有一个必须被诊断、被修正的改造前顾客",
        "未明显做约会行为回扣",
        "开头完全不插独立的“我的建议是”句",
        "不另编新的派生统计数字",
        "03 徒弟金角",
        "04 吴老师",
        "05 被室友否定的男生",
        "06 总裁",
        "07 失恋男生",
    ]
    fw_missing = [p for p in fw_required_phrases if p not in fw_text]
    checks.append(
        {
            "id": "framework_layers_and_attribution",
            "category": "attribution_and_layers",
            "status": "pass" if not fw_missing else "fail",
            "details": {
                "checked_markers": len(fw_required_phrases),
                "missing_markers": fw_missing,
            },
        }
    )

    # 6. TRIAL.md BODY lock phrase, anti-drift, syntax fix, format & fact boundaries
    body = extract_body(trial_text)
    trial_issues: list[str] = []
    lock_phrase = "颜色换成浅金"
    body_lock_count = 0
    outside_lock_count = 0
    if body is None:
        trial_issues.append("missing BODY_START/BODY_END markers")
    else:
        body_lock_count = body.count(lock_phrase)
        outside_text = trial_text.replace(body, "")
        outside_lock_count = outside_text.count(lock_phrase)
        if body_lock_count != 1:
            trial_issues.append(f"expected lock phrase '{lock_phrase}' exactly 1 time in BODY, got {body_lock_count}")
        if outside_lock_count != 0:
            trial_issues.append(f"lock phrase '{lock_phrase}' should not repeat outside BODY, got {outside_lock_count}")

        forbidden_drift = [
            "挑衣",
            "选衣服",
            "拎袋",
            "提袋",
            "有主见",
            "选左边",
            "绕圈",
            "光换件衣服还不够",
        ]
        for w in forbidden_drift:
            if w in body:
                trial_issues.append(f"forbidden_drift_in_BODY:{w}")

        forbidden_format = ["[00:", "00:", "分镜", "镜头", "〔主干〕", "〔增强〕", "〔可压〕", "M01"]
        for w in forbidden_format:
            if w in body:
                trial_issues.append(f"forbidden_format_in_BODY:{w}")

        forbidden_new_facts = [
            "方圆脸",
            "长脸",
            "菱形脸",
            "发质",
            "发量",
            "软化",
            "锡纸烫",
            "摩根烫",
            "耳钉",
            "项链",
            "手表",
            "戒指",
        ]
        for w in forbidden_new_facts:
            if w in body:
                trial_issues.append(f"forbidden_new_fact_in_BODY:{w}")

        # Verify old syntax bug ("就是...耐心") is fixed while preserving meaning
        if re.search(r"就是[^。\n]*耐心", body):
            trial_issues.append("old_syntax_bug_persists: 造型就是耐心")
        for must_keep in ("难管", "多逛两家店", "耐心"):
            if must_keep not in body:
                trial_issues.append(f"missing_ending_meaning_in_BODY:{must_keep}")

        # Verify header explicitly declares self-set test, not user-locked, and candidate status
        for hdr_req in ("自设", "不是用户锁定", "未经用户认可", "不是通用框架有效性的证明"):
            # Accept slight wording match
            if hdr_req == "不是通用框架有效性的证明":
                if "通用框架有效性" not in trial_text:
                    trial_issues.append("missing_header_boundary:通用框架有效性")
            elif hdr_req not in trial_text:
                trial_issues.append(f"missing_header_boundary:{hdr_req}")

    checks.append(
        {
            "id": "trial_body_and_boundaries",
            "category": "trial_quality_and_bounds",
            "status": "pass" if not trial_issues else "fail",
            "details": {
                "body_lock_count": body_lock_count,
                "outside_lock_count": outside_lock_count,
                "issues": trial_issues,
            },
        }
    )

    # 7. Markdown relative link validation across all 4 docs
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    bad_links: list[dict[str, str]] = []
    valid_link_count = 0
    for fname, content in out_texts.items():
        for m in link_re.finditer(content):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://")):
                # External URLs are not expected in these candidate docs
                bad_links.append({"file": fname, "target": target, "reason": "unexpected_external_url"})
                continue
            path_part = target.split("#", 1)[0]
            if (
                "../" in target
                or target.startswith("/")
                or path_part not in ALLOWED_LOCAL_MD_LINKS
                or not (output_dir / path_part).exists()
            ):
                bad_links.append({"file": fname, "target": target, "reason": "invalid_or_missing_local_target"})
            else:
                valid_link_count += 1
    checks.append(
        {
            "id": "relative_links_valid",
            "category": "links",
            "status": "pass" if not bad_links else "fail",
            "details": {
                "valid_links": valid_link_count,
                "bad_links": bad_links,
            },
        }
    )

    # 8. CHANGES.md completeness (mapping, attribution corrections, reading list, uncompleted items)
    changes_required = [
        "旧模块 → 新层级位置映射表",
        "已归档的历史纠偏史",
        "作者归属与系列纠正明细",
        "2026-11-27 11:38",
        "本轮阅读清单与全量原文锚点索引",
        "真实未完成项与未验证边界",
        "不修改任何用户数据库",
        "不删除任何旧版本",
        "绝不代表成稿好看或传播有效",
    ]
    changes_missing = [p for p in changes_required if p not in changes_text]
    checks.append(
        {
            "id": "changes_completeness",
            "category": "traceability",
            "status": "pass" if not changes_missing else "fail",
            "details": {
                "checked_markers": len(changes_required),
                "missing_markers": changes_missing,
            },
        }
    )

    # 9. Candidate/non-claim boundaries and Chinese char length sanity
    char_counts = {fname: count_chinese_chars(content) for fname, content in out_texts.items()}
    boundary_issues: list[str] = []
    for fname in ("FRAMEWORK.md", "MOTHER.md", "TRIAL.md", "CHANGES.md"):
        if "未经用户认可" not in out_texts[fname] and "不是已认可定稿" not in out_texts[fname]:
            boundary_issues.append(f"{fname}:missing_unapproved_candidate_declaration")
    if char_counts["FRAMEWORK.md"] < 4000:
        boundary_issues.append(
            f"FRAMEWORK.md too short ({char_counts['FRAMEWORK.md']} Chinese chars); may be reduced to outline"
        )
    if "绝不以机检通过宣称传播有效或审美有效" not in fw_text:
        boundary_issues.append("FRAMEWORK.md missing non-claim of machine-check effectiveness")
    if "绝不代表成稿好看或传播有效" not in changes_text:
        boundary_issues.append("CHANGES.md missing non-claim of machine-check effectiveness")

    checks.append(
        {
            "id": "boundaries_and_completeness",
            "category": "governance",
            "status": "pass" if not boundary_issues else "fail",
            "details": {
                "chinese_char_counts": char_counts,
                "issues": boundary_issues,
            },
        }
    )

    passed = sum(1 for c in checks if c["status"] == "pass")
    failed = sum(1 for c in checks if c["status"] == "fail")

    unverified_items = [
        {
            "item": "原片连续原声逐字听审",
            "status": "unverified",
            "reason": "本轮仅读既有文本层（原稿附录、校订转写、抽帧字幕、机器转写），所有疑字原样保留，未复听原声。",
        },
        {
            "item": "黑桃约会6条及其他条目逐条原片作者核验",
            "status": "unverified",
            "reason": "仅 C06/1000070192 经用户 2026-11-27 11:38 确认归思远；其余条目沿用原库归属，本轮未逐条原片核作者。",
        },
        {
            "item": "C06 与 C09 旧库同人成品关系",
            "status": "unverified",
            "reason": "本轮未重核两片成品关联，保持待复核状态，不反向推导作者归属或断言互抄。",
        },
        {
            "item": "未展开正文的历史索引条目（C02-C05 及 S01-S05/S10/S11）",
            "status": "unverified",
            "reason": "本任务输入包未展开这些条目完整正文，仅按台账归层留档。",
        },
        {
            "item": "钩子吸引力、口播流畅度、留存、完播、咨询、成交与审美有效性",
            "status": "unverified",
            "reason": "自动校验仅覆盖结构、位置锚点、母版0-diff、锁句、链接与输入哈希，严禁以机检通过宣称传播或审美有效；需交由用户复审与真实发布验证。",
        },
    ]

    semantic_self_review = {
        "performed": True,
        "disclaimer": "人工语义自检仅用于排查逻辑、语病、主题偏移与归属边界，不代替用户认可，也不证明传播或审美有效。",
        "notes": [
            "FRAMEWORK.md 首屏即明确四步路由（共通判断→作者/系列→选同类母版→适配素材），并彻底分离层0共通逻辑、层1黑桃约会6条并排对照与主干例外、层2黑桃其他人物03-07、层3思远C06/温义飞/灰裤与黑色多轮。",
            "MOTHER.md 逐字0-diff保留18格，作用域收窄至高智感原稿01单篇，新增6条变量选择索引与C08/C09/C10/C11连续片段变式，未将思远C06列为黑桃母版。",
            "TRIAL.md 保持约会系列豹纹主线，未回潮挑衣拎袋偏题故事；首段从44字微压至38字无新增剧情；尾句修正“整套就是耐心”病句主干为“人看着像很难管，却透着愿意陪她多逛两家店的耐心”，语意通顺且无新增造型事实。",
            "CHANGES.md 完整映射所有旧模块到新层级并归档旧版重复失败史，列明归属纠正、阅读清单与真实未完成项。",
        ],
    }

    return {
        "schema_version": 1,
        "task_id": "hair-series-v5-20261202",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "non_claim_notice": "Automated checks verify structural completeness, exact source-position anchors, 0-diff mother cells, lock-phrase count, link integrity, and input hashes ONLY. They do NOT verify spoken audio, author identity on original video, aesthetic quality, or communication/retention effectiveness.",
        "input_hashes": actual_hashes,
        "summary": {
            "total_automated_checks": len(checks),
            "passed": passed,
            "failed": failed,
            "unverified_count": len(unverified_items),
            "overall_automated_status": "pass" if failed == 0 else "fail",
        },
        "checks": checks,
        "unverified_items": unverified_items,
        "semantic_self_review": semantic_self_review,
    }


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    default_repo_root = script_dir.parent
    default_input_dir = default_repo_root / "inputs" / "hair-series-v5-20261202"

    parser = argparse.ArgumentParser(description="Verify hair-series-v5-20261202 candidate deliverables.")
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=default_input_dir,
        help="Path to inputs/hair-series-v5-20261202 directory.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=script_dir,
        help="Path to series-v5-20261202 deliverables directory.",
    )
    parser.add_argument(
        "--write-checks",
        action="store_true",
        help="Write verification result (preserving history) to <output-dir>/checks.json.",
    )
    args = parser.parse_args()

    input_dir = args.input_dir.resolve()
    output_dir = args.output_dir.resolve()
    report = run_verification(input_dir, output_dir)

    checks_path = output_dir / "checks.json"
    if args.write_checks:
        history: list[dict[str, Any]] = []
        if checks_path.exists():
            try:
                old = json.loads(checks_path.read_text(encoding="utf-8"))
                if isinstance(old.get("history"), list):
                    history = old["history"]
            except Exception:
                history = []
        history.append(
            {
                "timestamp": report["generated_at"],
                "overall_automated_status": report["summary"]["overall_automated_status"],
                "passed": report["summary"]["passed"],
                "failed": report["summary"]["failed"],
                "failed_check_ids": [c["id"] for c in report["checks"] if c["status"] == "fail"],
            }
        )
        report["history"] = history
        checks_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    summary = report["summary"]
    print(
        f"[verify] status={summary['overall_automated_status']} "
        f"passed={summary['passed']}/{summary['total_automated_checks']} "
        f"failed={summary['failed']} unverified={summary['unverified_count']}"
    )
    for c in report["checks"]:
        print(f"  - {c['id']}: {c['status']}")
        if c["status"] == "fail":
            print(f"    details: {json.dumps(c['details'], ensure_ascii=False)}")

    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
