# AI 인스트럭션 설계 가이드북

> AI와의 효과적인 협업을 위한 체계적인 인스트럭션 설계 방법론

## 📖 프로젝트 소개

이 프로젝트는 AI에게 일을 맡길 때 무엇을 지시에 남겨야 하는지를 가이드북 형태로 정리합니다. 모델이 바뀌어도 남는 판단 기준은 본문에, 지금의 모델과 도구에 기대는 실행법은 날짜를 붙인 부록에 둡니다.

**프로젝트 목표**
- 모델이 채울 수 없는 판단 기준(원하는 것, 더 중요한 것, 하면 안 되는 것, 확인하는 법)을 지시에 남기는 방법론 제시
- 두 독자를 위한 실용적 가이드: 코딩 없이 AI를 쓰는 분과, 에이전트를 직접 운영하는 개발자
- 요령은 날짜를 붙여 부록에 두고, 모델이 바뀌면 부록부터 갱신

> **지금 읽을 판**: [새 판 초안 목차](doc/v2/index.md). 2026년 12월에 처음부터 새로 썼습니다.

---

## 📚 콘텐츠 구성

### 본문: 모델이 바뀌어도 남는 판단 기준

코딩 지식 없이 읽을 수 있습니다.

- [서문. 모델이 바뀌어도 남는 것](doc/v2/00-preface.md)
- [1장. 지시가 하는 일](doc/v2/01-what-instructions-do.md)
- [2장. 원하는 것](doc/v2/02-what-you-want.md)
- [3장. 더 중요한 것](doc/v2/03-what-matters-more.md)
- [4장. 하면 안 되는 것](doc/v2/04-what-not-to-do.md)
- [5장. 확인하는 법](doc/v2/05-how-to-check.md)
- [6장. 지시할까, 도구로 강제할까, 모델에 맡길까](doc/v2/06-instruct-enforce-or-leave.md)
- [7장. 같은 말, 같은 뜻](doc/v2/07-same-word-same-meaning.md)
- [8장. 컨텍스트, 눈앞에 놓인 것](doc/v2/08-context-in-front.md)
- [9장. 여러 일이 함께 쓰는 컨텍스트](doc/v2/09-shared-context.md)

### 부록: 독자별 실행법

- [부록 A. 2026년 비개발자 실행법](doc/v2/appendix-a-non-developers-2026.md): 코딩 없이 AI를 쓰는 분 (2026년 12월 기준)
- [부록 B. 2026년 개발자 실행법](doc/v2/appendix-b-developers-2026.md): 에이전트를 직접 운영하는 개발자 (2026년 12월 기준)
- [부록 C. 여럿이 함께 쓰는 지시](doc/v2/appendix-c-shared-instructions.md): 팀에서 지시를 함께 관리하는 분
- [부록 D. 조직의 컨텍스트 돌보기](doc/v2/appendix-d-organization-context.md): 여러 일이 함께 쓰는 결정을 관리하는 분

---

## 🚀 어디서부터 읽을까

- **처음이라면**: 서문부터 순서대로 읽고, 자신에게 맞는 부록으로 가세요.
- **당장 써먹을 방법이 필요하다면**: 서문과 1장을 읽은 뒤 부록 A나 B로 건너뛰세요.
- **첫 원고가 궁금하다면**: [1권](doc/book1/vol-1-index.md), [2권](doc/book2/vol-2-index.md), [3권 초안](doc/book3-draft/)을 기록으로 남겨 두었습니다. 새 판을 읽는 데 필요하지는 않습니다.

---

## 🔧 프로젝트 템플릿 사용하기

이 프로젝트의 작업 관리 시스템을 다른 프로젝트에도 적용할 수 있습니다.

### 템플릿 폴더 복사하기

```bash
# project-template 폴더를 새 프로젝트에 복사
cp -r project-template/. /path/to/new-project/

# 또는 특정 부분만 복사
cp -r project-template/.ai-workspace /path/to/new-project/
cp project-template/.instructions.md /path/to/new-project/
```

### 템플릿에 포함된 내용

**작업 관리 시스템** (`.ai-workspace/`)
- `GUIDE.md` - 작업 가이드 및 원칙
- `PROGRESS.md` - 현재 작업 위치 추적
- `ROADMAP.md` - 전체 분기 계획
- `ARCHIVE.md` - 완료된 분기 기록
- `COMMIT-RULES.md` - 커밋 메시지 규칙
- `library/` - 재사용 가능한 Workflow/Task 템플릿

**Quarter 템플릿** (`00001-Q/`, `00002-Q/`)
- Phase/Sprint/Story 구조 예시
- 각 레벨의 index.md 템플릿

**프로젝트 설정**
- `.instructions.md` - AI 작업 지침 템플릿
- `.github/` - GitHub Copilot 설정 (선택사항)

### 사용 시 수정 필요 사항

1. **`.instructions.md`** - 프로젝트에 맞게 작업 규칙 수정
2. **`ROADMAP.md`** - 실제 Quarter 계획으로 교체
3. **Quarter 디렉토리** - 필요에 따라 구조 조정

자세한 사용 방법은 `project-template/.ai-workspace/GUIDE.md`를 참조하세요.
