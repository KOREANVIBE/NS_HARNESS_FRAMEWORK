---
name: seo-aeo
description: 웹 프로젝트의 AI Engine Optimization. 검색엔진·LLM·AI 에이전트가 사이트를 올바르게 크롤링·이해·인용하도록 10개 항목을 보장.
triggers:
  globs: ["public/**", "app/**", "pages/**", "**/layout.*", "**/head.*", "**/robots.*", "**/sitemap.*"]
  keywords: ["seo", "aeo", "llms.txt", "meta", "schema.org", "json-ld", "robots"]
activation: on-demand
project_types: [web]
references: [".claude/references/aeo-10.md"]
---

## Process

AEO 10 항목을 순서대로 점검한다. 각 항목은 자동 체크 가능 (`python3 scripts/check_aeo.py --ci`).

### Discovery (3)
1. **robots.txt** — 루트에 존재 + AI 크롤러(GPTBot, ClaudeBot 등) 정책 명시
2. **llms.txt** — 사이트의 핵심 문서 색인, 토큰 효율적 (`python3 scripts/gen_llms_txt.py`)
3. **agents.md** — 에이전트용 사용법 안내

### Content Structure (2)
4. **content-structure** — H1 유일, H2-H3 계층, 시맨틱 태그(`<article>`, `<section>`, `<nav>`)
5. **markdown-availability** — 모든 HTML 페이지에 `.md` 대응 버전 (`/foo` → `/foo.md` 또는 `Accept: text/markdown`)

### Token Economics (2)
6. **token-budget** — 페이지당 토큰 < 25,000 (tiktoken 기준)
7. **meta-tags** — `<title>` 60자 이내, `<meta description>` 160자 이내, Open Graph, Twitter Card

### Capability Signaling (2)
8. **skill-md** — `/skills/` 경로에 에이전트가 활용할 수 있는 skill 목록 노출
9. **agent-permissions** — `agents.md`에서 AI 에이전트의 허용 작업 명시

### UX Bridge (1)
10. **copy-for-ai** — 페이지에 "Copy for AI" 버튼 (마크다운 버전을 클립보드에 복사)

## Rationalizations (변명 금지)

- ❌ "구글 크롤러만 신경 쓰면 됨" → GPT/Claude/Perplexity 등 LLM 인용 트래픽 증가 중
- ❌ "사람만 읽으면 되지" → 에이전트가 대신 읽는 시대. 기계 가독성이 전환율
- ❌ "meta만 잘 달면 됨" → 구조화 데이터·llms.txt가 있어야 AI가 정확히 인용

## Red Flags

- `robots.txt` 없음 또는 `Disallow: /`
- 페이지마다 `<h1>` 여러 개 또는 없음
- `<title>`이 동일한 페이지 다수
- `<img>` `alt` 누락
- 구조화 데이터(JSON-LD) 없음
- 마크다운 버전 미제공
- 페이지가 JS 실행 없이는 콘텐츠 비어있음 (SSR 없음)

## Verification

```bash
python3 scripts/check_aeo.py --ci
python3 scripts/gen_llms_txt.py
python3 scripts/token_count.py docs/ | sort -k2 -n -r | head
```

상세: `.claude/references/aeo-10.md`
