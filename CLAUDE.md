# bakerydemo — 현행 판으로 올리기

레거시 bakerydemo(Wagtail 2.16 · Django 4.0 · Python 3.10)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」대로다.

- 문제 목록: `notes/problems.md`

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` | 묻고 고친다 |
| `.claude/` | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 저장소 폴더에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 (근거 = 파일:줄 또는 명령 출력)
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다. 중간 판을 거치지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘 뒤 사람에게 알린다.
- 커밋은 사람이 요청할 때만 한다. 태그는 사람이 한다(`git tag`를 하지 않는다).
