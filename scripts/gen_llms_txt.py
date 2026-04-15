#!/usr/bin/env python3
"""
gen_llms_txt.py — docs/ + README.md + CLAUDE.md → 루트 llms.txt 생성.

Usage:
    python3 scripts/gen_llms_txt.py [--out llms.txt] [--dry-run]

llmstxt.org 스펙을 따른다. 토큰 5,000 이하는 ## Docs, 초과는 ## Optional.
"""

import argparse
import re
import sys
from pathlib import Path

try:
    import tiktoken
    _enc = tiktoken.get_encoding("cl100k_base")
    def count_tokens(t: str) -> int: return len(_enc.encode(t))
except ImportError:
    def count_tokens(t: str) -> int:
        return max(1, len(t) // 4)

ROOT = Path(__file__).resolve().parent.parent
DOCS_THRESHOLD = 5000
TOTAL_BUDGET = 25000

H1_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def extract_title(text: str, fallback: str) -> str:
    m = H1_RE.search(text)
    return m.group(1).strip() if m else fallback


def extract_summary(text: str) -> str:
    """H1 다음의 첫 문단을 간략 설명으로 사용 (`> 인용` 블록 제외)."""
    lines = text.splitlines()
    seen_h1 = False
    buf: list[str] = []
    for line in lines:
        if line.startswith("# ") and not seen_h1:
            seen_h1 = True
            continue
        if not seen_h1:
            continue
        if line.startswith("#"):
            break
        if line.strip().startswith(">"):
            continue
        if line.strip():
            buf.append(line.strip())
        elif buf:
            break
    text = " ".join(buf)
    if len(text) > 140:
        text = text[:137].rstrip() + "..."
    return text or "(설명 없음)"


def collect_sources() -> list[Path]:
    sources: list[Path] = []
    for name in ("README.md", "CLAUDE.md"):
        p = ROOT / name
        if p.exists():
            sources.append(p)
    docs = ROOT / "docs"
    if docs.is_dir():
        sources.extend(sorted(docs.glob("*.md")))
    return sources


def build_llms_txt(project_name: str, tagline: str, sources: list[Path]) -> str:
    docs_lines: list[str] = []
    optional_lines: list[str] = []
    total = 0

    for f in sources:
        text = f.read_text(encoding="utf-8")
        tokens = count_tokens(text)
        total += tokens
        title = extract_title(text, f.stem)
        summary = extract_summary(text)
        rel = f.relative_to(ROOT).as_posix()
        line = f"- [{title}]({rel}): {summary} _(~{tokens} tokens)_"
        (docs_lines if tokens <= DOCS_THRESHOLD else optional_lines).append(line)

    parts = [f"# {project_name}", "", f"> {tagline}", ""]
    if total > TOTAL_BUDGET:
        parts.append(f"> ⚠ 전체 문서 토큰 합계 {total} > {TOTAL_BUDGET}. 분할 권장.")
        parts.append("")

    if docs_lines:
        parts += ["## Docs", ""] + docs_lines + [""]
    if optional_lines:
        parts += ["## Optional", ""] + optional_lines + [""]

    return "\n".join(parts).rstrip() + "\n"


def read_project_meta() -> tuple[str, str]:
    """CLAUDE.md의 H1에서 프로젝트명 추출. README.md의 blockquote에서 tagline."""
    project_name = ROOT.name
    tagline = "프로젝트 인덱스 (AI 에이전트용)"

    claude = ROOT / "CLAUDE.md"
    if claude.exists():
        text = claude.read_text(encoding="utf-8")
        m = H1_RE.search(text)
        if m:
            raw = m.group(1).strip()
            project_name = raw.split(":", 1)[-1].strip() if ":" in raw else raw

    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        for line in text.splitlines():
            s = line.strip()
            if s.startswith(">"):
                tagline = s.lstrip("> ").strip() or tagline
                break

    return project_name, tagline


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate llms.txt from docs/")
    parser.add_argument("--out", type=Path, default=ROOT / "llms.txt")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sources = collect_sources()
    if not sources:
        print("WARN: 소스 문서가 없습니다 (README.md, CLAUDE.md, docs/*.md).", file=sys.stderr)

    project_name, tagline = read_project_meta()
    content = build_llms_txt(project_name, tagline, sources)

    if args.dry_run:
        sys.stdout.write(content)
        return 0

    args.out.write_text(content, encoding="utf-8")
    print(f"✓ {args.out.relative_to(ROOT)} ({count_tokens(content)} tokens, {len(sources)} sources)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
