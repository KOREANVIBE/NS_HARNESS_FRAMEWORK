**6단계: Ship** — 검증·리뷰가 끝난 변경을 배포 가능 상태로 봉인한다.

---

## 선행 조건
- 모든 step `completed`
- `phases/{task}/verify.md` 통과 기록
- `phases/{task}/review.md` 에 미해결 critical 이슈 없음

## 절차

1. **CHANGELOG 갱신**:
   - `CHANGELOG.md` (없으면 신설, Keep a Changelog 포맷).
   - 섹션: `### Added | Changed | Deprecated | Removed | Fixed | Security`.
   - 각 항목은 사용자 관점 한 줄 + 관련 commit hash.
2. **버전 결정** (Semantic Versioning):
   - breaking → major, feature → minor, fix → patch.
   - `package.json` / `pyproject.toml` 등의 버전을 갱신한다.
3. **태그 생성**:
   ```bash
   git tag -a v{version} -m "release: {task}"
   ```
4. **PR 생성** (원격 저장소가 GitHub/GitLab이면):
   ```bash
   gh pr create --title "feat: {task}" --body-file phases/{task}/review.md
   ```
   본문에는 spec.md 링크, 5축 리뷰 요약, verify 결과를 포함.
5. **phases 상태 확정**: `phases/index.json`의 해당 phase를 `"status": "completed"`로 (execute.py가 이미 했을 수 있음 — 중복 안전).

---

## 금지

- **리뷰 우회**: review.md에 "나중에 고침"이 critical 레이블에 붙어있으면 ship 금지.
- **미검증 변경 포함**: 이 task에 포함되지 않은 수정 사항을 끌어오지 마라. 분리 commit.
- **force push**: `git push --force`는 PreToolUse 훅이 차단한다. 필요하면 사용자에게 명시 승인 받기.

## Ship 이후

- 배포 파이프라인이 있으면 태그 기준으로 자동 실행됨을 확인.
- 없으면 README.md에 배포 절차를 기록.
- 다음 task를 위해 `/spec`부터 재진입.
