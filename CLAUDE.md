# 프로젝트: {프로젝트명}

이 프로젝트는 **NS Harness Framework**를 사용한다. 모든 작업은 6단계 워크플로우를 따른다.

---

## 6단계 워크플로우

| 단계 | 슬래시 | 목적 | 산출물 |
|------|--------|------|--------|
| 1. Define | `/spec` | 요구사항·AC 정의 | `docs/PRD.md`, `phases/{task}/spec.md` |
| 2. Plan | `/plan` | Step 분해·메타파일 생성 | `phases/index.json`, `phases/{task}/index.json`, `stepN.md` |
| 3. Build | `/build` | 순차 자동 실행 (재시도/커밋 포함) | `feat-{task}` 브랜치 + 커밋 |
| 4. Verify | `/test` | AC 실행·커버리지·회귀 확인 | 테스트 리포트 |
| 5. Review | `/review` | 5축 리뷰 (정확/설계/성능/보안/가독) | `phases/{task}/review.md` |
| 6. Ship | `/ship` | CHANGELOG·tag·PR | `v{phase}` 태그 |

전체 흐름을 한 번에 안내받으려면 `/harness`를 사용한다.

---

## 프로젝트 타입 선언 (의무)

모든 작업 시작 전 `docs/PROJECT_TYPE.md`를 반드시 읽고 타입을 확인한다. 타입에 따라 활성화되는 skill이 다르다.

- `web` — 프런트엔드/풀스택 웹앱. **seo-aeo, llms-txt, performance-cwv, token-efficient-docs** 활성
- `api` — 백엔드 API 서비스. **security-owasp, performance-cwv** 활성
- `library` — 재사용 라이브러리. **tdd, security-owasp** 활성
- `cli` — 커맨드라인 도구. **tdd, security-owasp** 활성

타입과 무관하게 항상 활성: **tdd, code-review-5axis, step-authoring, blocker-triage**.

---

## 기술 스택
- {프레임워크 (예: Next.js 15)}
- {언어 (예: TypeScript strict mode)}
- {스타일링 (예: Tailwind CSS)}

## 아키텍처 규칙
- CRITICAL: {절대 지켜야 할 규칙 1 (예: 모든 API 로직은 app/api/ 라우트 핸들러에서만 처리)}
- CRITICAL: {절대 지켜야 할 규칙 2 (예: 클라이언트 컴포넌트에서 직접 외부 API를 호출하지 말 것)}
- {일반 규칙 (예: 컴포넌트는 components/ 폴더에, 타입은 types/ 폴더에 분리)}

## 개발 프로세스
- CRITICAL: 새 기능 구현 시 반드시 테스트를 먼저 작성하고, 테스트가 통과하는 구현을 작성할 것 (TDD)
- 커밋 메시지는 conventional commits 형식을 따를 것 (feat:, fix:, docs:, refactor:)
- 변명 금지: "내부망이라 괜찮다", "어차피 안 쓸 거다", "나중에 리팩터링" → `.claude/skills/*/SKILL.md`의 Rationalizations 섹션 참조
- 각 step 완료 시 AC를 실제 실행해 검증한다: `python3 scripts/verify_ac.py {task} --step {N}`

## 명령어
```
npm run dev      # 개발 서버
npm run build    # 프로덕션 빌드
npm run lint     # ESLint
npm run test     # 테스트
```

## Skills / Agents / References

- `.claude/skills/*/SKILL.md` — 영역별 전문 지식 (자동/수동 로드)
- `.claude/agents/*.md` — 전문 subagent (Task 도구로 호출)
- `.claude/references/*.md` — 상세 체크리스트 (필요 시 Read)
