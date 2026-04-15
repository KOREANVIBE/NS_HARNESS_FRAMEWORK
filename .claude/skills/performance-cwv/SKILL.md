---
name: performance-cwv
description: 웹/API 성능 민감 코드 편집 시 자동 로드. Core Web Vitals 예산(LCP<2.5s / INP<200ms / CLS<0.1)과 서버 응답 시간을 강제.
triggers:
  globs: ["**/pages/**", "**/app/**", "**/components/**", "**/api/**", "**/route.*"]
  keywords: ["image", "font", "bundle", "cache", "query", "render"]
activation: on-demand
project_types: [web, api]
references: [".claude/references/cwv-checklist.md"]
---

## Process

### 웹 프런트엔드 (LCP/INP/CLS)

1. **LCP (Largest Contentful Paint) < 2.5s**
   - 가장 큰 요소(주로 hero 이미지/헤드라인)를 preload.
   - 이미지는 `width`/`height` 명시 + `loading="lazy"` (LCP 후보는 `priority`).
   - 폰트는 `font-display: swap` + `preload`.
   - 서드파티 스크립트는 `async`/`defer`.

2. **INP (Interaction to Next Paint) < 200ms**
   - 이벤트 핸들러의 긴 JS 작업은 `requestIdleCallback`/`setTimeout(0)` 분할.
   - React: memo/useMemo/useCallback (남용 금지 — 측정 후 적용).
   - 상태 업데이트는 배치 (React 18 자동 배칭 활용).

3. **CLS (Cumulative Layout Shift) < 0.1**
   - 이미지·임베드·광고에 `aspect-ratio` 또는 명시적 크기.
   - 폰트 로드 시 layout shift 방지 (size-adjust / fallback matching).
   - 동적 삽입 콘텐츠는 기존 콘텐츠 위에 배치 금지.

### 서버/API

- **p95 응답시간** 예산 설정 (예: 200ms).
- **N+1 쿼리** 제거 (eager load, dataloader).
- **캐싱 레이어** (HTTP cache / CDN / Redis / in-memory).
- **페이로드 크기**: 큰 JSON은 pagination 또는 스트리밍.

## Rationalizations (변명 금지)

- ❌ "우리 사용자는 빠른 네트워크" → 3G/모바일도 타깃. Lighthouse에서 mobile 프로파일 테스트
- ❌ "성능은 나중에 최적화" → 초기 설계가 결정적 (번들 구조·쿼리 패턴)
- ❌ "이미지는 크면 좋다" → next/image·<picture>로 반응형 제공
- ❌ "memo 때려 바르면 됨" → 측정 없이 memo는 오히려 손해 (비교 비용)

## Red Flags

- `<img>` 태그에 width/height 없음 → CLS 위험
- `@import` CSS → 렌더 블로킹
- 번들에 `lodash` 전체 import → tree-shaking 실패
- `SELECT *` in ORM → 불필요 컬럼 로딩
- 루프 안의 `await` (Promise.all로 바꿀 후보)
- 서버 컴포넌트에서 큰 클라이언트 번들 직접 import

## Verification

```bash
# 빌드 번들 크기
npm run build
# Lighthouse CI (web)
npx lhci autorun --collect.url=http://localhost:3000

# 백엔드 p95 체크
# (각 프레임워크의 벤치 도구 — autocannon/k6/wrk 등)
```

예산 상세: `.claude/references/cwv-checklist.md`
