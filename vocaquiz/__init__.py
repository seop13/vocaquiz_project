"""VocaQuiz - 영어 단어장 퀴즈 프로그램 패키지.

이 폴더(vocaquiz)를 패키지로 만들어 주는 파일이다.
모듈 구성은 다음과 같다.
    file_io        단어장·오답노트·학습 기록 파일 읽기와 쓰기
    word_manager   단어 추가·삭제·검색·정렬
    quiz           문제 출제·채점, QuizSession 클래스
    validator      정규표현식으로 입력 형식 검사
    gui            Tkinter 화면 (VocaApp, BaseTab, 탭 클래스 3개)

사용 예)
    from vocaquiz import file_io, quiz
"""

__version__ = '2.0'
__author__ = '김민섭'

__all__ = ['file_io', 'word_manager', 'quiz', 'validator', 'gui']