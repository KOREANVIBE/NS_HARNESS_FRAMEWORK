# OWASP Top 10 (2021) 점검 체크리스트

각 항목은 변경된 코드에 대해 "이 위협이 재현 가능한가?"를 묻는다.

---

## A01:2021 — Broken Access Control

- [ ] 리소스 접근 시 **소유자/역할** 확인하는가?
- [ ] 직접 객체 참조(IDOR)가 인가 체크 없이 노출되는가? (`/api/user/{id}`)
- [ ] 클라이언트 hidden field로 권한을 전달하지 않는가?
- [ ] CORS가 과도하게 허용(`*` + credentials)되지 않는가?
- [ ] 관리자 API가 기본 차단 + 명시 허용인가?

**테스트**: 인증 없이 보호 엔드포인트 호출 → 401/403 반환 확인.

---

## A02:2021 — Cryptographic Failures

- [ ] 비밀번호는 `bcrypt`/`argon2`/`scrypt`로 해시 (MD5/SHA-1 금지)
- [ ] 난수는 `crypto.randomBytes` / `secrets.token_hex` (Math.random 금지)
- [ ] 통신은 TLS 1.2 이상
- [ ] 민감 데이터 저장 시 at-rest 암호화 (AES-256-GCM)
- [ ] 시크릿을 코드/로그/에러에 노출하지 않음

**테스트**: `git log -p`로 시크릿 누출 히스토리 검사. `trufflehog` 스캔.

---

## A03:2021 — Injection

- [ ] SQL: Prepared statement / ORM parameterized query
- [ ] NoSQL: 사용자 입력을 쿼리 객체에 직접 주입 금지
- [ ] OS 명령: `execFile(cmd, [args])` 방식, shell 경유 금지
- [ ] LDAP: 필터 이스케이프
- [ ] 템플릿 엔진: SSTI 방지 (autoescape on)

**테스트**: `' OR 1=1 --`, `; DROP TABLE`, `$where` 삽입 시 에러 처리 확인.

---

## A04:2021 — Insecure Design

- [ ] **Threat modeling**을 수행했는가? (STRIDE)
- [ ] Rate limiting이 민감 엔드포인트(로그인·비밀번호 재설정)에 적용?
- [ ] 비즈니스 로직 우회 가능? (할인 쿠폰 중복 적용, 음수 수량 등)

---

## A05:2021 — Security Misconfiguration

- [ ] 디버그/스택 트레이스가 프로덕션에 노출?
- [ ] 기본 계정/비밀번호 제거?
- [ ] 불필요한 기능 비활성화 (예: PUT/DELETE 안 쓰면 차단)
- [ ] 보안 헤더: `Content-Security-Policy`, `X-Frame-Options`, `Strict-Transport-Security`
- [ ] `.env` / `.git` / `/admin` 공개 경로 차단

---

## A06:2021 — Vulnerable and Outdated Components

- [ ] `npm audit --audit-level=high` 통과
- [ ] `pip-audit` / `bundle audit` 통과
- [ ] Lockfile 커밋됨
- [ ] SBOM 생성 (`cyclonedx-bom` 등)

---

## A07:2021 — Identification and Authentication Failures

- [ ] 비밀번호 정책 (최소 길이, 유출 DB 대조)
- [ ] MFA 지원
- [ ] 세션 토큰은 로그인 성공 시 재발급
- [ ] 세션 타임아웃 존재
- [ ] 쿠키에 `httpOnly`, `secure`, `sameSite=strict`
- [ ] 브루트포스 방어 (rate limit, 계정 잠금)

---

## A08:2021 — Software and Data Integrity Failures

- [ ] CI/CD 파이프라인 변조 방지 (signed commits, branch protection)
- [ ] 의존성 무결성 (`npm ci` + lockfile, SRI for CDN)
- [ ] 역직렬화(deserialization)에 신뢰 없는 데이터 사용 금지

---

## A09:2021 — Security Logging and Monitoring Failures

- [ ] 인증 실패 로그
- [ ] 접근 제어 실패 로그
- [ ] 서버 측 유효성 검사 실패 로그
- [ ] 로그에 PII/시크릿 포함 금지
- [ ] 중앙 집계 + 알림 (Sentry/Datadog/CloudWatch)

---

## A10:2021 — Server-Side Request Forgery (SSRF)

- [ ] 사용자 입력 URL로 내부 서비스 호출 금지
- [ ] 내부 네트워크(10.0.0.0/8, 169.254.0.0/16 등) 차단
- [ ] DNS rebinding 방어 (IP 고정)
- [ ] Redirect 허용 목록(allowlist)

---

## 자동 스캔 도구

| 도구 | 대상 | 명령 |
|------|------|------|
| npm audit | JS 의존성 | `npm audit --audit-level=high` |
| pip-audit | Python 의존성 | `pip-audit` |
| trufflehog | 시크릿 누출 | `trufflehog git file://.` |
| semgrep | 정적 분석 | `semgrep --config=auto` |
| zap | 동적 스캔 | `zap-baseline.py -t http://localhost` |
