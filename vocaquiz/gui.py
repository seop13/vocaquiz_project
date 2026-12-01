"""VocaQuiz GUI (Tkinter).

화면 코드를 이 파일 하나에 모았다. 클래스 구성은 다음과 같다.
    VocaApp(tk.Tk)        메인 창: 제목 띠와 탭 3개
    BaseTab(ttk.Frame)    모든 탭의 부모 클래스
     ├─ WordTab           [단어장] 단어장 선택·만들기·삭제, 단어 추가·삭제·검색
     ├─ QuizTab           [퀴즈] 시작 → 문제 → 결과 화면
     └─ RecordTab         [학습 기록] 요약 카드와 점수 표

기능(파일 저장, 단어 관리, 퀴즈, 입력 검증)은 다른 모듈을 불러서 쓴다.
실행은 프로젝트 폴더에서  python main.py
"""

import os
import time
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from vocaquiz import file_io, quiz, validator, word_manager

# ================= 색과 글꼴 (발표 PPT와 같은 색 조합) =================

FONT = '맑은 고딕'
NAVY = '#1F2A44'        # 진한 남색: 제목, 머리글
CREAM = '#F7F5EF'       # 연한 크림색: 창 배경
WHITE = '#FFFFFF'       # 카드 배경
STRIPE = '#F3F0E8'      # 표 줄무늬
LINE = '#E2DED3'        # 테두리
GRAY = '#6A7179'        # 보조 글씨
BLUE = '#2F5FBF'        # 주요 버튼, 정답
BLUE_DARK = '#244C99'
ORANGE = '#F2A65A'      # 강조
ORANGE_DARK = '#B85A16'
RED = '#C0392B'         # 오답, 삭제

ICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         'assets', 'icon.png')
MODE_NAMES = {quiz.EN_TO_KO: '영어→뜻', quiz.KO_TO_EN: '뜻→영어'}
ALL_CATEGORY = '전체'   # 퀴즈에서 '모든 단어장'을 뜻하므로 단어장 이름으로 못 쓴다


def setup_style(root, px):
    """ttk 위젯들의 색과 글꼴을 한 곳에서 정한다.

    px는 화면 배율에 맞춰 픽셀 크기를 바꿔 주는 함수다.
    """
    style = ttk.Style(root)
    style.theme_use('clam')

    # 기본 배경·글씨
    style.configure('.', background=CREAM, foreground=NAVY,
                    font=(FONT, 11), bordercolor=LINE)
    style.configure('TFrame', background=CREAM)
    style.configure('Card.TFrame', background=WHITE)
    style.configure('Box.TFrame', background=WHITE, borderwidth=1,
                    relief='solid', bordercolor=LINE, lightcolor=LINE,
                    darkcolor=LINE)
    style.configure('TLabel', background=CREAM, foreground=NAVY)
    style.configure('Sub.TLabel', foreground=GRAY, font=(FONT, 10))
    style.configure('CardSub.TLabel', background=WHITE, foreground=GRAY,
                    font=(FONT, 10))
    style.configure('Title.TLabel', font=(FONT, 13, 'bold'))
    style.configure('Card.TRadiobutton', background=WHITE)
    style.map('Card.TRadiobutton', background=[('active', WHITE)])

    # 탭
    style.configure('TNotebook', background=CREAM, borderwidth=0)
    style.configure('TNotebook.Tab', font=(FONT, 11, 'bold'),
                    padding=(22, 8), background=LINE, foreground=GRAY,
                    borderwidth=0)
    style.map('TNotebook.Tab', background=[('selected', WHITE)],
              foreground=[('selected', NAVY)])

    # 버튼: 기본(흰색) / 강조(파랑) / 위험(빨강 글씨)
    style.configure('TButton', padding=(14, 6), background=WHITE,
                    foreground=NAVY, borderwidth=1, focusthickness=0)
    style.map('TButton', background=[('active', STRIPE)])
    style.configure('Accent.TButton', background=BLUE, foreground=WHITE,
                    bordercolor=BLUE, font=(FONT, 11, 'bold'))
    style.map('Accent.TButton',
              background=[('disabled', LINE), ('active', BLUE_DARK)],
              foreground=[('disabled', GRAY)])
    style.configure('Danger.TButton', foreground=RED)

    # 입력칸
    style.configure('TEntry', padding=6, fieldbackground=WHITE)
    style.configure('TCombobox', padding=4, fieldbackground=WHITE)
    style.map('TCombobox', fieldbackground=[('readonly', WHITE)])
    style.configure('TSpinbox', padding=4, fieldbackground=WHITE)

    # 표
    style.configure('Treeview', rowheight=px(30), background=WHITE,
                    fieldbackground=WHITE, borderwidth=0, font=(FONT, 11))
    style.configure('Treeview.Heading', background=NAVY, foreground=WHITE,
                    font=(FONT, 11, 'bold'), padding=6, borderwidth=0)
    style.map('Treeview.Heading', background=[('active', NAVY)])
    style.map('Treeview', background=[('selected', ORANGE)],
              foreground=[('selected', NAVY)])

    # 진행 막대
    style.configure('Quiz.Horizontal.TProgressbar', troughcolor=STRIPE,
                    background=ORANGE, bordercolor=STRIPE, thickness=10)


