이 프로젝트는 **NS Harness Framework** 6단계 워크플로우를 사용한다. 사용자의 요청을 아래 단계 중 어디부터 시작할지 판단해 안내하라.

---

## 진입 규칙

1. **가장 먼저** `docs/PROJECT_TYPE.md`를 읽고 프로젝트 타입을 확인한다.
2. 타입에 따라 활성화할 skill을 `CLAUDE.md`의 매트릭스에서 확인한다.
3. 사용자의 요청이 어느 단계에 해당하는지 판별:
   - 요구사항이 불명확 → `/spec`부터
   - 요구사항은 있으나 step 설계 전 → `/plan`
   - step.md까지 있으면 → `/build`
   - 이미 코드가 생성됨 → `/test` → `/review` → `/ship`

---

## 6단계 요약

| 단계 | 슬래시 | 주요 작업 |
|------|--------|----------|
| 1. Define | `/spec` | PRD와 실행 가능한 AC를 작성 |
| 2. Plan | `/plan` | Step 분해 + 메타파일 생성 |
| 3. Build | `/build` | `execute.py`로 자동 실행 |
| 4. Verify | `/test` | AC·커버리지·회귀 검증 |
| 5. Review | `/review` | 5축 리뷰 |
| 6. Ship | `/ship` | CHANGELOG·tag·PR |

각 단계의 상세 절차와 산출물 형식은 해당 슬래시 커맨드 파일을 참조한다.

---

## 가드레일

- **변명 금지**: "나중에", "내부망이라", "임시로" 같은 자기합리화를 프롬프트에서 감지하면 거절한다.
- **Step 자기완결성**: step.md는 독립 세션에서 실행된다. "앞에서 얘기한 대로" 같은 참조 금지.
- **AC는 실행 가능한 커맨드**: "동작해야 한다" 같은 추상 서술 금지. `npm test` 같은 실제 명령을 `bash` 코드블록에 적는다.
- **상태 업데이트 책임**: 각 step의 상태(`completed`/`error`/`blocked`)는 반드시 세션이 `phases/{task}/index.json`에 기록한다.

---

## 흐름 예시

```
사용자: "검색 기능 추가해줘"
→ /spec  : PRD.md + phases/search/spec.md 초안 작성, AC 합의
→ /plan  : phases/search/{index.json, step0.md ~ stepN.md} 생성
→ /build : python3 scripts/execute.py search
→ /test  : verify_ac.py + 커버리지
→ /review: 5축 리뷰, phases/search/review.md
→ /ship  : CHANGELOG, git tag v-search
```

사용자가 단계를 건너뛰려 하면 리스크를 한 줄로 경고하되, 사용자 결정을 존중한다.
