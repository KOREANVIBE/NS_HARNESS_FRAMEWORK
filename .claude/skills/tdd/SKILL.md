---
name: tdd
description: 새 함수/모듈 구현 전 자동 로드. 실패 테스트 선행(Red) → 최소 구현(Green) → 리팩터링(Refactor) 사이클과 피라미드 비율(80/15/5)을 강제.
triggers:
  globs: ["src/**", "lib/**", "**/*.ts", "**/*.tsx", "**/*.py", "**/*.js"]
  keywords: ["function", "class", "implement", "구현", "작성"]
activation: always
project_types: [web, api, library, cli]
references: [".claude/references/tdd-playbook.md"]
---

## Process

### Red — 실패 테스트 먼저
1. 추가할 기능의 "기대 동작"을 한 문장으로 쓴다.
2. 가장 작은 실패 테스트를 작성한다 (입력/기대출력 1쌍).
3. `npm test -- --run {신규파일}`로 **실패**를 확인한다. 실패하지 않으면 테스트가 가짜다.

### Green — 최소 구현
4. 하드코딩이라도 좋으니 테스트를 통과시키는 최소 코드를 작성한다.
5. `npm test -- --run`으로 통과를 확인한다.

### Refactor — 중복/가독성 개선
6. 중복 제거, 이름 개선, 추상화 조정.
7. 리팩터링 후에도 모든 테스트가 통과하는지 **매번** 확인.

## 피라미드 비율 (Beyonce Rule: "If you liked it you shoulda put a test on it")

| 층 | 비율 | 속도 | 범위 |
|----|:----:|:----:|------|
| Unit | 80% | <100ms | 함수/클래스 한 개 |
| Integration | 15% | <1s | 모듈 경계(DB·HTTP·파일) |
| E2E | 5% | <30s | 사용자 시나리오 전체 |

## Rationalizations (변명 금지 예시)

- ❌ "이건 너무 단순해서 테스트 필요 없다" → 단순할수록 쉽게 테스트 가능
- ❌ "시간 없어서 나중에 쓸게" → 나중은 오지 않는다. 돌아오는 비용이 10배
- ❌ "UI라 테스트가 어려워" → React Testing Library, Playwright 존재
- ❌ "커버리지만 채우면 되잖아" → 커버리지는 필요조건이지 충분조건이 아니다. Assert가 무엇을 검증하는지 봐라
- ❌ "모킹하면 빠르잖아" → 내부 로직까지 모킹하면 테스트가 거짓말을 한다

## Red Flags

- 테스트 파일에 `.skip` / `xit` / `@pytest.mark.skip`이 등장
- 커버리지는 높은데 assert가 `expect(result).toBeDefined()` 같은 공허한 검증
- 한 테스트가 여러 기능을 검증 (=실패 시 원인 특정 불가)
- 테스트 실행에 DB/네트워크/파일이 필요한데 unit 층에 있음 → integration으로 승격
- `any` 타입을 받아들이는 테스트 헬퍼

## Verification

```bash
npm test -- --coverage
# 신규 파일 line coverage ≥ 80%
# branch coverage ≥ 70%

# 피라미드 비율 근사치 확인
grep -rE "describe|it\(" tests/unit/ | wc -l        # 80%
grep -rE "describe|it\(" tests/integration/ | wc -l # 15%
grep -rE "describe|it\(" tests/e2e/ | wc -l         # 5%
```

상세 플레이북: `.claude/references/tdd-playbook.md`