# ================= 메인 창 =================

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
            self.iconphoto(True, self.icon)
        except tk.TclError:
            # 아이콘 파일이 없어도 프로그램은 실행되지만, 원인은 알려 준다
            print(f'[알림] 아이콘 파일을 찾을 수 없습니다: {ICON_PATH}')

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


# ================= 탭의 부모 클래스 =================

class BaseTab(ttk.Frame):
    """탭 하나. notebook에 스스로 붙고, 화면을 만든다.

    자식 클래스는 build()와 refresh()만 자기 탭에 맞게 오버라이딩한다.
    """

    title = '탭'    # 자식 클래스에서 탭 이름을 바꾼다 (클래스 속성)

    def __init__(self, notebook, app):
        super().__init__(notebook, padding=16)
        self.app = app                       # 메인 창 (VocaApp)
        notebook.add(self, text=self.title)
        self.build()

    def build(self):
        """탭의 위젯들을 만든다. 자식 클래스에서 반드시 오버라이딩한다."""
        raise NotImplementedError

    def refresh(self):
        """파일이 바뀌었을 때 화면을 다시 채운다. 필요한 탭만 오버라이딩한다."""

    # ---------- 자식 클래스가 같이 쓰는 도우미 메서드 ----------

    def card(self, parent=None, padding=16):
        """얇은 테두리가 있는 흰색 카드."""
        return ttk.Frame(parent or self, style='Box.TFrame',
                         padding=self.app.px(padding))

    @staticmethod
    def button(parent, text, command, kind='default'):
        """버튼. kind는 'default', 'primary'(파랑), 'danger'(빨강 글씨)."""
        styles = {'default': 'TButton', 'primary': 'Accent.TButton',
                  'danger': 'Danger.TButton'}
        return ttk.Button(parent, text=text, command=command,
                          style=styles[kind], cursor='hand2')

    @staticmethod
    def sub_label(parent, text):
        """카드 안의 작은 회색 설명 글씨."""
        return ttk.Label(parent, text=text, style='CardSub.TLabel')

    @staticmethod
    def table(parent, columns):
        """스크롤바가 달린 줄무늬 표를 만든다.

        columns: [(열 이름, 머리글, 너비, 정렬), ...]
        """
        tree = ttk.Treeview(parent, columns=[c[0] for c in columns],
                            show='headings', height=6)
        for name, heading, width, anchor in columns:
            tree.heading(name, text=heading, anchor=anchor)
            tree.column(name, width=width, anchor=anchor)
        tree.tag_configure('odd', background=STRIPE)
        scroll = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        return tree

    @staticmethod
    def fill_table(tree, rows, ids=None):
        """표를 비우고 rows로 다시 채운다. (한 줄씩 줄무늬)"""
        tree.delete(*tree.get_children())
        for i, values in enumerate(rows):
            iid = ids[i] if ids else None
            tree.insert('', 'end', iid=iid, values=values,
                        tags=('odd' if i % 2 else 'even',))


# ================= [단어장] 탭 =================

