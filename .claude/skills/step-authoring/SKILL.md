---
name: step-authoring
description: /plan 단계에서 step.md 작성 시 로드. 7원칙에 따른 자기완결성 있는 step 문서 작성.
triggers:
  globs: ["phases/**/step*.md"]
  keywords: ["step 설계", "step.md", "plan"]
activation: on-demand
project_types: [web, api, library, cli]
references: [".claude/references/step-template.md"]
---

## 7원칙

1. **Scope 최소화** — 하나의 step은 하나의 레이어/모듈만 다룬다. 여러 모듈을 동시 수정해야 하면 step을 쪼갠다.
2. **자기완결성** — 각 step 파일은 독립된 Claude 세션에서 실행된다. "이전에 얘기한 대로" 같은 외부 참조는 금지. 필요한 정보는 파일 안에 적는다.
3. **사전 준비 강제** — 관련 문서 경로와 이전 step의 산출 파일 경로를 명시한다. 세션이 코드를 읽고 맥락을 파악한 뒤 작업하도록 유도한다.
4. **시그니처 수준 지시** — 함수/클래스의 인터페이스만 제시하고 내부 구현은 에이전트 재량에 맡긴다. 단, 설계 의도에서 벗어나면 안 되는 규칙(멱등성·보안·데이터 무결성)은 명시한다.
5. **AC는 실행 가능한 커맨드** — "동작해야 한다" 같은 추상 서술 금지. `npm run build && npm test` 같은 실제 명령을 적는다.
6. **주의사항은 구체적** — "조심해라" 대신 "X를 하지 마라. 이유: Y" 형식으로 적는다.
7. **네이밍** — step name은 kebab-case slug (예: `project-setup`, `auth-flow`, `api-layer`).

## Process

1. `.claude/references/step-template.md`의 골격을 복사한다.
2. spec.md의 FR/NFR을 해당 step이 책임질 범위로 좁힌다.
3. **읽어야 할 파일** 섹션에 의존 문서·이전 step 산출물을 나열한다.
4. **작업** 섹션에 시그니처 수준 지시를 적는다 (구현체 강요 금지).
5. **AC** 섹션에 실행 가능한 bash 커맨드를 적는다.
6. **검증 절차** 섹션에 상태 전이 규칙(`completed`/`error`/`blocked`)을 포함한다.
7. **금지사항** 섹션에 "X 금지. 이유: Y" 3-5개를 적는다.

## Rationalizations (변명 금지)

- ❌ "앞 step 설명대로" → 자기완결성 위반. 필요한 내용은 다시 적어라
- ❌ "대충 이런 식으로" → AC 불가능. 구체적 커맨드로
- ❌ "필요하면 알아서" → 시그니처를 제시하고 구현만 맡겨라
- ❌ "한 번에 처리" → scope 최소화 위반. 쪼개라

## Red Flags

- step.md에 "이전에", "위에서", "아까" 같은 외부 참조
- AC가 "잘 돌아가야 한다", "적절히 처리"
- 금지사항이 비어있음 (대부분 최소 2개는 있어야)
- step 이름이 공백/snake_case/대문자 (kebab-case 규칙 위반)
- 한 step에서 3개 이상 레이어 수정

## Verification

```bash
# step.md가 독립 실행 가능한지 검증
python3 scripts/verify_ac.py {task} --step N --dry-run
```

상세 템플릿: `.claude/references/step-template.md`
