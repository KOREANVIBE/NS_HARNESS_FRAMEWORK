---
name: code-review-5axis
description: PR/변경사항 리뷰 시 자동 로드. 정확성·설계·성능·보안·가독성 5축으로 검토. Nit/Optional/FYI 심각도 레이블링.
triggers:
  keywords: ["review", "리뷰", "PR", "merge"]
activation: always
project_types: [web, api, library, cli]
references: [".claude/references/review-5axis.md"]
---

## Process

변경 범위를 ~100줄 단위 청크로 나눠 각 청크를 5축으로 평가한다.

### 5축 체크

1. **정확성 (Correctness)** — 기능이 spec과 AC를 만족하는가? 엣지 케이스(null/빈배열/동시성/타임존)가 깨지지 않는가?
2. **설계 (Design)** — SRP 위반, 순환 의존, 레이어 경계 침범, 추상화 부족/과잉이 있는가?
3. **성능 (Performance)** — N+1 쿼리, 불필요한 리렌더, 큰 반복 내부의 할당, 블로킹 I/O가 있는가?
4. **보안 (Security)** — 입력 검증, 인증/권한 체크, 시크릿 노출, SQL/명령어 인젝션, XSS 가능성. OWASP Top 10과 교차 확인.
5. **가독성 (Readability)** — 이름이 의도를 드러내는가? 주석이 **왜**를 설명하는가(무엇이 아니라)? 함수 길이·중첩 깊이·매직넘버.

### 심각도 레이블

- **Critical** — 반드시 수정 (버그, 보안 취약점, 규약 위반). Ship 차단.
- **Major** — 수정 권장 (설계 결함, 중대한 성능 이슈).
- **Minor** — 개선 제안 (가독성, 사소한 중복).
- **Nit** — 취향/스타일 (수락 여부는 작성자 재량).
- **Optional** — 유용할 수 있는 추가 제안.
- **FYI** — 정보 공유 (수정 요구 아님).

### 리뷰 결과 형식

`phases/{task}/review.md`에 저장:

```markdown
# Review: {task}

## 요약
- Critical: N / Major: N / Minor: N / Nit: N
- 결론: Approve | Request changes | Comment

## 이슈

### [Critical] 파일:줄 — 제목
**축**: 보안
**문제**: ...
**영향**: ...
**제안**: ...
```

## Rationalizations (변명 금지)

- ❌ "사소해서 Nit으로 표기" → 5개 모이면 기술부채가 된다
- ❌ "작성자가 바쁘니 나중에" → 리뷰의 근본 취지 훼손
- ❌ "이 정도는 관례적" → 관례가 틀렸을 수 있다. 이유를 요구하라
- ❌ "테스트 없어도 통과 — 수동 확인했음" → 자동화되지 않은 검증은 재현 불가

## Red Flags

- `// TODO` / `// FIXME` / `// HACK` 신규 추가 (Critical 레이블)
- `console.log` / `print` 잔존
- 시크릿·API 키가 코드에 하드코딩
- 테스트 파일 수정 없이 기능 코드만 변경
- 주석 없이 복잡한 정규식·비트 연산
- `any` / `unknown` 타입을 늘림

## Verification

```bash
# 청크 분할
git diff main...HEAD --stat
git diff main...HEAD | awk '/^diff/{n++} {print > "chunk_" int(NR/100) ".diff"}'

# 자동 체크 병행
npm run lint
npm test -- --coverage
```

상세 가이드: `.claude/references/review-5axis.md`
