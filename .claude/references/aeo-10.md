# AEO 10 체크리스트 (Answer Engine Optimization)

## Discovery (3)

### 1. robots.txt
- [ ] 사이트 루트에 존재 (`/robots.txt`)
- [ ] AI 크롤러에 대한 명시적 정책 (Allow/Disallow):
  - `User-agent: GPTBot`
  - `User-agent: ClaudeBot` / `User-agent: Claude-Web`
  - `User-agent: PerplexityBot`
  - `User-agent: Google-Extended`
  - `User-agent: CCBot` (Common Crawl)
- [ ] `Sitemap:` 디렉티브 포함
- [ ] 차단하려면 명확히 `Disallow: /`

예시:
```
User-agent: GPTBot
Allow: /
Disallow: /private/

User-agent: ClaudeBot
Allow: /

Sitemap: https://example.com/sitemap.xml
```

### 2. llms.txt
- [ ] 사이트 루트에 `/llms.txt` 존재 (llmstxt.org 스펙)
- [ ] 구조: `# 제목` → `> 한 줄 설명` → `## Docs` → `## Optional`
- [ ] 각 링크에 의미 설명 포함
- [ ] 총 토큰 < 5,000

자동 생성: `python3 scripts/gen_llms_txt.py`

### 3. agents.md
- [ ] `/agents.md` 또는 `/.well-known/agents.md`에 존재
- [ ] AI 에이전트가 할 수 있는 작업 명시
- [ ] 제한사항(rate limit, 인증 필요 등) 명시

---

## Content Structure (2)

### 4. content-structure
- [ ] 페이지당 `<h1>` 정확히 1개
- [ ] `<h2>` → `<h3>` 계층 준수 (건너뛰기 금지)
- [ ] 시맨틱 태그 사용:
  - `<article>` — 독립 콘텐츠
  - `<section>` — 주제 구획
  - `<nav>` — 네비게이션
  - `<main>` — 주 콘텐츠
  - `<aside>` — 보조 콘텐츠
- [ ] `<img>`에 `alt` 필수
- [ ] 표는 `<thead>`/`<tbody>` 포함

### 5. markdown-availability
- [ ] 모든 HTML 페이지에 `.md` 대응 (`/foo` → `/foo.md`)
- [ ] 또는 `Accept: text/markdown` 헤더에 응답
- [ ] 마크다운 버전은 순수 콘텐츠만 (nav/footer 제외)

---

## Token Economics (2)

### 6. token-budget
- [ ] 페이지당 토큰 < 25,000 (tiktoken 기준)
- [ ] llms.txt < 5,000
- [ ] 초과 시 분할

측정: `python3 scripts/token_count.py {file}`

### 7. meta-tags
- [ ] `<title>` 30-60자
- [ ] `<meta name="description">` 120-160자
- [ ] Open Graph: `og:title`, `og:description`, `og:image`, `og:url`, `og:type`
- [ ] Twitter Card: `twitter:card`, `twitter:title`, `twitter:description`
- [ ] Canonical: `<link rel="canonical" href="...">`
- [ ] 구조화 데이터 (JSON-LD, schema.org):
  - 페이지 타입별: Article / Product / FAQPage / HowTo
  - 적어도 `Organization` + `WebSite` 하나씩

---

## Capability Signaling (2)

### 8. skill-md
- [ ] `/skills/` 경로에 에이전트 활용 가능 기능 목록
- [ ] 각 skill에 입력/출력/권한 명시
- [ ] (SDK 프로젝트인 경우) 예제 코드 포함

### 9. agent-permissions
- [ ] `agents.md`에 허용/금지 작업 명시
- [ ] rate limit, 인증 방법 명시
- [ ] 에이전트 User-Agent 패턴 명시

---

## UX Bridge (1)

### 10. copy-for-ai
- [ ] 각 주요 페이지에 "Copy for AI" 버튼
- [ ] 클릭 시 마크다운 버전을 클립보드에 복사
- [ ] 또는 URL 끝에 `.md` 추가하면 바로 마크다운 리턴

---

## 자동 체크

```bash
python3 scripts/check_aeo.py --ci
# 종료 코드:
#   0 — 10/10 pass
#   1 — 1개 이상 fail (CI 실패)
#   2 — 설정 오류
```

---

## 참고
- llmstxt.org — llms.txt 스펙
- schema.org — 구조화 데이터
- ai.robotstxt.org — AI 크롤러 정책
