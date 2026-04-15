---
name: llms-txt
description: 사이트/프로젝트 루트의 llms.txt를 자동 생성·검증. AI 에이전트가 프로젝트 맥락을 토큰 효율적으로 파악하게 한다.
triggers:
  globs: ["llms.txt", "docs/**", "README.md"]
  keywords: ["llms.txt", "agent manifest", "ai-readable"]
activation: on-demand
project_types: [web, library]
references: []
---

## llms.txt 포맷 (llmstxt.org 스펙)

```markdown
# {프로젝트명}

> {1-2문장 한 줄 소개}

{선택적 추가 맥락 (2-3문단)}

## Docs

- [타이틀](URL): 간단한 설명
- [타이틀](URL): 간단한 설명

## Optional

- [타이틀](URL): 부가 자료 — AI가 무시해도 됨
```

## Process

1. **소스 수집**: `docs/*.md` + `README.md` + `CLAUDE.md`를 스캔.
2. **구조 추출**: 각 문서의 `# H1`과 `## H2`를 인덱싱.
3. **토큰 계수**: `python3 scripts/token_count.py {file}`로 각 문서의 토큰 수 측정.
4. **우선순위**: 작은 문서는 `## Docs`에, 큰 문서(>5k 토큰)는 `## Optional`로 이동.
5. **생성**: `python3 scripts/gen_llms_txt.py` 실행. 루트에 `llms.txt` 작성.
6. **검증**: 총 토큰이 25,000 이하인가? 초과하면 분할 제안.

## 좋은 llms.txt

```markdown
# Acme Search

> 오픈소스 검색 SDK. TypeScript/Python 지원. 자체 호스팅 가능.

이 프로젝트는 @mentioned 검색 엔진의 클라이언트 SDK입니다.
주요 사용처: 인앱 검색, 문서 검색.

## Docs

- [Quickstart](https://acme.dev/quickstart.md): 5분 시작
- [API Reference](https://acme.dev/api.md): 전체 API
- [Architecture](https://acme.dev/arch.md): 시스템 설계

## Optional

- [Benchmarks](https://acme.dev/bench.md): 성능 비교
- [Changelog](https://acme.dev/changelog.md): 버전 내역
```

## Rationalizations (변명 금지)

- ❌ "README.md면 충분" → README는 사람용. llms.txt는 AI가 한 번에 파악할 인덱스
- ❌ "사이트맵 있잖아" → 사이트맵은 URL 목록. llms.txt는 **의미적 우선순위**
- ❌ "나중에 만들면 됨" → 초기에 안 만들면 링크 rot·누락 발생

## Red Flags

- llms.txt에 링크만 있고 설명 없음 (AI가 뭐가 중요한지 모름)
- 토큰 총합 > 25k (오히려 비효율)
- `## Optional`이 없음 (우선순위 구분 누락)
- 외부 URL이 HTTPS 아님
- README와 중복 (요지 요약이 아닌 copy-paste)

## Verification

```bash
python3 scripts/gen_llms_txt.py
python3 scripts/token_count.py llms.txt   # 목표: < 5k
curl -sI https://example.com/llms.txt | grep -i content-type  # text/markdown 권장
```
