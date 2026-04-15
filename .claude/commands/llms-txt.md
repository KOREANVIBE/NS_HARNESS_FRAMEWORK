**llms.txt 생성** — `docs/` 기반으로 AI 에이전트용 프로젝트 인덱스를 생성한다.

---

## 실행

```bash
python3 scripts/gen_llms_txt.py
```

결과: 프로젝트 루트에 `llms.txt` 생성.

## 소스
- `README.md`
- `CLAUDE.md`
- `docs/*.md` (PRD, ARCHITECTURE, ADR, UI_GUIDE, PROJECT_TYPE)

## 포맷 (llmstxt.org 스펙)

```markdown
# {프로젝트명}

> 1-2줄 한 줄 소개

{선택: 추가 맥락 2-3문단}

## Docs

- [타이틀](상대/절대 경로): 간단한 설명

## Optional

- [타이틀](경로): 부가 자료
```

## 규칙
- 문서당 토큰 < 5,000이면 `## Docs`에
- > 5,000이면 `## Optional`로 이동
- 총합 < 25,000

## 검증

```bash
python3 scripts/token_count.py llms.txt
# 목표: < 5,000
```

## 갱신 시점
- 새 문서 추가 시
- PROJECT_TYPE 변경 시
- 주요 API 변경 시
- `/ship` 단계 직전
