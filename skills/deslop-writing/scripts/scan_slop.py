#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deslop-writing 辅助脚本：机械线索定位（scan）与改稿前后对账（--before）。

设计原则（对齐 SKILL.md）：
1. 只标出「该看哪一行、用哪道检验判断」，不输出“AI 率”打分，也不直接判定必改。
2. 自动跳过 front matter 与 fenced code blocks（```...```）。
3. 传入 --before <原稿> 时，自动对比改前改后的数字、限定词与“换马甲”句式，防止误删边界或凭空编造数字。

用法：
  python3 .cursor/skills/deslop-writing/scripts/scan_slop.py <稿件.md>
  python3 .cursor/skills/deslop-writing/scripts/scan_slop.py <改后.md> --before <原稿.md>
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

RULES: List[Tuple[str, str, re.Pattern[str]]] = [
    (
        "删除检验·报幕/预判标签",
        "删掉这句读者少知道什么？",
        re.compile(
            r"(值得注意的是|需要指出的是|显而易见|不难发现|众所周知|总而言之|综上所述|"
            r"说白了|坦率地讲|老实讲|不得不说|说实话|本文将从|下面分.{1,6}讲|先看.{1,15}再看)"
        ),
    ),
    (
        "换题检验·空泛拔高",
        "换个同类主语还成立吗？有事实撑着吗？",
        re.compile(
            r"(至关重要|里程碑|前所未有|质的飞跃|保驾护航|奠定了坚实基础|"
            r"不言而喻|赋能|抓手|心智|全链路|组合拳)"
        ),
    ),
    (
        "压平检验·对称/假揭示",
        "拆掉对仗后，两边前文都有事实依据吗？",
        re.compile(
            r"(不是.{1,28}而是|不在于.{1,28}而在于|不仅.{1,28}更|与其说.{1,28}不如说|"
            r"看似.{1,24}实则|问题不只在.{1,24}更在|背后的底层逻辑|本质上.{0,6}是)"
        ),
    ),
    (
        "压平检验·弱动词/假被动",
        "能还原成具体谁对什么做了什么吗？",
        re.compile(
            r"((通过)?(进行|实现|推动|构建|打造)了?.{1,14}(化|性|闭环|体系|机制|生态|壁垒|治理|升级|提升)|"
            r"被证明能够|被认为是.{1,12}的关键)"
        ),
    ),
    (
        "关系检验·空转推导链",
        "前后有新证据吗？能填进具体因为/所以/条件吗？",
        re.compile(r"(这意味着|这说明|由此可见|正因如此|换言之)"),
    ),
]

QUALIFIER_RE = re.compile(
    r"(可能|或许|大概|约|大约|多数|部分|初步|尚未|暂未|截至|仅在|只在|预印本|推测|未必|不一定)"
)
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?%?")
BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*")
BOLD_LABEL_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\*\*[^*]+\*\*\s*[：:]")
EXAMPLE_MARKER_RE = re.compile(r"(❌|原稿[：:]|错误示范|反例[：:])")


def iter_prose_lines(text: str) -> List[Tuple[int, str]]:
    """返回去掉 front matter 和代码块后的 (行号, 内容) 列表。"""
    lines = text.splitlines()
    out: List[Tuple[int, str]] = []
    in_code = False
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1
    for idx in range(i, len(lines)):
        raw = lines[idx]
        stripped = raw.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code = not in_code
            continue
        if in_code:
            continue
        out.append((idx + 1, raw))
    return out


