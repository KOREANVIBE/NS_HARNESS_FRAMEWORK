**5단계: Review** — 변경사항을 5축(정확·설계·성능·보안·가독)으로 리뷰한다.

---

## 입력
- `git diff main...HEAD`의 전체 변경
- `phases/{task}/spec.md` (기대 동작)
- `docs/PROJECT_TYPE.md` (타입별 추가 체크)

## 절차

1. **reviewer subagent 호출** (`.claude/agents/reviewer.md`):
   - 파일별 ~100줄 청크 분할
   - 5축 각각으로 점검
   - 심각도 레이블링 (Critical/Major/Minor/Nit/Optional/FYI)
2. **타입별 추가 감사**:
   - `web` / `api` → `security-auditor` subagent 호출
   - `web` → `performance-analyzer` + `aeo-auditor` subagent 호출
   - `library` → 공개 API 표면 변경 확인 (`npm run build -- --emitDeclarationOnly`)
3. **통합 보고서**: `phases/{task}/review.md`에 아래 형식으로 저장.

## 보고서 형식

```markdown
# Review: {task}

## 요약
- Critical: N / Major: N / Minor: N / Nit: N / Optional: N / FYI: N
- 결론: **Approve** | Request changes | Comment
- Ship 차단 이슈: (번호)

## 5축 결과

### 1. 정확성
- (이슈 나열)

### 2. 설계
### 3. 성능
### 4. 보안
### 5. 가독성

## 부속 감사 (타입별)
- security-audit: phases/{task}/security-audit.md
- perf-audit: phases/{task}/perf-audit.md
- aeo-audit: phases/{task}/aeo-audit.md
```

## 차단 규칙

- Critical 1건 이상 → Ship 차단
- Major 3건 이상 → 검토 후 판정
- Minor/Nit은 Ship을 막지 않음

## 금지

- "LGTM" 한 줄 리뷰 (5축 각각의 소견 필수)
- spec을 읽지 않은 리뷰 (AC 충돌 탐지 못 함)
- 스타일 이슈에 Critical 레이블 (인플레이션)
- 발견한 취약점의 심각도 조정 (정치적 조율 금지)

## 완료 후

- Critical 있음 → `/build`로 돌아가 수정
- 없음 → `/ship`으로 진행

상세 체크리스트: `.claude/references/review-5axis.md`
