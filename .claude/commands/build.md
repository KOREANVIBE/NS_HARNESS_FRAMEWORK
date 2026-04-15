**3단계: Build** — 메타파일에 정의된 step을 자동 실행한다.

---

## 입력
- `phases/{task}/index.json` + `stepN.md` (모두 작성됨)

## 절차

```bash
python3 scripts/execute.py {task}           # 순차 실행
python3 scripts/execute.py {task} --push    # 완료 후 원격 push
```

실행 엔진은 아래를 자동 처리한다:

- `feat-{task}` 브랜치 생성/checkout
- 가드레일 주입: `CLAUDE.md` + `docs/*.md` 매 step 프롬프트에 포함
- 컨텍스트 누적: 완료 step의 `summary`를 다음 step에 전달
- 자가 교정: 실패 시 최대 3회 재시도 + 이전 에러 피드백
- 2단계 커밋: `feat({phase}): step N — {name}` + `chore({phase}): step N output`
- 타임스탬프: `created_at`, `started_at`, `completed_at`, `failed_at`, `blocked_at`

---

## 실행 중 주의

- **절대 수동 편집 금지**: execute.py 실행 중에는 `phases/{task}/`를 건드리지 마라. 상태 파일이 꼬인다.
- **중간 확인**: 진행 표시기가 1800초(30분) 이상 멈추면 hang. Ctrl+C 후 `git log --oneline -5`로 마지막 커밋 확인.

## 실패 복구

### `error` 상태
`phases/{task}/index.json`에서 해당 step을 찾아:
1. `error_message`를 읽고 원인을 파악한다. (복잡하면 `.claude/skills/blocker-triage/SKILL.md` 참조)
2. 필요한 외부 수정(의존성 설치, 환경변수 등)을 수행한다.
3. 해당 step의 `status`를 `"pending"`으로 바꾸고 `error_message`를 삭제한다.
4. `python3 scripts/execute.py {task}` 재실행.

### `blocked` 상태
1. `blocked_reason`을 읽는다 (예: "OPENAI_API_KEY 환경변수 필요").
2. 사용자가 직접 해결한 뒤 `status`를 `"pending"`으로 바꾸고 `blocked_reason`을 삭제.
3. 재실행.

---

## 완료 후

- 모든 step이 `completed`이면 `/test`로 진행.
- 실패 잔류 step이 있으면 복구 후 재실행.