def analyze_doc(text: str) -> Dict:
    prose = iter_prose_lines(text)
    h2, h3 = [], []
    paras: List[Tuple[int, str]] = []
    bold_count = 0
    dense_bold_lines: List[Tuple[int, int]] = []
    bold_label_items = 0
    quote_blocks = 0
    dash_lines: List[Tuple[int, int, str]] = []
    long_de_lines: List[Tuple[int, int, str]] = []
    hits: Dict[str, List[Tuple[int, str, bool]]] = {r[0]: [] for r in RULES}

    prev_quote = False
    in_example_quote = False
    for ln, line in prose:
        s = line.strip()
        if not s:
            prev_quote = False
            in_example_quote = False
            continue
        if s.startswith("![") or s.startswith("<!--"):
            continue
        if s.startswith("## "):
            h2.append((ln, s[3:].strip()))
            continue
        if s.startswith("### "):
            h3.append((ln, s[4:].strip()))
            continue
        if s.startswith("# "):
            continue
        if s == "---":
            continue

        is_quote = s.startswith(">")
        if is_quote and not prev_quote:
            quote_blocks += 1
            in_example_quote = bool(EXAMPLE_MARKER_RE.search(s))
        elif not is_quote:
            in_example_quote = False
        prev_quote = is_quote

        is_example = bool(EXAMPLE_MARKER_RE.search(s)) or in_example_quote

        # 剥离行内代码与简短引语词条（如：禁“至关重要”、删掉“值得注意的是”），避免讨论词条时误报
        s_unquoted = re.sub(r"`[^`]+`|[“\"‘'][^”\"’'\n]{1,18}[”\"’']", " ", s)

        b_cnt = len(BOLD_RE.findall(s))
        bold_count += b_cnt
        if b_cnt >= 3 and not s.startswith("|") and not is_example:
            dense_bold_lines.append((ln, b_cnt))
        if BOLD_LABEL_ITEM_RE.match(line):
            bold_label_items += 1

        d_cnt = s_unquoted.count("——")
        if d_cnt > 0 and not is_example:
            dash_lines.append((ln, d_cnt, s[:70]))

        # 检查单句内连续多层“的”字定语包袱
        if not s.startswith("|") and not is_example:
            for clause in re.split(r"[。！？；\n]", s_unquoted):
                de_cnt = clause.count("的")
                if de_cnt >= 4 and len(clause) <= 65:
                    long_de_lines.append((ln, de_cnt, clause.strip()[:65]))
                    break

        if not s.startswith("|") and not s.startswith("-") and not re.match(r"^\d+\.", s) and not is_quote:
            clean_p = re.sub(r"`[^`]+`|\*\*|\[([^\]]+)\]\([^)]+\)", r"\1", s)
            if len(clean_p) >= 20:
                paras.append((ln, clean_p))

        scan_target = s if is_example else s_unquoted
        for name, _, pat in RULES:
            for m in pat.finditer(scan_target):
                snippet = scan_target[max(0, m.start() - 12) : min(len(scan_target), m.end() + 18)]
                hits[name].append((ln, f"…{snippet}…", is_example))

    char_total = sum(len( re.sub(r"\s+", "", line) ) for _, line in prose)
    p_lens = [len(p) for _, p in paras]
    mean_len = sum(p_lens) / len(p_lens) if p_lens else 0.0
    std_len = (
        math.sqrt(sum((x - mean_len) ** 2 for x in p_lens) / len(p_lens))
        if len(p_lens) > 1
        else 0.0
    )
    cv = (std_len / mean_len) if mean_len > 0 else 0.0

    # 提取非示例行的数字与限定词，用于前后对账
    non_example_text = "\n".join(
        line for _, line in prose if not EXAMPLE_MARKER_RE.search(line)
    )
    numbers = NUMBER_RE.findall(non_example_text)
    qualifiers = QUALIFIER_RE.findall(non_example_text)

    return {
        "char_total": char_total,
        "h2": h2,
        "h3": h3,
        "para_count": len(p_lens),
        "para_mean": mean_len,
        "para_cv": cv,
        "bold_count": bold_count,
        "bold_per_1k": (bold_count / char_total * 1000) if char_total else 0.0,
        "dense_bold_lines": dense_bold_lines,
        "bold_label_items": bold_label_items,
        "quote_blocks": quote_blocks,
        "dash_total": sum(c for _, c, _ in dash_lines),
        "dash_lines": dash_lines,
        "long_de_lines": long_de_lines,
        "hits": hits,
        "numbers": numbers,
        "qualifiers": qualifiers,
    }


