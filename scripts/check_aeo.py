#!/usr/bin/env python3
"""
check_aeo.py — AEO 10 항목을 자동 점검한다.

Usage:
    python3 scripts/check_aeo.py [--ci] [--root .] [--site https://example.com]

--ci 플래그 시 실패 항목이 있으면 exit 1.

빌드 산출물(HTML)은 일반적으로 out/, dist/, .next/export/, build/ 등에 있다.
원격 사이트를 감사하려면 --site 플래그로 URL을 전달.
"""

import argparse
import sys
from pathlib import Path

try:
    from bs4 import BeautifulSoup
    _HAS_BS4 = True
except ImportError:
    _HAS_BS4 = False

try:
    import tiktoken
    _enc = tiktoken.get_encoding("cl100k_base")
    def count_tokens(t: str) -> int: return len(_enc.encode(t))
except ImportError:
    def count_tokens(t: str) -> int: return max(1, len(t) // 4)

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIRS = ["out", "dist", ".next/export", "build", "public"]
AI_CRAWLERS = ["GPTBot", "ClaudeBot", "Claude-Web", "PerplexityBot", "Google-Extended", "CCBot"]
PAGE_TOKEN_BUDGET = 25_000
LLMS_TOKEN_BUDGET = 5_000


class Result:
    def __init__(self):
        self.items: list[tuple[str, bool, str]] = []  # (name, passed, note)

    def add(self, name: str, passed: bool, note: str = ""):
        self.items.append((name, passed, note))

    def pass_count(self) -> int:
        return sum(1 for _, p, _ in self.items if p)

    def fail_count(self) -> int:
        return sum(1 for _, p, _ in self.items if not p)

    def print_report(self):
        print(f"\n{'=' * 60}\n  AEO Audit\n{'=' * 60}")
        for name, passed, note in self.items:
            mark = "✅" if passed else "❌"
            line = f"  {mark} {name}"
            if note:
                line += f" — {note}"
            print(line)
        print(f"\n  Pass: {self.pass_count()}/10 | Fail: {self.fail_count()}/10\n")


def find_build_root(root: Path) -> Path | None:
    for d in BUILD_DIRS:
        p = root / d
        if p.is_dir():
            return p
    return None


def check_robots(root: Path, build: Path | None) -> tuple[bool, str]:
    candidates = [root / "public" / "robots.txt", root / "robots.txt"]
    if build:
        candidates.insert(0, build / "robots.txt")
    for p in candidates:
        if p.exists():
            text = p.read_text(encoding="utf-8", errors="ignore")
            mentioned = [c for c in AI_CRAWLERS if c.lower() in text.lower()]
            if not mentioned:
                return False, f"{p.name} 있으나 AI 크롤러 정책 없음"
            return True, f"{p.relative_to(root)} — {len(mentioned)} 크롤러 명시"
    return False, "robots.txt 없음"


def check_llms_txt(root: Path, build: Path | None) -> tuple[bool, str]:
    candidates = [root / "llms.txt", root / "public" / "llms.txt"]
    if build:
        candidates.insert(0, build / "llms.txt")
    for p in candidates:
        if p.exists():
            text = p.read_text(encoding="utf-8", errors="ignore")
            tokens = count_tokens(text)
            note = f"{p.name} — {tokens} tokens"
            if tokens > LLMS_TOKEN_BUDGET:
                return False, note + f" (예산 {LLMS_TOKEN_BUDGET} 초과)"
            return True, note
    return False, "llms.txt 없음 — python3 scripts/gen_llms_txt.py"


def check_agents_md(root: Path, build: Path | None) -> tuple[bool, str]:
    candidates = [
        root / "agents.md",
        root / "public" / "agents.md",
        root / ".well-known" / "agents.md",
    ]
    if build:
        candidates.insert(0, build / "agents.md")
    for p in candidates:
        if p.exists():
            return True, str(p.relative_to(root))
    return False, "agents.md 없음"


def scan_html_files(build: Path) -> list[Path]:
    return sorted(build.rglob("*.html"))


def check_content_structure(build: Path | None) -> tuple[bool, str]:
    if not build:
        return False, "빌드 산출물 없음 (out/ dist/ build/)"
    if not _HAS_BS4:
        return False, "beautifulsoup4 미설치 (pip install beautifulsoup4)"
    htmls = scan_html_files(build)
    if not htmls:
        return False, f"{build}에 HTML 없음"
    issues = 0
    sample = htmls[:20]
    for h in sample:
        soup = BeautifulSoup(h.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        h1_count = len(soup.find_all("h1"))
        if h1_count != 1:
            issues += 1
        if not soup.find(["main", "article"]):
            issues += 1
    if issues > 0:
        return False, f"{issues} 구조 이슈 in {len(sample)} 샘플"
    return True, f"{len(sample)} 페이지 OK"


def check_markdown_availability(build: Path | None) -> tuple[bool, str]:
    if not build:
        return False, "빌드 산출물 없음"
    htmls = scan_html_files(build)
    if not htmls:
        return False, "HTML 없음"
    md_count = 0
    for h in htmls[:20]:
        md = h.with_suffix(".md")
        if md.exists():
            md_count += 1
    if md_count == 0:
        return False, f"0/{min(20, len(htmls))} 페이지에 .md 버전 없음"
    return True, f"{md_count}/{min(20, len(htmls))} 페이지에 .md 존재"


def check_token_budget(build: Path | None) -> tuple[bool, str]:
    if not build:
        return False, "빌드 산출물 없음"
    htmls = scan_html_files(build)
    if not htmls:
        return False, "HTML 없음"
    over = 0
    max_t = 0
    for h in htmls[:20]:
        text = h.read_text(encoding="utf-8", errors="ignore")
        if _HAS_BS4:
            text = BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
        t = count_tokens(text)
        max_t = max(max_t, t)
        if t > PAGE_TOKEN_BUDGET:
            over += 1
    if over > 0:
        return False, f"{over} 페이지가 {PAGE_TOKEN_BUDGET} 토큰 초과 (max={max_t})"
    return True, f"max={max_t} tokens"


def check_meta_tags(build: Path | None) -> tuple[bool, str]:
    if not build:
        return False, "빌드 산출물 없음"
    if not _HAS_BS4:
        return False, "beautifulsoup4 미설치"
    htmls = scan_html_files(build)
    if not htmls:
        return False, "HTML 없음"
    issues = 0
    for h in htmls[:20]:
        soup = BeautifulSoup(h.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        if not soup.find("title"):
            issues += 1
            continue
        if not soup.find("meta", attrs={"name": "description"}):
            issues += 1
        if not soup.find("meta", attrs={"property": "og:title"}):
            issues += 1
        if not soup.find("script", attrs={"type": "application/ld+json"}):
            issues += 1
    if issues > 0:
        return False, f"{issues} meta 결함 in {min(20, len(htmls))} 샘플"
    return True, f"meta/OG/JSON-LD OK in {min(20, len(htmls))} 샘플"


def check_skill_md(root: Path, build: Path | None) -> tuple[bool, str]:
    candidates = [root / "skills", root / "public" / "skills"]
    if build:
        candidates.insert(0, build / "skills")
    for d in candidates:
        if d.is_dir() and any(d.iterdir()):
            return True, f"{d.relative_to(root)} 존재"
    return False, "/skills/ 경로 없음"


def check_agent_permissions(root: Path, build: Path | None) -> tuple[bool, str]:
    passed, note = check_agents_md(root, build)
    if not passed:
        return False, "agents.md 없음 (agent permissions 명시 불가)"
    return True, "agents.md 기반 권한 명시 (수동 검토 필요)"


def check_copy_for_ai(build: Path | None) -> tuple[bool, str]:
    if not build:
        return False, "빌드 산출물 없음"
    if not _HAS_BS4:
        return False, "beautifulsoup4 미설치"
    htmls = scan_html_files(build)
    if not htmls:
        return False, "HTML 없음"
    found = 0
    for h in htmls[:20]:
        text = h.read_text(encoding="utf-8", errors="ignore").lower()
        if "copy for ai" in text or "copy-for-ai" in text or "copyforai" in text:
            found += 1
    if found == 0:
        return False, "'Copy for AI' 버튼 미발견"
    return True, f"{found}/{min(20, len(htmls))} 페이지에 버튼 존재"


def main() -> int:
    parser = argparse.ArgumentParser(description="AEO 10 항목 점검")
    parser.add_argument("--ci", action="store_true", help="fail이 있으면 exit 1")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()

    root = args.root.resolve()
    build = find_build_root(root)

    r = Result()
    r.add("1. robots.txt", *check_robots(root, build))
    r.add("2. llms.txt", *check_llms_txt(root, build))
    r.add("3. agents.md", *check_agents_md(root, build))
    r.add("4. content-structure", *check_content_structure(build))
    r.add("5. markdown-availability", *check_markdown_availability(build))
    r.add("6. token-budget", *check_token_budget(build))
    r.add("7. meta-tags", *check_meta_tags(build))
    r.add("8. skill-md", *check_skill_md(root, build))
    r.add("9. agent-permissions", *check_agent_permissions(root, build))
    r.add("10. copy-for-ai", *check_copy_for_ai(build))

    r.print_report()

    if args.ci and r.fail_count() > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
