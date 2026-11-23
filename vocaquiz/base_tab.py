"""모든 탭의 부모 클래스.

탭(단어장·퀴즈·학습 기록)마다 반복되는 일을 여기에 모아 두고,
자식 클래스는 build()와 refresh()만 자기 탭에 맞게 오버라이딩한다.
"""

from tkinter import ttk

from vocaquiz.theme import CREAM, LINE, STRIPE, WHITE
from vocaquiz.widgets import RoundedButton, RoundedCard


class BaseTab(ttk.Frame):
    """탭 하나. notebook에 스스로 붙고, 화면을 만든다."""

    title = '탭'    # 자식 클래스에서 탭 이름을 바꾼다 (클래스 속성)

    def __init__(self, notebook, app):
        super().__init__(notebook, padding=16)
        self.app = app                       # 메인 창 (VocaApp)
        notebook.add(self, text=self.title)
        self.build()

    # ---------- 자식 클래스가 오버라이딩하는 메서드 ----------

    def build(self):
        """탭의 위젯들을 만든다. 자식 클래스에서 반드시 오버라이딩한다."""
        raise NotImplementedError

    def refresh(self):
        """파일이 바뀌었을 때 화면을 다시 채운다. 필요한 탭만 오버라이딩한다."""

    # ---------- 자식 클래스가 같이 쓰는 도우미 메서드 ----------

    def card(self, parent=None, padding=16):
        """모서리가 둥근 흰색 카드. 내용은 card.inner 에 넣는다."""
        px = self.app.px
        return RoundedCard(parent or self, radius=px(16), padding=px(padding),
                           outer=CREAM, border=LINE)

    def button(self, parent, text, command, kind='default', outer=WHITE):
        """모서리가 둥근 버튼."""
        px = self.app.px
        return RoundedButton(parent, text, command, kind=kind, outer=outer,
                             radius=px(10), padx=px(16), pady=px(7))

    @staticmethod
    def sub_label(parent, text):
        """카드 안의 작은 회색 설명 글씨."""
        return ttk.Label(parent, text=text, style='CardSub.TLabel')

    def table(self, parent, columns):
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
