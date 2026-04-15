#!/usr/bin/env python3
"""
token_count.py — 파일/디렉토리의 토큰 수를 계수한다 (OpenAI tiktoken 기준).

Usage:
    python3 scripts/token_count.py <path> [<path> ...]
    python3 scripts/token_count.py docs/             # 디렉토리 재귀
    python3 scripts/token_count.py --budget 25000 docs/*.md

Output (stable, machine-readable):
    <tokens>\t<path>
"""

import argparse
import sys
from pathlib import Path

try:
    import tiktoken
except ImportError:
    print("ERROR: tiktoken이 설치되지 않았습니다. pip install tiktoken", file=sys.stderr)
    sys.exit(2)

ENCODING = "cl100k_base"  # GPT-4 / Claude 모두 근사치로 사용 가능


def count_tokens(text: str, enc) -> int:
    return len(enc.encode(text))


def iter_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.rglob("*.md")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"WARN: {p}가 없습니다.", file=sys.stderr)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description="Count tokens for files/directories")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--budget", type=int, default=None,
                        help="파일별 토큰 상한. 초과 파일이 있으면 exit 1.")
    args = parser.parse_args()

    try:
        enc = tiktoken.get_encoding(ENCODING)
    except Exception as e:
        print(f"ERROR: 인코딩 로드 실패: {e}", file=sys.stderr)
        return 2

    files = iter_files(args.paths)
    if not files:
        print("처리할 파일이 없습니다.", file=sys.stderr)
        return 2

    over_budget: list[tuple[int, Path]] = []
    total = 0

    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        n = count_tokens(text, enc)
        total += n
        print(f"{n}\t{f}")
        if args.budget is not None and n > args.budget:
            over_budget.append((n, f))

    print(f"---\nTotal: {total} tokens across {len(files)} files", file=sys.stderr)

    if over_budget:
        print(f"\nBudget 초과 ({args.budget} 토큰):", file=sys.stderr)
        for n, f in over_budget:
            print(f"  {n}\t{f}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
