"""퀴즈 출제·채점·오답 추출 모듈.

함수 (문제 하나 단위의 기능)
    1. make_quiz()    : 단어장에서 문제를 랜덤으로 뽑는다
    2. check_answer() : 문제 하나의 정답 여부를 확인한다
    3. make_result()  : 문제·정답·내 답·정답 여부를 결과 하나로 묶는다
    4. get_score() / get_wrong_words() : 점수 계산, 오답만 골라내기

클래스 (퀴즈 한 판의 진행 상태)
    QuizSession : 위 함수들을 이용해 출제 → 답 제출 → 채점을 진행한다
                  (비공개 속성, 매직 메서드, property 사용)
"""

import random

EN_TO_KO = 'en2ko'  # 영어를 보고 뜻 맞히기
KO_TO_EN = 'ko2en'  # 뜻을 보고 영어 맞히기


def make_quiz(words, n=10, mode=EN_TO_KO):
    """단어장에서 문제를 n개 랜덤으로 뽑아 [(영어, 뜻), ...]로 돌려준다.

    단어 수가 n보다 적으면 있는 단어를 모두 출제한다.
    단어장이 비어 있으면 ValueError를 일으킨다.
    """
    if not words:
        raise ValueError('단어장에 단어가 없습니다.')
    if mode not in (EN_TO_KO, KO_TO_EN):
        raise ValueError(f'알 수 없는 모드입니다: {mode}')

    count = min(n, len(words))
    return random.sample(list(words.items()), count)


def get_question(item, mode=EN_TO_KO):
    """(영어, 뜻) 한 쌍에서 화면에 보여줄 문제를 돌려준다."""
    eng, kor = item
    return eng if mode == EN_TO_KO else kor


def check_answer(item, user_answer, mode=EN_TO_KO):
    """사용자의 답이 맞으면 True, 틀리면 False를 돌려준다.

    - 앞뒤 공백과 영어 대소문자는 무시한다.
    - 뜻이 '사과, 사과나무'처럼 여러 개면 그중 하나만 맞아도 정답이다.
    """
    answer = get_answer(item, mode)
    user_answer = user_answer.strip().lower()
    if not user_answer:
        return False

    corrects = [a.strip().lower() for a in answer.split(',')]
    return user_answer in corrects


def get_answer(item, mode=EN_TO_KO):
    """(영어, 뜻) 한 쌍에서 정답을 돌려준다. (문제의 반대쪽)"""
    eng, kor = item
    return kor if mode == EN_TO_KO else eng


def make_result(item, user_answer, mode=EN_TO_KO):
    """문제 하나의 결과를 딕셔너리로 묶어 돌려준다."""
    eng, kor = item
    return {
        'eng': eng,
        'kor': kor,
        'user': user_answer.strip(),
        'correct': check_answer(item, user_answer, mode),
    }


def get_score(results):
    """(맞은 개수, 전체 개수)를 돌려준다."""
    correct = len(list(filter(lambda r: r['correct'], results)))
    return correct, len(results)


def get_wrong_words(results):
    """틀린 문제만 골라 {영어: 뜻} 딕셔너리로 돌려준다. (오답노트용)"""
    wrong = filter(lambda r: not r['correct'], results)
    return {r['eng']: r['kor'] for r in wrong}