class WordTab(BaseTab):
    """단어장 탭: 단어장 선택·만들기·삭제, 단어 추가·삭제·검색."""

    title = '단어장'

    def __init__(self, notebook, app):
        file_io.prepare_wordbooks()
        self.category = file_io.list_categories()[0]   # 지금 보고 있는 단어장
        self.words = file_io.load_category(self.category)
        super().__init__(notebook, app)

    def build(self):
        """단어장 선택줄, 단어 표, 입력 카드를 만든다."""
        top = ttk.Frame(self)
        top.pack(fill='x', pady=(0, 10))
        ttk.Label(top, text='단어장', style='Title.TLabel').pack(side='left')
        self.category_var = tk.StringVar(value=self.category)
        self.category_box = ttk.Combobox(top, textvariable=self.category_var,
                                         state='readonly', width=14,
                                         font=(FONT, 11))
        self.category_box.pack(side='left', padx=8)
        self.category_box.bind('<<ComboboxSelected>>',
                               lambda event: self.change_category())
        self.button(top, '+ 새 단어장', self.new_category).pack(side='left')
        self.button(top, '단어장 삭제', self.remove_category,
                    kind='danger').pack(side='left', padx=6)
        self.count_label = ttk.Label(top, text='', style='Sub.TLabel')
        self.count_label.pack(side='right')

        # 입력 카드를 먼저 아래쪽에 고정해서, 창이 작아도 항상 보이게 한다
        form = self.card(padding=14)
        form.pack(side='bottom', fill='x', pady=(12, 0))
        self._build_form(form)

        table_card = self.card(padding=4)
        table_card.pack(fill='both', expand=True)
        self.tree = self.table(table_card, [('eng', '영어', 240, 'w'),
                                            ('kor', '뜻', 380, 'w')])
        self.tree.bind('<<TreeviewSelect>>', self.on_select_word)

    def _build_form(self, form):
        """영어·뜻 입력칸과 버튼."""
        self.sub_label(form, '영어').grid(row=0, column=0, sticky='w')
        self.sub_label(form, '뜻 (여러 개면 쉼표로 구분)').grid(
            row=0, column=1, sticky='w', padx=(10, 0))
        self.eng_entry = ttk.Entry(form, width=22, font=(FONT, 11))
        self.kor_entry = ttk.Entry(form, width=32, font=(FONT, 11))
        self.eng_entry.grid(row=1, column=0, sticky='we', pady=(4, 10))
        self.kor_entry.grid(row=1, column=1, sticky='we', padx=(10, 0),
                            pady=(4, 10))
        self.kor_entry.bind('<Return>', lambda event: self.add_word())
        form.columnconfigure(1, weight=1)

        buttons = ttk.Frame(form, style='Card.TFrame')
        buttons.grid(row=2, column=0, columnspan=2, sticky='we')
        self.button(buttons, '추가', self.add_word,
                    kind='primary').pack(side='left')
        self.button(buttons, '검색', self.search_word).pack(side='left',
                                                          padx=6)
        self.button(buttons, '삭제', self.delete_word,
                    kind='danger').pack(side='left')
        self.button(buttons, '입력칸 비우기',
                    self.clear_entries).pack(side='right')

    def refresh(self):
        """단어장 목록과 단어 표를 다시 채운다. (부모 메서드 오버라이딩)"""
        self.category_box['values'] = file_io.list_categories()
        self.category_var.set(self.category)
        self.refresh_table()

    def refresh_table(self):
        """표를 현재 단어장의 단어로 다시 채운다."""
        rows = word_manager.get_sorted_words(self.words)
        self.fill_table(self.tree, rows, ids=[eng for eng, _ in rows])
        self.count_label.config(text=f'단어 {len(self.words)}개')

    # ---------- 단어장(카테고리) ----------

    def open_category(self, name):
        """name 단어장을 불러오고 모든 탭을 갱신한다."""
        self.category = name
        self.words = file_io.load_category(name)
        self.clear_entries()
        self.app.refresh_all()

    def change_category(self):
        """선택 상자에서 고른 단어장을 불러온다."""
        self.open_category(self.category_var.get())

    def new_category(self):
        """새 단어장 이름을 입력받아 만든다."""
        name = simpledialog.askstring('새 단어장', '단어장 이름 (예: 과일, 동물)',
                                      parent=self)
        if name is None:
            return
        name = name.strip()
        if name == ALL_CATEGORY or not validator.is_valid_category(name):
            messagebox.showwarning('입력 확인',
                                   '단어장 이름은 한글·영어·숫자로 1~20자까지 가능합니다.')
            return
        if not file_io.create_category(name):
            messagebox.showinfo('알림', '이미 있는 단어장입니다.')
            return
        self.open_category(name)

    def remove_category(self):
        """지금 보고 있는 단어장을 삭제한다."""
        message = (f"'{self.category}' 단어장과 단어 {len(self.words)}개를 "
                   '삭제할까요?')
        if not messagebox.askyesno('단어장 삭제', message):
            return
        file_io.delete_category(self.category)
        file_io.prepare_wordbooks()  # 하나도 없으면 '기본'을 다시 만든다
        self.open_category(file_io.list_categories()[0])

    # ---------- 단어 ----------

    def on_select_word(self, event=None):
        """표에서 단어를 클릭하면 입력칸에 채워 준다."""
        selected = self.tree.selection()
        if not selected:
            return
        eng, kor = self.tree.item(selected[0], 'values')
        self.clear_entries()
        self.eng_entry.insert(0, eng)
        self.kor_entry.insert(0, kor)

    def clear_entries(self):
        """영어·뜻 입력칸을 비운다."""
        self.eng_entry.delete(0, 'end')
        self.kor_entry.delete(0, 'end')
        self.eng_entry.focus()

    def _save(self):
        """현재 단어장을 저장하고 표와 제목 띠를 갱신한다."""
        file_io.save_category(self.category, self.words)
        self.refresh_table()
        self.app.refresh_header()

    def add_word(self):
        """입력칸의 단어를 검사한 뒤 추가하고 저장한다."""
        eng = self.eng_entry.get()
        kor = self.kor_entry.get()
        ok, message = validator.check_word_input(eng, kor)
        if not ok:
            messagebox.showwarning('입력 확인', message)
            return
        if not word_manager.add_word(self.words, eng, kor):
            messagebox.showinfo('알림', '이미 있는 단어입니다.')
            return
        self._save()
        self.clear_entries()
        self.select(eng)

    def delete_word(self):
        """입력칸(또는 표에서 선택한) 단어를 삭제하고 저장한다."""
        eng = self.eng_entry.get().strip()
        if not eng:
            messagebox.showwarning('입력 확인', '삭제할 단어를 입력하거나 선택하세요.')
            return
        if not messagebox.askyesno('삭제 확인', f"'{eng}' 단어를 삭제할까요?"):
            return
        if word_manager.delete_word(self.words, eng):
            self._save()
            self.clear_entries()
        else:
            messagebox.showinfo('알림', '없는 단어입니다.')

    def search_word(self):
        """입력한 영어 단어를 찾아 표에서 선택해 보여준다."""
        eng = self.eng_entry.get().strip()
        if not eng:
            messagebox.showwarning('입력 확인', '검색할 영어 단어를 입력하세요.')
            return
        if word_manager.search_word(self.words, eng) is None:
            messagebox.showinfo('검색 결과', '없는 단어입니다.')
            return
        self.select(eng)

    def select(self, eng):
        """표에서 eng 단어 줄을 선택하고 보이는 위치로 옮긴다."""
        eng = eng.strip().lower()
        self.tree.selection_set(eng)
        self.tree.see(eng)


