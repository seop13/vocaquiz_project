<div align="center">

# 📘 VocaQuiz

**만들고, 풀고, 틀린 것만 다시.**
카테고리 단어장 · 랜덤 퀴즈 · 자동 오답노트를 갖춘 Tkinter 영어 단어 퀴즈 프로그램

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-1F2A44)
![Dependencies](https://img.shields.io/badge/dependencies-none-2F5FBF)
![flake8](https://img.shields.io/badge/flake8-passing-brightgreen)
![Version](https://img.shields.io/badge/version-v2.0-F2A65A)

<img src="docs/images/demo.gif" width="640" alt="VocaQuiz 시연: 퀴즈를 풀고, 틀린 단어를 오답노트로 다시 풀고, 학습 기록을 확인한다">

<sub>퀴즈 4문제 → 1개 오답 → [오답노트 풀기]로 다시 맞히기 → 학습 기록 확인</sub>

</div>

---

## 목차

- [왜 만들었나](#왜-만들었나)
- [주요 기능](#주요-기능)
- [바로 실행하기](#바로-실행하기)
- [구조](#구조)
- [코드 하이라이트](#코드-하이라이트)
- [개발하며 해결한 문제](#개발하며-해결한-문제)
- [배운 점](#배운-점)
- [수업 내용 적용](#수업-내용-적용)
- [개발 과정](#개발-과정)

---

## 왜 만들었나

영어 단어를 외울 때 가장 시간이 아까운 건 **이미 아는 단어를 또 보는 것**입니다.
VocaQuiz는 틀린 단어를 자동으로 모아 두고, 다시 맞히면 알아서 지워 줍니다. 그래서 공부할수록 **외워야 할 단어만 남습니다.**

---

## 주요 기능

| | 기능 | 설명 |
|:---:|---|---|
| 📂 | **카테고리 단어장** | 과일·동물·AI 용어처럼 주제별로 단어장을 나눠 관리 (추가·삭제·검색) |
| 🎯 | **랜덤 퀴즈** | 영어 → 뜻 / 뜻 → 영어, 단어장 하나 또는 전체에서 원하는 문제 수만큼 |
| ❌ | **자동 오답노트** | 틀린 단어는 자동 저장, 다시 맞히면 자동 삭제 |
| 📊 | **학습 기록** | 푼 횟수, 평균 정답률, 최고 점수, 날짜별 점수 표 |
| ✅ | **입력 검사** | 정규표현식으로 영어 단어·한글 뜻·문제 수 형식을 확인하고 안내 |

| 단어장 | 학습 기록 |
|:---:|:---:|
| <img src="docs/images/word.png" width="400" alt="단어장 탭"> | <img src="docs/images/record.png" width="400" alt="학습 기록 탭"> |

---

## 바로 실행하기

외부 라이브러리 없이 **Python만 있으면** 됩니다. (Tkinter는 Python에 기본 포함)

```bash
git clone https://github.com/seop13/vocaquiz_project.git
cd vocaquiz_project
python main.py
```

처음 실행하면 `data/` 폴더와 빈 `기본` 단어장이 자동으로 만들어집니다.

<details>
<summary>가상환경(venv)에서 실행하기</summary>

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
python main.py
```
</details>

<details>
<summary>모듈 단위 테스트와 코드 검사</summary>

기능 모듈마다 `if __name__ == '__main__':` 테스트 코드가 있어 따로 실행해 볼 수 있습니다.

```bash
python -m vocaquiz.quiz           # 출제·채점·QuizSession 테스트
python -m vocaquiz.validator      # 정규식 입력 검사 테스트
python -m vocaquiz.word_manager   # 단어 추가·삭제·검색 테스트
python -m vocaquiz.file_io        # 단어장 파일 읽기 테스트

pip install flake8
flake8 main.py vocaquiz           # PEP-8 검사 (오류 0건)
```
</details>

---

## 구조

```
vocaquiz_project/
├─ main.py                 # 시작점: gui.run() 한 줄
├─ vocaquiz/               # 패키지
│  ├─ gui.py               # 화면: VocaApp, BaseTab → WordTab / QuizTab / RecordTab
│  ├─ file_io.py           # 단어장·오답노트·기록 파일 읽기와 쓰기
│  ├─ word_manager.py      # 단어 추가·삭제·검색·정렬
│  ├─ quiz.py              # 출제·채점, QuizSession 클래스
│  ├─ validator.py         # 정규식 입력 검사
│  └─ assets/icon.png
└─ data/                   # 실행하면 자동 생성 ("영어,뜻" 한 줄씩 저장)
   ├─ wordbooks/과일.txt …
   ├─ wrong.txt
   └─ records.txt
```

**호출은 위에서 아래로, 한 방향으로만 흐릅니다.**

```
main.py → gui.py → file_io · word_manager · quiz · validator → data/
```

예를 들어 **[추가] 버튼**을 누르면:

```
gui.WordTab.add_word()          입력칸의 영어와 뜻을 읽고
 → validator.check_word_input() 형식을 검사하고
 → word_manager.add_word()      단어장 딕셔너리에 넣고
 → file_io.save_category()      과일.txt에 저장한 뒤
 → 화면의 표를 다시 그린다
```

기능 모듈은 화면을 전혀 모릅니다. 그래서 카테고리 단어장 기능을 추가할 때 **`quiz.py`는 한 줄도 고치지 않았습니다.**

---

## 코드 하이라이트

**퀴즈 한 판 = 객체 하나 (`QuizSession`)** · 진행 상태는 비공개 속성으로 숨기고, 매직 메서드로 상태를 확인합니다.

```python
self.__index = 0         # 밖에서 바꿀 수 없는 진행 상태
len(session)             # __len__ → 10
print(session)           # __str__ → 과일 퀴즈 (3/10)
```

**탭 3개를 한 줄로 갱신 (상속과 다형성)** · 세 탭이 `BaseTab`을 상속하고 `refresh()`를 각자 다르게 구현합니다.

```python
for tab in self.tabs:    # WordTab, QuizTab, RecordTab
    tab.refresh()        # 탭마다 자기 방식대로
```

---

## 개발하며 해결한 문제

<details open>
<summary><b>🔍 내 노트북에서만 글씨가 흐리고 창 아래가 잘렸다</b></summary>

- **원인:** 윈도우 화면 배율(125%, 150%). 흐릿한 글씨는 배율 확대 때문이었고, 선명하게 하려고 DPI 인식을 켜자 이번엔 픽셀로 정한 창 크기가 작아져 아래가 잘렸다.
- **해결:** `SetProcessDpiAwareness`로 선명하게 그리고, 현재 배율을 계산해 크기를 곱해 주는 `px()` 함수를 만들어 모든 크기에 적용했다.

```python
def px(self, size):
    """100% 배율 기준 픽셀 크기를 현재 화면 배율에 맞게 바꾼다."""
    return int(size * self.scale)
```
</details>

<details>
<summary><b>🖼️ 창 아이콘이 안 보이는데 오류도 없었다</b></summary>

- **원인:** 아이콘 파일 이름이 달랐는데, 예외처리로 오류를 조용히 넘기게 만들어 둬서 원인을 찾기 어려웠다.
- **해결:** 파일을 못 찾으면 **어느 경로를 찾았는지 알려 주도록** 바꿨다. 작업표시줄 아이콘도 보이도록 `AppUserModelID`를 지정했다.
</details>

<details>
<summary><b>📦 파일을 나눴더니 오히려 복잡해졌다</b></summary>

- **상황:** 화면 코드가 650줄을 넘어 탭마다 파일을 나눴더니 모듈이 14개까지 늘었다.
- **해결:** 클래스 구조(BaseTab 상속)는 그대로 두고 화면 코드를 `gui.py` 하나로 다시 합쳤다. 기능 모듈 4개 + 화면 1개라는 **역할 기준 구조**가 되었다.
</details>

<details>
<summary><b>✂️ 예쁘지만 필요 없는 코드</b></summary>

- **상황:** 둥근 버튼과 카드를 Canvas로 직접 그렸지만, 기능은 그대로이고 코드만 140줄 가까이 늘었다.
- **해결:** 과감히 빼고 ttk 스타일(clam 테마)로 색과 여백만 다듬었다.
</details>

---

## 배운 점

| | 겪은 일 | 배운 점 |
|---|---|---|
| **설계** | 기능과 화면을 나눠 둔 덕분에 카테고리 기능을 넣을 때 퀴즈 코드를 고치지 않았다 | 처음에 어떻게 나누느냐가 나중에 고칠 양을 결정한다 |
| **자료구조** | 단어를 딕셔너리 `{영어: 뜻}`로 저장하니 검색·삭제·중복 확인이 for문 없이 한 줄로 끝났다 | 자료구조 선택이 코드의 길이와 난이도를 바꾼다 |
| **판단** | 모듈 14개 → 다시 합침, 둥근 위젯 → 다시 뺌 | 더하는 것만큼 덜어내는 것도 중요하다 |
| **습관** | 내 화면 배율에서만 깨지는 문제, 조용히 넘긴 오류 | 다른 환경을 생각하고, 오류는 원인을 알려 주게 만든다 |

---

## 수업 내용 적용

<details>
<summary>파이썬기초실습 03~11강을 어디에 썼는지 보기</summary>

| 단원 | 적용한 곳 |
|---|---|
| 03 함수 | 기능마다 함수 하나, 기본값 인수 `make_quiz(words, n=10)`, True/False 반환 |
| 04 모듈·패키지 | `vocaquiz` 패키지, `random.sample`로 중복 없이 출제, `__name__ == '__main__'` 테스트 |
| 05 PEP-8 | 이름 규칙·독스트링, flake8 오류 0건 |
| 06 파일·예외처리 | `with open` + utf-8, `'w'`/`'a'` 모드, `FileNotFoundError`·`ValueError` 처리 |
| 07 람다·정규식 | `filter(lambda …)`, `sorted(key=lambda …)`, `re.compile` 입력 검사 |
| 08 Git | 기능별 feat/fix 커밋, `.gitignore`, 브랜치 작업 후 병합, v1.0·v2.0 태그 |
| 09 디버깅 | VS Code `launch.json`으로 `main.py`부터 중단점 디버깅 |
| 10 클래스 | `QuizSession` 캡슐화·매직 메서드, `BaseTab` 상속과 다형성 |
| 11 Tkinter | Notebook 탭, Treeview 표, Progressbar, `bind('<Return>')`, `iconphoto` |
</details>

---

## 개발 과정

| 1. 계획 | 2. 콘솔 v1.0 | 3. GUI v2.0 | 4. 카테고리 | 5. 클래스 | 6. 구조 정리 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 기능·패키지 설계 | 핵심 기능 완성 | Tkinter 연결 | 주제별 단어장 | 캡슐화·상속 | gui.py 하나로 |

| 태그 | 내용 |
|---|---|
| [`v1.0`](https://github.com/seop13/vocaquiz_project/tree/v1.0) | 콘솔 버전: 함수·파일·예외처리로 핵심 기능 완성 |
| [`v2.0`](https://github.com/seop13/vocaquiz_project/tree/v2.0) | Tkinter GUI, 카테고리 단어장, 클래스 구조 |

**앞으로 넣고 싶은 기능:** 많이 틀린 단어를 먼저 내는 맞춤 출제 · 발음 듣기 · CSV로 단어장 불러오기

---

<div align="center">

**김민섭** · 전주대학교 인공지능학과 · [@seop13](https://github.com/seop13)
<br><sub>파이썬기초실습 기말 프로젝트 (2026)</sub>

</div>