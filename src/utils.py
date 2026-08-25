import random
import math

PHI = (1 + math.sqrt(5)) / 2

def golden_weights(words, reverse=False):
    """
    Возвращает список вероятностей для слов в вопросе по закону золотого сечения.
    reverse=True – для девочек (вероятности в обратном порядке).
    """
    n = len(words)
    probs = []
    remaining = 1.0
    for i in range(n):
        p = remaining / PHI
        probs.append(p)
        remaining -= p
    probs[-1] += remaining
    if reverse:
        probs.reverse()
    return probs

def choose_word(words, gender):
    """Выбирает слово в соответствии с полом (М – начало, Ж – конец)."""
    reverse = (gender == 'Ж')
    weights = golden_weights(words, reverse)
    return random.choices(words, weights=weights)[0]

def examiner_correct_words(words):
    """
    Формирует множество слов, которые экзаменатор считает верными.
    Начинает с одного случайного слова, затем с вероятностью 1/3 добавляет ещё,
    и так пока не остановится или не кончатся слова.
    """
    remaining = words.copy()
    if not remaining:
        return set()
    correct = {random.choice(remaining)}
    remaining.remove(list(correct)[0])
    while remaining and random.random() < 1/3:
        w = random.choice(remaining)
        correct.add(w)
        remaining.remove(w)
    return correct

def exam_duration(examiner_name):
    """Длительность экзамена (5–7 секунд) – зависит только от случайности, имя не влияет."""
    return random.uniform(5, 7)

def examiner_mood():
    """
    Возвращает (решение, нейтрально_ли)
    решение: True – сдан, False – не сдан (если настроение не нейтральное)
    нейтрально: True – нужно оценивать объективно, False – решение уже принято
    """
    r = random.random()
    if r < 1/8:
        return False, False
    elif r < 1/8 + 1/4:
        return True, False
    else:
        return None, True