# ================= [퀴즈] 탭 =================

class QuizTab(BaseTab):
    """퀴즈 탭: 카드 하나 안에서 화면 3개를 바꿔 가며 보여준다.

    시작 화면 → (퀴즈 시작) → 문제 화면 → (마지막 문제) → 결과 화면
    """

    title = '퀴즈'

    def __init__(self, notebook, app):
        self.session = None          # 지금 푸는 퀴즈 (quiz.QuizSession)
        self.last_category = None    # 단어장 탭에서 마지막으로 본 단어장
        super().__init__(notebook, app)

    def build(self):
        """퀴즈 카드와 그 안의 시작·문제·결과 화면을 만든다."""
        board = self.card(padding=20)
        board.pack(fill='both', expand=True)

        self.start_view = ttk.Frame(board, style='Card.TFrame')
        self.play_view = ttk.Frame(board, style='Card.TFrame')
        self.result_view = ttk.Frame(board, style='Card.TFrame')
        self._build_start_view(self.start_view)
        self._build_play_view(self.play_view)
        self._build_result_view(self.result_view)
        self.show_view(self.start_view)

    def show_view(self, view):
        """퀴즈 카드 안에서 view 화면 하나만 보이게 한다."""
        for frame in (self.start_view, self.play_view, self.result_view):
            frame.pack_forget()
        view.pack(expand=True)

    def _build_start_view(self, view):
        """시작 화면: 퀴즈 설정과 시작 버튼."""
        tk.Label(view, text='퀴즈 설정', bg=WHITE, fg=NAVY,
                 font=(FONT, 20, 'bold')).pack()
        self.sub_label(view, '단어장과 모드를 고르고 퀴즈를 시작하세요').pack(
            pady=(4, 20))

        form = ttk.Frame(view, style='Card.TFrame')
        form.pack()
        for row, text in enumerate(['출제 단어장', '모드', '문제 수']):
            self.sub_label(form, text).grid(row=row, column=0, sticky='e',
                                            padx=(0, 12), pady=6)

        self.scope_var = tk.StringVar()
        self.scope_box = ttk.Combobox(form, textvariable=self.scope_var,
                                      state='readonly', width=16,
                                      font=(FONT, 11))
        self.scope_box.grid(row=0, column=1, columnspan=2, sticky='w')

        self.mode_var = tk.StringVar(value=quiz.EN_TO_KO)
        for col, mode in enumerate([quiz.EN_TO_KO, quiz.KO_TO_EN], start=1):
            ttk.Radiobutton(form, text=MODE_NAMES[mode].replace('→', ' → '),
                            value=mode, variable=self.mode_var,
                            style='Card.TRadiobutton').grid(
                row=1, column=col, sticky='w', padx=(0, 12))

        self.count_var = tk.StringVar(value='10')
        ttk.Spinbox(form, from_=1, to=99, width=5, font=(FONT, 11),
                    textvariable=self.count_var).grid(row=2, column=1,
                                                      sticky='w')

        buttons = ttk.Frame(view, style='Card.TFrame')
        buttons.pack(pady=(26, 0))
        self.button(buttons, '퀴즈 시작', self.start_quiz,
                    kind='primary').pack(side='left')
        self.button(buttons, '오답노트 풀기',
                    self.start_wrong_quiz).pack(side='left', padx=(10, 0))
        self.wrong_count_label = self.sub_label(view, '')
        self.wrong_count_label.pack(pady=(10, 0))

    def _build_play_view(self, view):
        """문제 화면: 진행 막대, 문제, 답 입력칸."""
        self.progress_label = self.sub_label(view, '')
        self.progress_label.pack()
        self.progress = ttk.Progressbar(view, length=self.app.px(420),
                                        maximum=1,
                                        style='Quiz.Horizontal.TProgressbar')
        self.progress.pack(pady=(8, 0))

        self.question_label = tk.Label(view, text='', bg=WHITE, fg=NAVY,
                                       font=(FONT, 34, 'bold'))
        self.question_label.pack(pady=(18, 14))

        answer_row = ttk.Frame(view, style='Card.TFrame')
        answer_row.pack()
        self.answer_entry = ttk.Entry(answer_row, width=26, font=(FONT, 15),
                                      justify='center')
        self.answer_entry.pack(side='left', ipady=4)
        self.answer_entry.bind('<Return>', lambda event: self.submit_answer())
        self.button(answer_row, '제출', self.submit_answer,
                    kind='primary').pack(side='left', padx=(8, 0))

        self.feedback_label = tk.Label(view, text='', bg=WHITE,
                                       font=(FONT, 13, 'bold'))
        self.feedback_label.pack(pady=(16, 0))
        self.score_label = self.sub_label(view, '')
        self.score_label.pack(pady=(4, 0))
        self.button(view, '그만두기', self.quit_quiz).pack(pady=(20, 0))

    def _build_result_view(self, view):
        """결과 화면: 점수와 다음 행동 버튼."""
        self.result_title = self.sub_label(view, '')
        self.result_title.pack()
        self.result_score = tk.Label(view, text='', bg=WHITE,
                                     font=(FONT, 44, 'bold'))
        self.result_score.pack(pady=(6, 0))
        self.result_detail = tk.Label(view, text='', bg=WHITE, fg=NAVY,
                                      font=(FONT, 12))
        self.result_detail.pack(pady=(4, 0))
        self.result_last = tk.Label(view, text='', bg=WHITE, font=(FONT, 11))
        self.result_last.pack(pady=(14, 0))

        buttons = ttk.Frame(view, style='Card.TFrame')
        buttons.pack(pady=(24, 0))
        self.button(buttons, '다시 풀기', self.retry_quiz,
                    kind='primary').pack(side='left')
        self.button(buttons, '오답노트 풀기',
                    self.start_wrong_quiz).pack(side='left', padx=10)
        self.button(buttons, '처음으로', self.go_start).pack(side='left')

    def refresh(self):
        """출제 단어장 목록과 오답노트 개수를 다시 채운다. (오버라이딩)

        단어장 탭에서 다른 단어장을 열었으면 출제 단어장도 그걸로 맞춘다.
        """
        names = file_io.list_categories()
        self.scope_box['values'] = [ALL_CATEGORY] + names
        current = self.app.word_tab.category
        if current != self.last_category or self.scope_var.get() not in (
                [ALL_CATEGORY] + names):
            self.scope_var.set(current)
            self.last_category = current
        wrong = file_io.load_words(file_io.WRONG_PATH, notify=False)
        self.wrong_count_label.config(text=f'오답노트에 단어 {len(wrong)}개')

    # ---------- 퀴즈 시작·종료 ----------

    def go_start(self):
        """시작 화면으로 돌아간다."""
        self.refresh()
        self.show_view(self.start_view)

    def start_quiz(self):
        """고른 단어장(또는 전체)으로 퀴즈를 시작한다."""
        if not validator.is_valid_count(self.count_var.get()):
            messagebox.showwarning('입력 확인', '문제 수는 1~99 사이 숫자로 입력하세요.')
            return
        scope = self.scope_var.get()
        if scope == ALL_CATEGORY:
            words = file_io.load_all_categories()
        else:
            words = file_io.load_category(scope)
        self._begin(words, int(self.count_var.get()), scope, is_wrong=False)

    def start_wrong_quiz(self):
        """오답노트의 단어를 모두 출제한다."""
        wrong = file_io.load_words(file_io.WRONG_PATH, notify=False)
        if not wrong:
            messagebox.showinfo('오답노트', '오답노트가 비어 있습니다. 👍')
            return
        self._begin(wrong, len(wrong), '오답노트', is_wrong=True)

    def retry_quiz(self):
        """방금 푼 것과 같은 종류의 퀴즈를 다시 시작한다."""
        if self.session and self.session.is_wrong:
            self.start_wrong_quiz()
        else:
            self.start_quiz()

    def quit_quiz(self):
        """푸는 중인 퀴즈를 기록 없이 끝내고 시작 화면으로 돌아간다."""
        if messagebox.askyesno('그만두기', '퀴즈를 그만둘까요?\n(점수는 기록되지 않아요)'):
            self.session = None
            self.go_start()

    def _begin(self, words, n, title, is_wrong):
        """새 QuizSession을 만들고 문제 화면으로 바꾼다."""
        try:
            self.session = quiz.QuizSession(words, n, self.mode_var.get(),
                                            title, is_wrong)
        except ValueError as e:
            messagebox.showwarning('퀴즈', f'{e}\n단어장에 단어를 먼저 추가하세요.')
            return
        self.progress.config(maximum=len(self.session), value=0)
        self.feedback_label.config(text='')
        self.show_view(self.play_view)
        self.show_question()

    def _quiz_name(self):
        """기록과 화면에 쓸 퀴즈 이름. 예) 과일 · 영어→뜻"""
        return f'{self.session.title} · {MODE_NAMES[self.session.mode]}'

    # ---------- 문제 풀기 ----------

    def show_question(self):
        """현재 문제를 화면에 보여준다."""
        s = self.session
        self.progress_label.config(
            text=f'{self._quiz_name()}   Q. {s.index + 1} / {len(s)}')
        self.progress.config(value=s.index)
        self.question_label.config(text=s.current_question())
        self.answer_entry.delete(0, 'end')
        self.answer_entry.focus()
        correct, solved = s.score()
        self.score_label.config(
            text=f'현재 점수 {correct} / {solved}   ·   Enter 키로 제출')

    def submit_answer(self):
        """답을 채점하고 다음 문제로 넘어간다."""
        if self.session is None or self.session.is_finished():
            return
        result = self.session.submit(self.answer_entry.get())

        if result['correct']:
            self.feedback_label.config(
                text=f"⭕  {result['question']}  정답!", fg=BLUE)
        else:
            self.feedback_label.config(
                text=f"❌  {result['question']}  오답   정답: {result['answer']}",
                fg=RED)

        if self.session.is_finished():
            self.finish_quiz()
        else:
            self.show_question()

    def finish_quiz(self):
        """점수를 기록하고 오답노트를 갱신한 뒤 결과 화면을 보여준다."""
        s = self.session
        correct, total = s.score()
        date = time.strftime('%Y-%m-%d %H:%M')
        file_io.append_record(date, self._quiz_name(), correct, total)

        new_wrong = s.wrong_words()
        if s.is_wrong:
            # 오답노트 퀴즈: 맞힌 단어는 빼고 틀린 단어만 남긴다
            file_io.save_words(new_wrong, file_io.WRONG_PATH)
            extra = f'남은 오답 {len(new_wrong)}개'
        else:
            # 일반 퀴즈: 틀린 단어를 오답노트에 추가한다
            wrong = file_io.load_words(file_io.WRONG_PATH, notify=False)
            wrong.update(new_wrong)
            file_io.save_words(wrong, file_io.WRONG_PATH)
            extra = f'오답노트에 {len(new_wrong)}개 저장'

        rate = correct / total * 100
        self.result_title.config(text=f'{self._quiz_name()}   퀴즈 결과')
        self.result_score.config(text=f'{correct} / {total}',
                                 fg=BLUE if rate >= 70 else ORANGE_DARK)
        self.result_detail.config(text=f'정답률 {rate:.0f}%   ·   {extra}')
        self.result_last.config(text='마지막 문제  ' + self.feedback_label['text'],
                                fg=self.feedback_label['fg'])
        self.show_view(self.result_view)
        self.app.refresh_all()   # 학습 기록 탭, 제목 띠도 함께 갱신


