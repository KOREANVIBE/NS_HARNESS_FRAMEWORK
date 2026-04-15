# 프로젝트 타입 선언

```yaml
type: library
# 선택지: web | api | library | cli
```

> 이 파일은 하네스의 **skill 활성화 게이트**다. 모든 에이전트는 작업 시작 시 이 값을 먼저 확인한다.

---

## 타입별 활성 skill 매트릭스

| Skill | web | api | library | cli |
|-------|:---:|:---:|:-------:|:---:|
| tdd | ● | ● | ● | ● |
| code-review-5axis | ● | ● | ● | ● |
| step-authoring | ● | ● | ● | ● |
| blocker-triage | ● | ● | ● | ● |
| security-owasp | ● | ● | ● | ● |
| performance-cwv | ● | ● | ○ | ○ |
| seo-aeo | ● | ○ | ○ | ○ |
| llms-txt | ● | ○ | ● | ○ |
| token-efficient-docs | ● | ● | ● | ● |

`●` = 기본 활성, `○` = 기본 비활성 (수동 로드 가능).

---

## 타입 변경 시

1. 위 YAML 블록의 `type:` 값을 수정한다.
2. `llms.txt`를 재생성한다: `python3 scripts/gen_llms_txt.py`
3. 새 타입에 맞는 skill이 다음 step 프롬프트부터 반영된다 (execute.py가 CLAUDE.md + docs/*.md를 자동 주입).

---

## 서브타입 힌트 (선택)

프로젝트 성격을 더 세밀하게 전달하려면 아래를 추가로 적어둔다.

- **framework**: Next.js 15 / Express / FastAPI / ...
- **runtime**: Node 20 / Python 3.12 / Deno / ...
- **deploy_target**: Vercel / AWS Lambda / self-hosted / ...
- **public_surface**: web ui / rest api / sdk package / cli binary / ...

에이전트는 이 힌트를 보고 skill 적용 정도를 조절한다.
