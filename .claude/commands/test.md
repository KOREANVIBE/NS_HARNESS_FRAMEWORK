**4단계: Verify** — Build 산출물이 AC를 실제로 만족하는지 검증한다.

---

## 입력
- 모든 step이 `completed`인 `phases/{task}/`
- spec.md의 AC 블록

## 절차

1. **AC 자동 실행**: `.claude/references/step-template.md`에 따라 `stepN.md`의 ```bash AC``` 블록을 실행.
   ```bash
   python3 scripts/verify_ac.py {task}            # 전체 step
   python3 scripts/verify_ac.py {task} --step 2   # 단일 step
   ```
2. **커버리지 확인** (TDD 강제):
   ```bash
   npm run test -- --coverage
   ```
   - 신규 파일의 라인 커버리지 80% 미만이면 `test-writer` subagent를 호출해 누락 테스트 보강.
   - 피라미드 비율: 단위 80% / 통합 15% / E2E 5% (`.claude/references/tdd-playbook.md` 참조)
3. **회귀 체크**: 기존 테스트가 깨지지 않았는지 확인.
   ```bash
   npm run lint && npm run build && npm test
   ```
4. **타입별 추가 검증** (`docs/PROJECT_TYPE.md`에 따라):
   - `web`: `python3 scripts/check_aeo.py --ci`
   - `api`: 보안 스모크 테스트 (인증 없는 요청 거절 등)
   - `library`: 공개 API 시그니처 변경 감지 (`npm run build -- --emitDeclarationOnly`)

---

## 금지

- **커버리지 조작**: 테스트 없는 코드를 `/* istanbul ignore */`로 가리는 행위 금지.
- **Skip**: AC가 느리다고 `.skip`/`xit`로 처리 금지. 느리면 왜 느린지 분석.
- **모킹 남용**: DB·외부 API 경계만 모킹. 내부 로직까지 모킹하면 테스트가 거짓말을 한다.

## 실패 시

- AC 실패 → `phases/{task}/index.json`의 해당 step을 `"pending"` + `error_message`에 실패 원인 기록 후 `/build` 재호출.
- 커버리지 미달 → test-writer로 테스트 보강 후 재실행.

## 완료 후

`phases/{task}/verify.md`에 아래 요약을 남기고 `/review`로 진행.

```markdown
# Verify: {task}
- AC: ✅ (N/N passed)
- Coverage: 85% (lines) / 78% (branches)
- Regression: 통과
- 특이사항: (있으면)
```
