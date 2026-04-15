# TDD Playbook

## Red-Green-Refactor 사이클

### Red
1. "기대 동작"을 한 문장으로 쓴다.
2. 가장 작은 실패 테스트를 작성한다 (입력 1 / 기대출력 1).
3. 실행해서 **실패**를 확인한다 (`npm test -- --run {file}`).
4. 실패 메시지가 의도한 원인인지 확인한다 (예: "function not defined"는 테스트가 올바르게 작성됨).

### Green
5. 테스트를 통과시키는 **최소 코드**를 작성한다. 하드코딩 허용.
6. 실행해서 통과를 확인한다.

### Refactor
7. 중복 제거, 이름 개선, 추상화 조정.
8. 매번 테스트 재실행 (`npm test -- --run`).

---

## 피라미드 (80/15/5)

| 층 | 비율 | 속도 | 범위 | 예시 |
|----|:----:|:----:|------|------|
| Unit | 80% | <100ms | 함수/클래스 1개 | `calcTax(100) === 10` |
| Integration | 15% | <1s | 모듈 경계 (DB·HTTP·파일) | API 라우트 + DB |
| E2E | 5% | <30s | 사용자 시나리오 전체 | 로그인→결제→완료 |

### 안티패턴: 아이스크림 콘
E2E가 가장 많고 Unit이 적은 구조. 피드백 느리고 디버깅 어려움. 지양.

---

## Beyonce Rule

"If you liked it you shoulda put a test on it."

**의미**: 어떤 동작/속성을 유지하고 싶다면 테스트로 박제해라. 테스트 없는 동작은 언제든 깨질 수 있다.

---

## 엣지 케이스 체크리스트

### 입력값
- [ ] null / undefined
- [ ] 빈 배열 / 빈 문자열 / 빈 객체
- [ ] 최소/최대 경계 (0, -1, MAX_INT, MAX_SAFE_INTEGER)
- [ ] 유니코드 / 이모지 / RTL 문자
- [ ] 아주 긴 문자열 (1MB 이상)

### 비동기
- [ ] Promise reject
- [ ] 타임아웃
- [ ] 동시 호출 (같은 키 race)
- [ ] 중간 취소 (AbortController)

### 환경
- [ ] 타임존 (UTC vs KST vs EST)
- [ ] 로케일 (en-US vs ko-KR)
- [ ] 윤년 (2024-02-29)
- [ ] DST 전환 시각

### 보안
- [ ] SQL 인젝션 문자열
- [ ] XSS 페이로드 (`<script>`)
- [ ] 경로 순회 (`../../etc/passwd`)
- [ ] 거대한 페이로드 (DoS)

---

## 커버리지 임계값

- Line coverage ≥ 80%
- Branch coverage ≥ 70%
- Function coverage ≥ 80%

**주의**: 커버리지는 필요조건. assert가 공허하면(`expect(x).toBeDefined()`) 높은 커버리지도 무의미.

---

## 모킹 가이드

### 모킹해야 할 것
- 네트워크 호출 (fetch, axios)
- DB 쿼리
- 파일 시스템
- 현재 시각 (Date.now)
- 랜덤 값

### 모킹하지 말아야 할 것
- 내부 순수 함수
- 같은 모듈 내 헬퍼
- 테스트하려는 대상 자체

### 모킹 라이브러리
- JS: `vitest.mock`, `jest.mock`, `msw` (HTTP)
- Python: `unittest.mock`, `pytest-mock`, `responses` (HTTP)

---

## 테스트 작성 순서

1. Happy path (가장 흔한 경우)
2. 경계값 (최소/최대)
3. 비정상 입력 (null/invalid)
4. 에러 경로 (throw/reject)
5. 성능 (필요 시)
