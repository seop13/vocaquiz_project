"""[학습 기록] 탭: 요약 카드와 날짜별 점수 표."""

import tkinter as tk
from tkinter import ttk

from vocaquiz import file_io
from vocaquiz.base_tab import BaseTab
from vocaquiz.theme import FONT, NAVY, WHITE


class RecordTab(BaseTab):
    """학습 기록 탭."""

    title = '학습 기록'

    def build(self):
        """요약 카드(푼 횟수·평균·최고)와 기록 표를 만든다."""
        summary_card = self.card(padding=14)
        summary_card.pack(fill='x', pady=(0, 12))
        self.summary_labels = []
        for text in ('푼 횟수', '평균 정답률', '최고 점수'):
            box = ttk.Frame(summary_card.inner, style='Card.TFrame')
            box.pack(side='left', expand=True)
            self.sub_label(box, text).pack()
            value = tk.Label(box, text='-', bg=WHITE, fg=NAVY,
                             font=(FONT, 18, 'bold'))
            value.pack()
            self.summary_labels.append(value)

        table_card = self.card(padding=8)
        table_card.pack(fill='both', expand=True)
        self.tree = self.table(table_card.inner, [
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
