#!/usr/bin/env python3
"""Initialize a domain mental-modeling workspace with Cognitive Canvas templates.

Usage:
  python3 init_domain.py "分布式系统" "解决高并发容灾与一致性两难"
  python3 init_domain.py "认知行为疗法" --minimal --out ./notes
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize a domain mental-modeling workspace.")
    parser.add_argument("domain", help="Target domain name (e.g. '分布式系统').")
    parser.add_argument(
        "motivation",
        nargs="?",
        default="从零建立该领域的底层因果网络与实战直觉。",
        help="Concrete problem or motivation for learning this domain.",
    )
    parser.add_argument("--minimal", action="store_true", help="Use the 1-page minimal canvas template.")
    parser.add_argument(
        "--out",
        default=".",
        help="Base output directory (creates <out>/domains/<domain>/; defaults to current directory).",
    )
    args = parser.parse_args()

    domain_name = args.domain.strip()
    if not domain_name:
        print("Error: domain name cannot be empty.", file=sys.stderr)
        return 1

    skill_root = Path(__file__).resolve().parent.parent
    tpl_name = "MINIMAL_CANVAS.md" if args.minimal else "COGNITIVE_CANVAS.md"
    template_path = skill_root / "references" / tpl_name
    if not template_path.exists():
        print(f"Error: template not found at {template_path}", file=sys.stderr)
        return 1

    domain_dir = Path(args.out).expanduser().resolve() / "domains" / domain_name
    domain_dir.mkdir(parents=True, exist_ok=True)

    today_str = datetime.now().strftime("%Y-%m-%d")
    content = template_path.read_text(encoding="utf-8")
    content = content.replace("[例如：微观经济学 / Rust异步运行时 / 认知行为疗法 / 推荐系统架构]", domain_name)
    content = content.replace("[例如：分布式共识算法 / 认知行为疗法 / 推荐系统微架构]", domain_name)
    content = content.replace("YYYY-MM-DD", today_str)
    content = content.replace("为什么要在此时吃透这个领域？要解决什么现实问题？", args.motivation.strip())
    content = content.replace("[例如：解决大促流量下跨机房写入一致性与用户超时两难]", args.motivation.strip())

    canvas_path = domain_dir / "CANVAS.md"
    canvas_path.write_text(content, encoding="utf-8")

    stage_files = {
        "01_materials_and_entities.md": (
            f"# {domain_name} - 阶段 1：感性素材与本体草图\n\n"
            "记录 3~5 个极端真实案例，提炼不超过 3~5 个不可简化底层实体及其外延边界。\n"
        ),
        "02_relational_topology.md": (
            f"# {domain_name} - 阶段 2：四维拓扑网络\n\n"
            "记录向上找根（母规律）、跨界同构映射、拮抗对偶与动力学因果回路。\n"
        ),
        "03_falsification_probing.md": (
            f"# {domain_name} - 阶段 3：红队反例击穿记录\n\n"
            "记录 3 个真实反直觉案例、隐蔽变量与模型的失效禁区。\n"
        ),
        "04_sparring_and_decisions.md": (
            f"# {domain_name} - 阶段 4：两难沙盒对练与产生式\n\n"
            "记录一线灰度两难决断、次生代价与沉淀的 IF-THEN 产生式。\n"
        ),
    }

    for filename, initial_content in stage_files.items():
        filepath = domain_dir / filename
        if not filepath.exists():
            filepath.write_text(initial_content, encoding="utf-8")

    print(f"[ok] Created domain workspace: {domain_dir}")
    print(f"     Canvas: {canvas_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
