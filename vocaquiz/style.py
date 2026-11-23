"""ttk 위젯들의 색과 글꼴 설정."""

from tkinter import ttk

from vocaquiz.theme import (CREAM, FONT, GRAY, LINE, NAVY, ORANGE, STRIPE,
                            WHITE)


def setup_style(root, px):
    """root 창의 ttk 스타일을 한 곳에서 정한다.

    px는 화면 배율에 맞춰 픽셀 크기를 바꿔 주는 함수다.
    """
    style = ttk.Style(root)
    style.theme_use('clam')

    # 기본 배경·글씨
    style.configure('.', background=CREAM, foreground=NAVY,
                    font=(FONT, 11), bordercolor=LINE)
    style.configure('TFrame', background=CREAM)
    style.configure('Card.TFrame', background=WHITE)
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
