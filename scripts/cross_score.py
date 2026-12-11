#!/usr/bin/env python3
"""
Cross-score rewritten Japanese benchmark outputs using the linters and neural scorer
from the evaluated Agent Skills.

Usage:
    python scripts/cross_score.py --skills-dir ~/.gemini/config/skills --root .
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKILLS = [
    "yomiyasu",
    "natural-japanese",
    "kusami-nuki",
    "akapen",
    "stop-ai-slop-jp",
    "humanizer-ja",
    "humanizer-ja-editor",
]

ANCHORS_A = [
    "3.2秒",
    "0.8秒",
    "1.4%",
    "0.3%",
    "retry_limit=3",
    "60秒",
    "2026年11月",
    "2026年1月",
    "未承認",
]
ANCHORS_B = ["1か月", "11時間", "2〜3回"]


def run_cmd(args: list[str], cwd: Path) -> tuple[int, str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        args,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    return proc.returncode, proc.stdout, proc.stderr


def count_yomiyasu_lint(py: str, skills_dir: Path, rel_path: str, cwd: Path) -> int:
    script = skills_dir / "yomiyasu" / "scripts" / "yomiyasu_lint.py"
    if not script.exists():
        return -1
    _, out, _ = run_cmd([py, str(script), "--json", rel_path], cwd=cwd)
    try:
        data = json.loads(out)
        items = data.get("findings") or data.get("issues") or (data if isinstance(data, list) else [])
        return len(items)
    except Exception:
        m = re.search(r"(\d+)件", out)
        return int(m.group(1)) if m else -1


def count_nj_lint(py: str, skills_dir: Path, rel_path: str, cwd: Path) -> int:
    script = skills_dir / "natural-japanese" / "scripts" / "lint.py"
    if not script.exists():
        return -1
    _, out, _ = run_cmd([py, str(script), "--json", rel_path], cwd=cwd)
    try:
        data = json.loads(out)
        return len(data.get("findings", []))
    except Exception:
        return -1


def count_kusami_lint(py: str, skills_dir: Path, rel_path: str, cwd: Path) -> int:
    script = skills_dir / "kusami-nuki" / "scripts" / "kusami_lint.py"
    if not script.exists():
        return -1
    _, out, _ = run_cmd([py, str(script), rel_path], cwd=cwd)
    m = re.search(r"候補:\s*(\d+)件", out)
    return int(m.group(1)) if m else -1


def load_akapen(skills_dir: Path):
    scripts_path = skills_dir / "akapen" / "scripts"
    if not (scripts_path / "akapen.py").exists():
        return None, None, None
    sys.path.insert(0, str(scripts_path))
    import akapen  # type: ignore

    tok, sess = akapen.load_artifacts(akapen.DEFAULT_REPO, None)
    return akapen, tok, sess


def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-score Japanese humanizer benchmark outputs.")
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path.home() / ".gemini" / "config" / "skills",
        help="Directory containing installed Agent Skills.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root containing samples/ and outputs/.",
    )
    parser.add_argument(
        "--out-json",
        type=Path,
        default=None,
        help="Optional path to save JSON results.",
    )
    args = parser.parse_args()

    py = sys.executable
    root = args.root.resolve()
    skills_dir = args.skills_dir.expanduser().resolve()

    ak_mod, tok, sess = load_akapen(skills_dir)

    results = {"A": {}, "B": {}}
    configs = [
        ("A", "samples/sample_a_tech.md", ANCHORS_A),
        ("B", "samples/sample_b_essay.md", ANCHORS_B),
    ]

    for label, orig_rel, anchors in configs:
        print(f"\n================ SAMPLE {label} ================", flush=True)
        entries = [("ORIGINAL", orig_rel)] + [
            (skill, f"outputs/out_{skill}_{label.lower()}.md") for skill in SKILLS
        ]
        for name, rel_path in entries:
            fpath = root / rel_path
            txt = fpath.read_text(encoding="utf-8")
            missing = [a for a in anchors if a not in txt]
            y_cnt = count_yomiyasu_lint(py, skills_dir, rel_path, root)
            nj_cnt = count_nj_lint(py, skills_dir, rel_path, root)
            k_cnt = count_kusami_lint(py, skills_dir, rel_path, root)

            ak_sc, ak_lg = None, None
            if ak_mod is not None:
                clean_txt = ak_mod.strip_cited_markdown(txt)
                pt, ml, _, _, _ = ak_mod.score_text(tok, sess, clean_txt)
                ak_sc, ak_lg = round(pt, 1), round(ml, 2)

            results[label][name] = {
                "chars": len(txt),
                "missing_anchors": missing,
                "yomiyasu_lint": y_cnt,
                "nj_lint": nj_cnt,
                "kusami_lint": k_cnt,
                "akapen_score": ak_sc,
                "akapen_logit": ak_lg,
            }
            print(
                f"{name:22s} | len={len(txt):3d} | miss={len(missing)} | "
                f"yomi={y_cnt:2d} | nj={nj_cnt:2d} | kusa={k_cnt:2d} | "
                f"ak_sc={str(ak_sc):>5s} | logit={str(ak_lg):>6s}",
                flush=True,
            )

    if args.out_json:
        args.out_json.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nSaved results to {args.out_json}")


if __name__ == "__main__":
    main()
