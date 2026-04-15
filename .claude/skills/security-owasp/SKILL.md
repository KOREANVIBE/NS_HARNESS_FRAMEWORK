---
name: security-owasp
description: 인증·권한·입력검증·시크릿·DB 쿼리 등 OWASP Top 10 위협이 등장하는 코드 편집 시 자동 로드.
triggers:
  globs: ["**/api/**", "**/auth/**", "**/*.sql", "**/middleware/**", "**/routes/**"]
  keywords: ["password", "token", "secret", "sql", "eval", "innerHTML", "cookie", "session"]
activation: always
project_types: [web, api, library, cli]
references: [".claude/references/owasp-top10.md"]
---

## Process

1. 변경된 코드가 **경계**를 넘는지 확인한다 (사용자 입력·외부 API·DB·파일·쿠키·세션).
2. OWASP Top 10 각 항목(A01~A10)과 교차 점검한다 (`.claude/references/owasp-top10.md`).
3. 의존성이 추가/변경되면 `npm audit` 또는 `pip-audit` 실행.
4. 시크릿은 반드시 환경변수로 주입, 코드/로그/에러 메시지에 노출 금지.

## Rationalizations (변명 금지)

- ❌ "내부망이라 괜찮다" → 내부망도 뚫린다 (Lateral movement)
- ❌ "우리 도메인 사용자만 쓴다" → SSRF·CSRF 여지
- ❌ "HTTPS니까 안전" → 중간자 공격은 일부 시나리오에서 가능. 앱 계층 방어 별도 필요
- ❌ "어차피 POC라" → POC가 프로덕션이 되는 경우 흔함
- ❌ "라이브러리가 알아서" → 라이브러리도 취약점이 있다. `npm audit` 필수

## Red Flags

- 동적 코드 평가 API 사용 (문자열을 코드로 해석하는 함수 전반)
- 쉘 호출 함수에 사용자 입력 직접 전달 → 인자 배열 방식의 안전한 API 사용
- 원시 HTML 주입 API에 sanitize 없는 사용자 입력
- SQL 문자열 concat → parameterized query로 전환
- 하드코딩된 시크릿 (`"sk-..."`, `"AKIA..."`, `password: "..."`)
- 쿠키에 `httpOnly` / `secure` / `sameSite` 누락
- CORS `*` + credentials 동시 사용
- 약한 난수로 토큰 생성 → 암호학적 안전 난수(crypto 모듈) 사용
- 비밀번호 평문 저장 → bcrypt/argon2로 해시 + salt

## Verification

```bash
# 의존성 취약점
npm audit --audit-level=high
# 시크릿 스캔 (ripgrep)
rg -n 'sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}' -g '!node_modules' -g '!*.lock'
# SQL 인젝션 패턴
rg -n '"\s*\+\s*\w+' --type sql --type ts --type js
```

상세 체크리스트: `.claude/references/owasp-top10.md`
