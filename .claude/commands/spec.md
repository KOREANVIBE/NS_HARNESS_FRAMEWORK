**1단계: Define** — 요구사항을 검증 가능한 형태로 굳힌다.

---

## 입력
- 사용자의 자연어 요청
- `docs/PROJECT_TYPE.md`, `docs/PRD.md`, `docs/ARCHITECTURE.md`

## 절차

1. **PROJECT_TYPE 확인**: `docs/PROJECT_TYPE.md`의 `type:` 값을 읽는다. 타입이 미선언이면 사용자에게 먼저 선언을 요구한다.
2. **맥락 파악**: `docs/PRD.md`·`ARCHITECTURE.md`·`ADR.md`를 Read로 훑고 기존 기능과의 충돌을 확인한다.
3. **spec-writer subagent 호출**: 복잡한 요구사항이면 `.claude/agents/spec-writer.md`를 Task로 호출한다. 단순하면 직접 작성.
4. **PRD 갱신**: `docs/PRD.md`에 이 기능의 목적·사용자 시나리오·비기능 요구(성능·보안·접근성)를 추가한다.
5. **spec.md 작성**: `phases/{task}/spec.md`를 아래 템플릿으로 작성.

## spec.md 템플릿

```markdown
# Spec: {기능명}

## 배경
(왜 이 기능이 필요한가. 1-2문단.)

## 사용자 시나리오
1. ...
2. ...

## 기능 요구사항 (FR)
- FR-1: ...
- FR-2: ...

## 비기능 요구사항 (NFR)
- 성능: {예: LCP < 2.5s} — (web 타입이면 필수)
- 보안: {예: 인증된 사용자만 접근} — api/web 필수
- 접근성: {예: WCAG 2.1 AA} — web 필수

## Acceptance Criteria (실행 가능해야 함)
```bash
npm run build
npm test -- --run {task}
# 선택: python3 scripts/check_aeo.py --ci   # web일 때
```

## 범위 밖
- ...

## 열린 질문
- [ ] ...
```

## 금지

- **변명**: "대충", "일단", "나중에" 같은 표현을 AC에 쓰지 마라.
- **추상 AC**: "잘 동작해야 한다" 금지. 실행 커맨드와 예상 결과를 명시.
- **범위 확장**: 사용자가 요청하지 않은 기능을 FR에 넣지 마라.

## 완료 후

사용자에게 spec.md를 보여주고 승인받은 뒤 `/plan`으로 진행한다.
