"""VocaQuiz GUI 메인 창 (Tkinter).

창의 뼈대(제목 띠, 탭)만 만들고, 탭 내용은 탭 클래스가 각자 만든다.
    WordTab   (word_tab.py)   단어장
    QuizTab   (quiz_tab.py)   퀴즈
    RecordTab (record_tab.py) 학습 기록
세 탭은 모두 BaseTab(base_tab.py)을 상속한다.

실행은 프로젝트 폴더에서  python main.py
"""

import os
import tkinter as tk
from tkinter import ttk

from vocaquiz import file_io
from vocaquiz.quiz_tab import QuizTab
from vocaquiz.record_tab import RecordTab
from vocaquiz.style import setup_style
from vocaquiz.theme import CREAM, FONT, NAVY, ORANGE, WHITE
from vocaquiz.word_tab import WordTab

ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         'assets', 'icon.png')


class VocaApp(tk.Tk):
    """VocaQuiz 메인 창."""

    def __init__(self):
        super().__init__()
        self.title('VocaQuiz - 영어 단어장 퀴즈')
        self._set_size()
        self._set_icon()
        self.configure(bg=CREAM)
        self.option_add('*Font', (FONT, 11))
        setup_style(self, self.px)

        self._build_header()
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=16, pady=(12, 16))

        # 탭 클래스들은 모두 BaseTab의 자식이라 만드는 방법이 같다
        self.word_tab = WordTab(notebook, self)
        self.quiz_tab = QuizTab(notebook, self)
        self.record_tab = RecordTab(notebook, self)
        self.tabs = [self.word_tab, self.quiz_tab, self.record_tab]

        self.refresh_all()

    # ---------- 창 설정 ----------

    def px(self, size):
        """100% 배율 기준 픽셀 크기를 현재 화면 배율에 맞게 바꾼다."""
        return int(size * self.scale)

    def _set_size(self):
        """화면 배율(100%, 125%, 150% …)에 맞춰 창 크기를 정한다.

        글씨는 배율에 맞춰 커지지만 픽셀로 정한 크기는 그대로라서,
        직접 곱해 주지 않으면 창이 작아져 아래쪽이 잘린다.
        """
        self.scale = max(1.0, self.winfo_fpixels('1i') / 96)
        width = min(self.px(780), self.winfo_screenwidth() - 40)
        height = min(self.px(660), self.winfo_screenheight() - 80)
        self.geometry(f'{width}x{height}')
        self.minsize(min(self.px(720), width), min(self.px(600), height))

    def _set_icon(self):
        """창 왼쪽 위와 작업 표시줄에 보일 아이콘을 정한다."""
        try:
            self.icon = tk.PhotoImage(file=ICON_PATH)  # 지워지지 않게 보관
            self.iconphoto(False, self.icon)
        except tk.TclError:
            pass  # 아이콘 파일이 없어도 프로그램은 실행된다

    def _build_header(self):
        """창 맨 위의 남색 제목 띠를 만든다."""
        header = tk.Frame(self, bg=NAVY, height=self.px(64))
        header.pack(fill='x')
        tk.Label(header, text='VocaQuiz', bg=NAVY, fg=WHITE,
                 font=(FONT, 20, 'bold')).pack(side='left', padx=(20, 8),
                                               pady=12)
        tk.Label(header, text='영어 단어장 퀴즈', bg=NAVY, fg=ORANGE,
                 font=(FONT, 11, 'bold')).pack(side='left', pady=(10, 0))
        self.header_stats = tk.Label(header, text='', bg=NAVY, fg='#BFC8D8',
                                     font=(FONT, 10))
        self.header_stats.pack(side='right', padx=20)

    # ---------- 화면 갱신 ----------

    def refresh_header(self):
        """제목 띠 오른쪽의 요약 정보를 갱신한다."""
        categories = file_io.list_categories()
        total = len(file_io.load_all_categories())
        wrong = len(file_io.load_words(file_io.WRONG_PATH, notify=False))
        self.header_stats.config(
            text=f'단어장 {len(categories)}개  ·  단어 {total}개  ·  '
                 f'오답 {wrong}개')

    def refresh_all(self):
        """모든 탭과 제목 띠를 다시 그린다.

        탭마다 refresh()가 다르게 오버라이딩되어 있어서,
        같은 명령으로 각 탭이 자기 방식대로 갱신된다. (다형성)
        """
        for tab in self.tabs:
            tab.refresh()
        self.refresh_header()


def run():
    """GUI 프로그램을 실행한다."""
    try:
        # 윈도우 화면 배율(125%, 150% 등)에서 글씨가 흐려지지 않게 한다
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (ImportError, AttributeError, OSError):
        pass  # 윈도우가 아니거나 지원하지 않으면 그냥 넘어간다
    app = VocaApp()
    app.mainloop()
