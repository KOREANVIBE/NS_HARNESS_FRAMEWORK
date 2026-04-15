---
name: blocker-triage
description: step이 error/blocked 상태에 진입했을 때 로드. 원인 분류 → 복구 절차 → 재실행 가이드.
triggers:
  globs: ["phases/**/index.json"]
  keywords: ["error_message", "blocked_reason", "failed", "차단"]
activation: on-demand
project_types: [web, api, library, cli]
---

## Process

### 1) 상태 분류

`phases/{task}/index.json`의 step을 확인하고 아래 카테고리로 분류한다.

| 카테고리 | 증상 | 대응 |
|---------|------|------|
| **환경 미비** | 의존성·환경변수·포트·권한 누락 | 사용자 해결 → `status: pending` 후 재실행 |
| **외부 장애** | API down, rate limit, 네트워크 | 대기 후 재실행 또는 대안 경로 탐색 |
| **스펙 모호** | AC가 실제 구현과 충돌 | `/spec` 재진입해 AC 재정의 |
| **설계 결함** | 이전 step의 잘못된 인터페이스 | 이전 step부터 재실행 (status 되돌리기) |
| **진짜 버그** | 3회 재시도로도 해결 불가 | 수동 디버깅 후 재실행 |

### 2) error 상태 복구

```json
// 수정 전
{ "step": 2, "name": "api-layer", "status": "error",
  "error_message": "TypeError: Cannot read 'id' of undefined",
  "failed_at": "2026-04-15T10:00:00+09:00" }

// 수정 후
{ "step": 2, "name": "api-layer", "status": "pending" }
```

그 다음 `python3 scripts/execute.py {task}` 재실행.

### 3) blocked 상태 복구

```json
{ "step": 3, "name": "deploy", "status": "blocked",
  "blocked_reason": "VERCEL_TOKEN 환경변수가 필요합니다" }
```

→ 사용자가 토큰을 `.env`에 추가 → `status: pending`으로 변경 → 재실행.

### 4) 연쇄 실패 처리

후속 step도 줄줄이 실패했다면 **가장 먼저 실패한 step**으로 돌아간다. 그 step을 `pending`으로, 이후 step은 손대지 않는다. execute.py가 순차 재실행하며 후속 step도 다시 돌린다.

## Rationalizations (변명 금지)

- ❌ "status를 completed로 바꾸고 넘어가자" → 거짓 성공. 후속 step이 망가진 상태 위에 빌드됨
- ❌ "재시도 3번 실패했으니 skip" → 3회로도 못 풀면 설계·환경 문제. 원인을 찾아라
- ❌ "에러 메시지 지우고 재실행" → 원인 모르면 또 실패. 에러를 읽고 분류 먼저

## Red Flags

- 같은 step이 4회 이상 error → 설계 결함 또는 환경 문제. 수동 조사 필요
- `blocked`가 사용자 응답 없이 방치 → 배포 지연의 온상
- git log에 `skip step`, `bypass` 같은 커밋 메시지 → 조사 필요

## Verification

```bash
# 현재 blocker 현황
python3 -c "
import json, pathlib
for f in pathlib.Path('phases').glob('*/index.json'):
    d = json.loads(f.read_text(encoding='utf-8'))
    for s in d.get('steps', []):
        if s['status'] in ('error', 'blocked'):
            print(f'{f.parent.name}/step{s[\"step\"]}: {s[\"status\"]} — {s.get(\"error_message\") or s.get(\"blocked_reason\")}')
"
```