class QuizSession:
    """퀴즈 한 판의 진행 상태를 담는 클래스.

    - 진행 상태(문제·결과·현재 위치)는 비공개 속성(__)으로 숨기고,
      메서드와 property로만 읽거나 바꿀 수 있게 한다. (캡슐화)
    - 매직 메서드 __len__, __str__ 으로 len(session), print(session)을 지원한다.

    사용 예
        session = QuizSession(words, n=10, mode=EN_TO_KO, title='과일')
        while not session.is_finished():
            print(session.current_question())
            result = session.submit(input('답: '))
        print(session, session.score())
    """

    def __init__(self, words, n=10, mode=EN_TO_KO, title='', is_wrong=False):
        """문제를 뽑고 진행 상태를 처음으로 맞춘다.

        단어장이 비어 있으면 make_quiz()가 ValueError를 일으킨다.
        """
        # 퀴즈 설정: 밖에서 읽기만 하는 공개 속성
        self.mode = mode            # EN_TO_KO 또는 KO_TO_EN
        self.title = title          # 기록용 이름 (예: 과일)
        self.is_wrong = is_wrong    # 오답노트 퀴즈인지

        # 진행 상태: 클래스 안에서만 바꿀 수 있는 비공개 속성
        self.__items = make_quiz(words, n, mode)  # [(영어, 뜻), ...]
        self.__results = []                       # 채점 결과
        self.__index = 0                          # 지금까지 푼 문제 수

    # ---------- 매직 메서드 ----------

    def __len__(self):
        """len(session) → 전체 문제 수."""
        return len(self.__items)

    def __str__(self):
        """print(session) → '과일 퀴즈 (3/10)'."""
        return f'{self.title} 퀴즈 ({self.__index}/{len(self)})'

    # ---------- 읽기 전용 속성 ----------

    @property
    def total(self):
        """전체 문제 수."""
        return len(self)

    @property
    def index(self):
        """지금까지 푼 문제 수. (밖에서 바꿀 수 없다)"""
        return self.__index

    # ---------- 진행 ----------

    def is_finished(self):
        """모든 문제를 풀었으면 True."""
        return self.__index >= len(self)

    def current_item(self):
        """지금 풀 문제의 (영어, 뜻) 한 쌍."""
        return self.__items[self.__index]

    def current_question(self):
        """지금 화면에 보여줄 문제."""
        return get_question(self.current_item(), self.mode)

    def submit(self, user_answer):
        """답을 채점해 결과를 저장하고 다음 문제로 넘어간다.

        돌려주는 결과에는 문제와 정답도 함께 담아 화면 표시에 쓴다.
        """
        if self.is_finished():
            raise IndexError('이미 모든 문제를 풀었습니다.')
        item = self.current_item()
        result = make_result(item, user_answer, self.mode)
        result['question'] = get_question(item, self.mode)
        result['answer'] = get_answer(item, self.mode)
        self.__results.append(result)
        self.__index += 1
        return result

    def score(self):
        """(맞은 개수, 지금까지 푼 개수)."""
        return get_score(self.__results)

    def wrong_words(self):
        """틀린 단어를 {영어: 뜻}으로 돌려준다. (오답노트용)"""
        return get_wrong_words(self.__results)


if __name__ == '__main__':
    # 이 파일을 직접 실행했을 때만 동작하는 테스트 코드
    test_words = {'apple': '사과, 사과나무', 'book': '책', 'cat': '고양이'}

    # 1) 함수 테스트: 정해진 답으로 채점이 맞는지 확인
    print(check_answer(('apple', '사과, 사과나무'), ' 사과나무 '))   # True
    print(check_answer(('apple', '사과'), 'Apple', KO_TO_EN))       # True
    print(check_answer(('book', '책'), ''))                          # False

    # 2) 클래스 테스트: 화면 없이 퀴즈 한 판을 자동으로 진행
    session = QuizSession(test_words, n=3, title='테스트')
    while not session.is_finished():
        item = session.current_item()
        answer = item[1].split(',')[0]       # 뜻 중 첫 번째로 답한다
        if item[0] == 'cat':
            answer = '강아지'                # cat만 일부러 틀림
        result = session.submit(answer)
        print(result['question'], '→', result['correct'])
    print(session, '/ 문제 수:', len(session))  # 테스트 퀴즈 (3/3) / 문제 수: 3
    print('점수:', session.score())             # (2, 3)
    print('오답노트:', session.wrong_words())   # {'cat': '고양이'}

    # 3) 비공개 속성은 밖에서 접근할 수 없다
    try:
        print(session.__results)
    except AttributeError as e:
        print('비공개 속성 접근 →', type(e).__name__)
