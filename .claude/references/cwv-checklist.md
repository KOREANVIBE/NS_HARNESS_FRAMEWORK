# Core Web Vitals 체크리스트

## 예산표

| 지표 | Good | Needs Improvement | Poor |
|------|:----:|:-----------------:|:----:|
| **LCP** (Largest Contentful Paint) | < 2.5s | 2.5–4s | > 4s |
| **INP** (Interaction to Next Paint) | < 200ms | 200–500ms | > 500ms |
| **CLS** (Cumulative Layout Shift) | < 0.1 | 0.1–0.25 | > 0.25 |
| **FCP** (First Contentful Paint) | < 1.8s | 1.8–3s | > 3s |
| **TTFB** (Time to First Byte) | < 600ms | 600–1500ms | > 1500ms |

---

## LCP 최적화

### 진단
```bash
npx lighthouse https://example.com --only-categories=performance --form-factor=mobile
```

### 체크리스트
- [ ] LCP 요소가 `<img>`면 `fetchpriority="high"` + `preload`
- [ ] 이미지 포맷: AVIF > WebP > JPEG
- [ ] 반응형 이미지 (`srcset`, `sizes`)
- [ ] 서버: TTFB < 600ms (CDN / edge / SSR 캐시)
- [ ] 렌더 블로킹 CSS 최소화 (critical CSS 인라인)
- [ ] 폰트: `font-display: swap` + preload (LCP 텍스트일 때)

---

## INP 최적화

### 진단
- Chrome DevTools Performance 탭 → long task (> 50ms) 확인
- Field data: PageSpeed Insights > Real user metrics

### 체크리스트
- [ ] 이벤트 핸들러의 긴 JS 분할 (`requestIdleCallback` / `setTimeout(0)`)
- [ ] 리스트 가상화 (react-window, tanstack-virtual)
- [ ] 무거운 계산은 Web Worker
- [ ] React 18 자동 배칭 + `startTransition` for 덜 급한 업데이트
- [ ] 서드파티 스크립트 지연 로드 (Partytown / defer)

---

## CLS 최적화

### 체크리스트
- [ ] 이미지/비디오: `width` + `height` 또는 `aspect-ratio`
- [ ] 광고/임베드 슬롯: 예약된 높이
- [ ] 폰트 로드 시 fallback matching (`size-adjust`, `ascent-override`)
- [ ] 동적 삽입 콘텐츠는 기존 콘텐츠 위에 배치 금지
- [ ] CSS 애니메이션: `transform` / `opacity`만 사용 (layout 변경 금지)

---

## 번들 크기

| 유형 | 예산 (gzip) |
|------|:----------:|
| 초기 JS | 170KB |
| 초기 CSS | 50KB |
| 이미지 (LCP) | 100KB |
| 폰트 (WOFF2) | 80KB |

### 체크
```bash
npm run build
# Next.js: .next/analyze (ANALYZE=true)
# Vite: rollup-plugin-visualizer
```

### Red Flags
- lodash 전체 import (→ `lodash/fp/*` 부분 import)
- moment.js (→ dayjs / date-fns)
- 전체 아이콘 라이브러리 import (→ tree-shakable import)
- polyfill 과다 (browserslist 범위 재검토)

---

## API 성능 (백엔드)

| 지표 | 예산 |
|------|:----:|
| p50 응답시간 | < 50ms |
| p95 응답시간 | < 200ms |
| p99 응답시간 | < 500ms |
| 에러율 | < 0.1% |

### 체크
- [ ] N+1 쿼리 없음 (dataloader / eager load)
- [ ] 인덱스 존재 (`EXPLAIN` 확인)
- [ ] 캐싱 전략 (HTTP / CDN / Redis)
- [ ] 페이지네이션 (cursor-based 선호)
- [ ] 병렬 호출 (`Promise.all`)

### 벤치 도구
```bash
# autocannon (JS)
npx autocannon -d 30 -c 50 http://localhost:3000/api/search
# k6
k6 run --vus 50 --duration 30s script.js
# wrk
wrk -t4 -c50 -d30s http://localhost:3000/
```

---

## 측정 자동화 (CI)

```yaml
# .github/workflows/lhci.yml 예시
- run: npm run build && npm start &
- run: npx wait-on http://localhost:3000
- run: npx lhci autorun
    # budgets.json에 LCP/CLS/INP 임계값 정의
```

`lighthouserc.json`:
```json
{
  "ci": {
    "assert": {
      "assertions": {
        "categories:performance": ["error", { "minScore": 0.9 }],
        "largest-contentful-paint": ["error", { "maxNumericValue": 2500 }],
        "cumulative-layout-shift": ["error", { "maxNumericValue": 0.1 }]
      }
    }
  }
}
```
