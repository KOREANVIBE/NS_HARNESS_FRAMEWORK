**AEO Check** — 웹 프로젝트의 AI 엔진 최적화 10항목 감사.

---

## 선행 조건
- `docs/PROJECT_TYPE.md`의 `type: web` (다른 타입이면 거절)

## 절차

1. **자동 스캔**:
   ```bash
   python3 scripts/check_aeo.py --ci
   ```
2. **aeo-auditor subagent 호출** (`.claude/agents/aeo-auditor.md`):
   - 10 항목 수동 재확인
   - 샘플 페이지(대표 3-5 URL) 분석
3. **보고서 저장**: `phases/{task}/aeo-audit.md`
4. **누락 항목 수정**:
   - `llms.txt` 없으면 `python3 scripts/gen_llms_txt.py`
   - `robots.txt` 없으면 생성
   - meta/JSON-LD 누락 → 해당 페이지 컴포넌트 수정

## 10 항목 요약

| # | 항목 | 기본 위치 |
|:-:|------|-----------|
| 1 | robots.txt | `/robots.txt` |
| 2 | llms.txt | `/llms.txt` |
| 3 | agents.md | `/agents.md` |
| 4 | content-structure | 전 페이지 |
| 5 | markdown-availability | `/foo.md` 대응 |
| 6 | token-budget | 페이지당 <25k |
| 7 | meta-tags | `<head>` |
| 8 | skill-md | `/skills/` |
| 9 | agent-permissions | `agents.md` |
| 10 | copy-for-ai | 본문 버튼 |

상세: `.claude/references/aeo-10.md`

## 완료 후

10/10 통과가 아니면 `/ship` 차단. 수정 후 재실행.