def print_scan_report(path: Path, info: Dict) -> None:
    print(f"# 去 AI 味机械体检单：{path.name}")
    print("> 说明：以下仅为线索坐标，请结合《SKILL.md》五道检验与保留条件判断是否修改。\n")
    print("## 1. 全文与版式概览（供「读者检验」参考）")
    print(f"- 正文字数（不含代码块）：约 {info['char_total']} 字")
    print(
        f"- 标题层级：二级标题 {len(info['h2'])} 个，三级标题 {len(info['h3'])} 个"
        + ("  ⚠️ 三级标题偏密，检查是否把流动论述切碎了" if len(info["h3"]) > max(6, len(info["h2"]) * 2) else "")
    )
    print(
        f"- 正文自然段：{info['para_count']} 段，均长 {info['para_mean']:.0f} 字，长度变异系数 CV={info['para_cv']:.2f}"
        + ("  ⚠️ 段落长短高度整齐（CV<0.32），检查是否套用了固定段落模子" if info["para_count"] >= 6 and info["para_cv"] < 0.32 else "")
    )
    print(
        f"- 版式口气：加粗 {info['bold_count']} 处（{info['bold_per_1k']:.1f} 处/千字），"
        f"「粗体标签+冒号」列表 {info['bold_label_items']} 项，引用块 {info['quote_blocks']} 处"
    )
    if info["dense_bold_lines"]:
        locs = ", ".join(f"L{ln}({cnt}处)" for ln, cnt in info["dense_bold_lines"][:8])
        print(f"  - ⚠️ 单段密集加粗（≥3处）：{locs}")
    print(f"- 破折号（——）：正文非反例共 {info['dash_total']} 处")
    for ln, cnt, snip in info["dash_lines"][:8]:
        print(f"  - L{ln} ({cnt}处): {snip}")

    print("\n## 2. 分层线索坐标（供对应检验核查）")
    any_hit = False
    if info["long_de_lines"]:
        any_hit = True
        print(f"\n### [压平/读者检验·连环“的”字长定语]（共 {len(info['long_de_lines'])} 处）")
        for ln, cnt, snip in info["long_de_lines"][:10]:
            print(f"- L{ln} ({cnt}个“的”): {snip}")

    for name, question, _ in RULES:
        real_hits = [(ln, snip) for ln, snip, is_ex in info["hits"][name] if not is_ex]
        ex_cnt = sum(1 for _, _, is_ex in info["hits"][name] if is_ex)
        if not real_hits and not ex_cnt:
            continue
        any_hit = True
        note = f"（另有 {ex_cnt} 处位于反例示范中已略过）" if ex_cnt else ""
        print(f"\n### [{name}] — 自问：{question}（正文命中 {len(real_hits)} 处）{note}")
        for ln, snip in real_hits[:12]:
            print(f"- L{ln}: {snip}")
        if len(real_hits) > 12:
            print(f"- …其余 {len(real_hits) - 12} 处略")

    if not any_hit:
        print("- 未扫出明显的高频套路词或长定语包袱，请重点用肉眼核查全文骨架与段落逻辑。")


def print_diff_ledger(before_path: Path, after_path: Path, b_info: Dict, a_info: Dict) -> None:
    print("\n" + "=" * 60)
    print(f"# 改稿前后对账单：{before_path.name} -> {after_path.name}")
    print("## 1. 规模与版式变化")
    print(f"- 字数：{b_info['char_total']} -> {a_info['char_total']}")
    print(f"- 三级标题：{len(b_info['h3'])} -> {len(a_info['h3'])}")
    print(f"- 加粗总数：{b_info['bold_count']} -> {a_info['bold_count']}")
    print(f"- 破折号（非反例）：{b_info['dash_total']} -> {a_info['dash_total']}")

    b_nums = set(b_info["numbers"])
    a_nums = set(a_info["numbers"])
    added_nums = sorted(a_nums - b_nums)
    dropped_nums = sorted(b_nums - a_nums)

    print("\n## 2. 数字账本核对（严防自编数字或误删关键指标）")
    if added_nums:
        print(f"- ⚠️ 改后新增数字（请逐一核对是否由模型凭空编造）：{', '.join(added_nums[:20])}")
    else:
        print("- ✅ 未发现改后新增数字")
    if dropped_nums:
        print(f"- ℹ️ 改后减少的数字（确认是否属于允许精简的次要统计）：{', '.join(dropped_nums[:20])}")

    print("\n## 3. 限定词与确定程度核对")
    print(f"- 限定词出现总次数：{len(b_info['qualifiers'])} -> {len(a_info['qualifiers'])}")
    if len(a_info["qualifiers"]) < len(b_info["qualifiers"]) * 0.6 and len(b_info["qualifiers"]) >= 3:
        print("  - ⚠️ 限定词减少超过 40%！请重点核查是否把「可能/小样本/尚未验证」改成了绝对化断言。")

    print("\n## 4. 旧骨架换马甲监控")
    for name, _, _ in RULES:
        b_cnt = sum(1 for _, _, ex in b_info["hits"][name] if not ex)
        a_cnt = sum(1 for _, _, ex in a_info["hits"][name] if not ex)
        if b_cnt or a_cnt:
            flag = " ⚠️ 反弹增加！" if a_cnt > b_cnt else ""
            print(f"- {name}：{b_cnt} -> {a_cnt}{flag}")


def main() -> None:
    parser = argparse.ArgumentParser(description="去 AI 味机械线索定位与前后对账工具")
    parser.add_argument("target", type=Path, help="待检查或改后的 Markdown/文本文件")
    parser.add_argument("--before", type=Path, default=None, help="可选：改稿前的原文件，用于对账")
    args = parser.parse_args()

    if not args.target.exists():
        print(f"文件不存在：{args.target}", file=sys.stderr)
        sys.exit(1)

    target_text = args.target.read_text(encoding="utf-8")
    target_info = analyze_doc(target_text)
    print_scan_report(args.target, target_info)

    if args.before:
        if not args.before.exists():
            print(f"原稿文件不存在：{args.before}", file=sys.stderr)
            sys.exit(1)
        before_info = analyze_doc(args.before.read_text(encoding="utf-8"))
        print_diff_ledger(args.before, args.target, before_info, target_info)


if __name__ == "__main__":
    main()
