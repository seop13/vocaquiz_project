"""[단어장] 탭: 단어장(카테고리) 선택·만들기·삭제, 단어 추가·삭제·검색."""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from vocaquiz import file_io, validator, word_manager
from vocaquiz.base_tab import BaseTab
from vocaquiz.theme import CREAM, FONT

ALL_CATEGORY = '전체'   # 퀴즈에서 '모든 단어장'을 뜻하므로 단어장 이름으로 못 쓴다


class WordTab(BaseTab):
    """단어장 탭."""

    title = '단어장'

    def __init__(self, notebook, app):
        file_io.prepare_wordbooks()
        self.category = file_io.list_categories()[0]   # 지금 보고 있는 단어장
        self.words = file_io.load_category(self.category)
        super().__init__(notebook, app)

    # ---------- 화면 만들기 ----------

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
        self.button(top, '+ 새 단어장', self.new_category,
                    outer=CREAM).pack(side='left')
        self.button(top, '단어장 삭제', self.remove_category, kind='danger',
                    outer=CREAM).pack(side='left', padx=6)
        self.count_label = ttk.Label(top, text='', style='Sub.TLabel')
        self.count_label.pack(side='right')

        # 입력 카드를 먼저 아래쪽에 고정해서, 창이 작아도 항상 보이게 한다
        form_card = self.card(padding=14)
        form_card.pack(side='bottom', fill='x', pady=(12, 0))
        self._build_form(form_card.inner)

        table_card = self.card(padding=8)
        table_card.pack(fill='both', expand=True)
        self.tree = self.table(table_card.inner, [('eng', '영어', 240, 'w'),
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

    # ---------- 화면 갱신 (부모 메서드 오버라이딩) ----------

    def refresh(self):
        """단어장 목록과 단어 표를 다시 채운다."""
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