# ================= [학습 기록] 탭 =================

class RecordTab(BaseTab):
    """학습 기록 탭: 요약 카드와 날짜별 점수 표."""

    title = '학습 기록'

    def build(self):
        """요약 카드(푼 횟수·평균·최고)와 기록 표를 만든다."""
        summary = self.card(padding=14)
        summary.pack(fill='x', pady=(0, 12))
        self.summary_labels = []
        for text in ('푼 횟수', '평균 정답률', '최고 점수'):
            box = ttk.Frame(summary, style='Card.TFrame')
            box.pack(side='left', expand=True)
            self.sub_label(box, text).pack()
            value = tk.Label(box, text='-', bg=WHITE, fg=NAVY,
                             font=(FONT, 18, 'bold'))
            value.pack()
            self.summary_labels.append(value)

        table_card = self.card(padding=4)
        table_card.pack(fill='both', expand=True)
        self.tree = self.table(table_card, [
            ('date', '날짜', 150, 'center'), ('kind', '퀴즈', 260, 'center'),
            ('score', '점수', 90, 'center'), ('rate', '정답률', 90, 'center')])

    def refresh(self):
        """기록 파일을 다시 읽어 요약 카드와 표를 채운다. (최신순)"""
        records = file_io.load_records()
        if not records:
            for label in self.summary_labels:
                label.config(text='-')
            self.fill_table(self.tree, [])
            return

        rates = [c / t * 100 for _, _, c, t in records if t]
        best = max(records, key=lambda r: r[2] / r[3] if r[3] else 0)
        self.summary_labels[0].config(text=f'{len(records)}회')
        self.summary_labels[1].config(text=f'{sum(rates) / len(rates):.0f}%')
        self.summary_labels[2].config(text=f'{best[2]} / {best[3]}')

        rows = []
        for date, kind, correct, total in reversed(records):
            rate = correct / total * 100 if total else 0
            rows.append((date, kind, f'{correct} / {total}', f'{rate:.0f}%'))
        self.fill_table(self.tree, rows)


# ================= 실행 =================

def run():
    """GUI 프로그램을 실행한다."""
    try:
        import ctypes
        # 윈도우 화면 배율(125%, 150% 등)에서 글씨가 흐려지지 않게 한다
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        # 작업 표시줄에 파이썬 아이콘 대신 VocaQuiz 아이콘이 보이게 한다
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            'jj.vocaquiz.app')
    except (ImportError, AttributeError, OSError):
        pass  # 윈도우가 아니거나 지원하지 않으면 그냥 넘어간다
    app = VocaApp()
    app.mainloop()