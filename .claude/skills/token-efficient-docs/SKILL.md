---
name: token-efficient-docs
description: 문서를 AI 토큰 효율적으로 구성. 페이지당 25k 토큰 상한, 헤딩 계층, 구조화된 예제.
triggers:
  globs: ["docs/**", "README.md", "*.md"]
  keywords: ["documentation", "docs", "readme"]
activation: on-demand
project_types: [web, api, library, cli]
references: []
---

## 원칙

1. **페이지당 25,000 토큰 상한** (tiktoken 기준). 초과 시 분할.
2. **H1 유일**, H2-H3로 계층화. H4 이상 지양.
3. **TL;DR 맨 앞**: 3-5줄 요약을 첫 섹션에 둔다.
4. **구조 먼저, 산문 나중**: 표·목록·코드블록 우선, 긴 문단 지양.
5. **예제는 실행 가능**: "이런 식으로"가 아닌 복붙 가능한 코드.
6. **링크는 의미로**: "[여기](url)"가 아닌 "[Auth 가이드](url)".

## Process

1. **측정**:
   ```bash
   python3 scripts/token_count.py docs/ | sort -k2 -n -r
   ```
2. **분할 판단**: 25k 초과 파일은 주제별로 쪼갠다.
3. **구조 개선**:
   - H1 하나
   - 첫 섹션 = TL;DR 또는 Quickstart
   - 이후 섹션 = 주제별 H2
4. **중복 제거**: 같은 예제가 3개 문서에 있으면 하나로 통합하고 링크.
5. **코드블록 표준화**: 언어 지정(` ```ts `, ` ```bash `) 필수.

## 문서 유형별 템플릿

### README.md
```markdown
# {프로젝트명}

> 1-2줄 한 줄 소개

## Quick Start
(5줄 이내 설치 + 첫 사용)

## Features
- ...

## Docs
- [Guide](docs/guide.md)
- [API](docs/api.md)

## License
```

### Guide 문서
```markdown
# {주제}

## TL;DR
(3-5줄 요약)

## Prerequisites
- ...

## Step-by-Step
1. ...
2. ...

## Troubleshooting
## See Also
```

### API Reference
```markdown
# {모듈명}

## {함수명}(...)

**시그니처**: `foo(x: string, opts?: Opts): Result`

**설명**: 한 줄.

**Example**:
\`\`\`ts
foo("hello")
\`\`\`

**Errors**: `ValidationError` when ...
```

## Rationalizations (변명 금지)

- ❌ "길어야 진심" → 길어도 안 읽힌다. 요약이 기술
- ❌ "자세하게 쓴 만큼 정확" → 중복·verbose는 AI 인용 정확도 하락
- ❌ "나중에 정리" → 쌓일수록 정리 불가. 작성 시점에 구조화

## Red Flags

- H1이 여러 개
- 한 페이지 > 25,000 토큰
- "여기", "저기", "이것" 같은 맥락 의존 지시어
- 코드블록에 언어 지정 없음
- 예제가 실행 불가 (`TODO`, `...`, `<your-value>`)
- 같은 내용이 3곳 이상에 있음

## Verification

```bash
python3 scripts/token_count.py docs/ README.md CLAUDE.md
# 각 파일 < 25,000 목표

# H1 개수 체크
for f in docs/*.md; do 
  n=$(grep -c "^# " "$f"); 
  [ "$n" -ne 1 ] && echo "WARN: $f has $n H1"; 
done
```
