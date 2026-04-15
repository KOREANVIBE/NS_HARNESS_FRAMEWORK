**2단계: Plan** — spec을 실행 가능한 step 단위로 분해한다.

---

## 입력
- `phases/{task}/spec.md` (승인된 스펙)
- `docs/ARCHITECTURE.md`, `docs/ADR.md`

## 절차

1. **skill 로드**: `.claude/skills/step-authoring/SKILL.md`를 먼저 읽고 7원칙을 숙지한다.
2. **Step 초안 작성**: spec의 FR·NFR을 층(레이어)별로 쪼갠다. 하나의 step = 하나의 모듈/레이어.
3. **의존성 정렬**: 타입 정의 → 데이터 레이어 → 서비스 → UI 순으로 정렬한다. 각 step의 입력/출력을 명시한다.
4. **사용자 피드백**: step 번호와 이름, 1-2줄 목적을 표 형태로 제시하고 승인받는다.
5. **메타파일 생성**: 승인 후 아래 3종 파일을 생성.

## 생성 파일

### `phases/index.json` (최초 task면 신설, 아니면 배열에 추가)
```json
{
  "phases": [
    { "dir": "{task}", "status": "pending" }
  ]
}
```

### `phases/{task}/index.json`
```json
{
  "project": "{프로젝트명}",
  "phase": "{task}",
  "steps": [
    { "step": 0, "name": "kebab-slug", "status": "pending" }
  ]
}
```

### `phases/{task}/stepN.md`
`.claude/references/step-template.md`의 골격을 그대로 따른다.

---

## 품질 체크 (저장 전 자가점검)

- [ ] 각 step은 독립 세션에서 실행 가능한가? (자기완결성)
- [ ] "앞에서" 같은 외부 참조가 없는가?
- [ ] AC가 실행 가능한 bash 커맨드로 적혀있는가?
- [ ] 금지사항이 "X를 하지 마라. 이유: Y" 형식인가?
- [ ] 시그니처 수준 지시인가 (구현체 강요 아님)?
- [ ] step 이름이 kebab-case slug인가?

## 금지

- step 하나에 여러 모듈 섞기
- 추상적 AC ("잘 동작해야 한다")
- 후속 step을 위한 "준비" step (대신 실제 작업에 포함)

## 완료 후

사용자에게 생성 파일 트리를 보여주고 `/build`로 진행할 것을 안내한다.
