"""[퀴즈] 탭: 단어장별 / 전체 퀴즈, 오답노트 퀴즈.

카드 하나 안에서 화면 3개를 바꿔 가며 보여준다.
    시작 화면 → (퀴즈 시작) → 문제 화면 → (마지막 문제) → 결과 화면
"""

import time
import tkinter as tk
from tkinter import messagebox, ttk

from vocaquiz import file_io, quiz, validator
from vocaquiz.base_tab import BaseTab
from vocaquiz.theme import BLUE, FONT, NAVY, ORANGE_DARK, RED, WHITE
from vocaquiz.word_tab import ALL_CATEGORY

MODE_NAMES = {quiz.EN_TO_KO: '영어→뜻', quiz.KO_TO_EN: '뜻→영어'}


class QuizTab(BaseTab):
    """퀴즈 탭."""

    title = '퀴즈'

    def __init__(self, notebook, app):
        self.session = None          # 지금 푸는 퀴즈 (quiz.QuizSession)
        self.last_category = None    # 단어장 탭에서 마지막으로 본 단어장
        super().__init__(notebook, app)

    # ---------- 화면 만들기 ----------

    def build(self):
        """퀴즈 카드와 그 안의 시작·문제·결과 화면을 만든다."""
        board_card = self.card(padding=20)
        board_card.pack(fill='both', expand=True)
        board = board_card.inner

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

    # ---------- 화면 갱신 (부모 메서드 오버라이딩) ----------

    def refresh(self):
        """출제 단어장 목록과 오답노트 개수를 다시 채운다.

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
