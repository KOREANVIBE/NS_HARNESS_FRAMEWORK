# Step.md Template

`phases/{task}/stepN.md` 작성 시 이 골격을 그대로 사용한다. 7원칙은 `.claude/skills/step-authoring/SKILL.md` 참조.

---

## 골격

```markdown
# Step {N}: {이름}

## 읽어야 할 파일

먼저 아래 파일들을 읽고 프로젝트의 아키텍처와 설계 의도를 파악하라:

- `/docs/CLAUDE.md`
- `/docs/PROJECT_TYPE.md`
- `/docs/ARCHITECTURE.md`
- `/docs/ADR.md`
- {이전 step에서 생성/수정된 파일 경로}

이전 step의 산출물을 꼼꼼히 읽고, 설계 의도를 이해한 뒤 작업하라.

## 작업

{구체적 구현 지시. 파일 경로, 클래스/함수 시그니처, 로직 설명 포함.
코드 스니펫은 **시그니처 수준**만 제시하고, 구현체는 에이전트에게 맡겨라.
단, 설계 의도에서 벗어나면 안 되는 규칙(멱등성·보안·데이터 무결성)은 명시하라.}

예:
- `src/lib/search/index.ts`에 아래 인터페이스를 export하라:
  ```ts
  export interface SearchOptions {
    query: string;
    limit?: number;
    offset?: number;
  }
  export async function search(opts: SearchOptions): Promise<SearchResult[]>;
  ```
- 내부 구현은 재량. 단, 네트워크 호출은 AbortSignal을 받아야 한다.

## Acceptance Criteria

```bash
npm run lint
npm run build
npm test -- --run src/lib/search
```

## 검증 절차

1. 위 AC 커맨드를 실행한다.
2. 아키텍처 체크리스트:
   - ARCHITECTURE.md 디렉토리 구조 준수?
   - ADR 기술 스택 내?
   - CLAUDE.md의 CRITICAL 규칙 위반 없음?
3. 결과에 따라 `phases/{task}/index.json`의 해당 step을 업데이트:
   - 성공 → `"status": "completed"`, `"summary": "산출물 한 줄 요약"`
   - 3회 시도 후 실패 → `"status": "error"`, `"error_message": "구체적 내용"`
   - 사용자 개입 필요 → `"status": "blocked"`, `"blocked_reason": "사유"` 후 즉시 중단

## 금지사항

- {X를 하지 마라. 이유: Y}
- 기존 테스트를 깨뜨리지 마라
- spec.md의 범위를 벗어나는 기능을 추가하지 마라
- `any` 타입으로 도피하지 마라. 이유: 타입 안정성 붕괴
```

---

## summary 작성 가이드

`summary`는 다음 step의 프롬프트에 자동 주입된다. 다음 step이 의존할 수 있는 정보를 담아라.

**좋은 summary 예**:
- "search/index.ts에 SearchOptions·search()·SearchResult 타입/함수 export. 내부는 fuse.js 사용. 테스트 12개 통과."
- "/api/search 라우트 추가. POST만 허용, body 검증은 zod. rate limit 미적용."

**나쁜 summary 예**:
- "완료" (정보 없음)
- "검색 기능을 추가했다" (파일·인터페이스 불명)

---

## AC 작성 안티패턴

| ❌ 나쁜 AC | ✅ 좋은 AC |
|-----------|----------|
| "검색이 잘 동작해야 한다" | `npm test -- --run src/lib/search` |
| "성능이 빨라야 한다" | `npm run bench -- search && node -e "..."` (임계값 비교) |
| "에러 처리됨" | 실패 케이스 테스트 존재 + `npm test`로 확인 |
| "UI가 깨지지 않음" | Playwright 스냅샷 / visual regression 테스트 실행 |
