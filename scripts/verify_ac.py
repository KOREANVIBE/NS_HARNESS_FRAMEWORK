#!/usr/bin/env python3
"""
verify_ac.py — step.md의 ```bash AC``` 블록을 추출해 실행·검증한다.

Usage:
    python3 scripts/verify_ac.py <task> [--step N] [--dry-run]

Exit codes:
    0 — 모든 AC 통과
    1 — AC 실패 또는 블록 누락
    2 — 파일/경로 오류
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AC_HEADER_RE = re.compile(r"^##\s+Acceptance\s+Criteria\s*$", re.MULTILINE | re.IGNORECASE)
BASH_BLOCK_RE = re.compile(r"```(?:bash|sh|shell)\s*\n(.*?)```", re.DOTALL)


def extract_ac_bash(step_md: Path) -> str | None:
    """step.md에서 'Acceptance Criteria' 섹션의 첫 bash 코드블록을 반환."""
    text = step_md.read_text(encoding="utf-8")
    m = AC_HEADER_RE.search(text)
    if not m:
        return None
    after = text[m.end():]
    next_header = re.search(r"^##\s+", after, re.MULTILINE)
    section = after[: next_header.start()] if next_header else after
    block = BASH_BLOCK_RE.search(section)
    return block.group(1).strip() if block else None


def run_ac(commands: str, *, dry_run: bool) -> int:
    """bash 블록을 실행. Windows에서도 bash가 있다면 사용 (git-bash/WSL)."""
    if dry_run:
        print("[dry-run] 실행할 커맨드:")
        print(commands)
        return 0

    print(f"▶ AC 실행:\n{commands}\n{'-' * 60}")
    result = subprocess.run(
        ["bash", "-c", commands],
        cwd=str(ROOT),
        text=True,
    )
    return result.returncode


def verify_task_step(task: str, step: int | None, *, dry_run: bool) -> int:
    task_dir = ROOT / "phases" / task
    if not task_dir.is_dir():
        print(f"ERROR: {task_dir}가 없습니다.")
        return 2

    targets: list[Path]
    if step is not None:
        p = task_dir / f"step{step}.md"
        if not p.exists():
            print(f"ERROR: {p}가 없습니다.")
            return 2
        targets = [p]
    else:
        targets = sorted(task_dir.glob("step*.md"), key=lambda p: int(re.search(r"step(\d+)", p.name).group(1)))
        if not targets:
            print(f"ERROR: {task_dir}에 step*.md가 없습니다.")
            return 2

    failures: list[str] = []
    for md in targets:
        print(f"\n{'=' * 60}\n  {md.relative_to(ROOT)}\n{'=' * 60}")
        commands = extract_ac_bash(md)
        if commands is None:
            failures.append(f"{md.name}: AC bash 블록 없음")
            print("  ✗ AC bash 블록을 찾지 못함")
            continue
        code = run_ac(commands, dry_run=dry_run)
        if code != 0:
            failures.append(f"{md.name}: exit {code}")
            print(f"  ✗ 실패 (exit {code})")
        else:
            print("  ✓ 통과")

    print(f"\n{'=' * 60}")
    if failures:
        print(f"FAILED: {len(failures)} step(s)")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"PASSED: {len(targets)} step(s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify step.md Acceptance Criteria")
    parser.add_argument("task", help="phase/task 디렉토리명 (예: 0-mvp)")
    parser.add_argument("--step", type=int, default=None, help="특정 step만 검증")
    parser.add_argument("--dry-run", action="store_true", help="커맨드 출력만 하고 실행 안 함")
    args = parser.parse_args()

    return verify_task_step(args.task, args.step, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
