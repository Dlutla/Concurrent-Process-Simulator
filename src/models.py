import time
import random
from utils import choose_word, examiner_correct_words, exam_duration, examiner_mood

class Question:
    """Вопрос – хранит текст (список слов) и счётчик верных ответов."""
    def __init__(self, text):
        self.words = text.split()
        self.correct_count = 0

    def record_correct(self):
        self.correct_count += 1

class Student:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
        self.status = "Очередь"
        self.start_time = None
        self.end_time = None

    def take_exam(self, questions, examiner_name):
        """
        Студент сдаёт экзамен (вызывается из процесса экзаменатора).
        Возвращает (passed, время_начала, время_конца, список_верных_ответов_на_вопросы).
        """
        self.start_time = time.time()
        results = []
        correct_answers_count = 0
        for q in questions:
            student_answer = choose_word(q.words, self.gender)
            examiner_correct = examiner_correct_words(q.words)
            is_correct = student_answer in examiner_correct
            if is_correct:
                correct_answers_count += 1
            results.append((q, is_correct))
        # Пауза на длительность экзамена
        duration = exam_duration(examiner_name)
        time.sleep(duration)
        self.end_time = time.time()
        decision, neutral = examiner_mood()
        if neutral:
            passed = correct_answers_count > len(questions) / 2
        else:
            passed = decision
        return passed, self.start_time, self.end_time, results

class Examiner:
    def __init__(self, name, gender):
        self.name = name
        self.gender = gender
        self.total_students = 0
        self.failed_count = 0
        self.work_time = 0.0
        self.current_student = None
        self.last_event_time = None

    def take_break(self):
        """Уходит на обед на 12–18 секунд."""
        duration = random.uniform(12, 18)
        time.sleep(duration)
        self.last_event_time = time.time()

    def conduct_exam(self, student, questions, stats_lock, shared_stats, shared_question_stats):
        """
        Проводит экзамен для студента.
        Обновляет shared_stats (словарь результатов студентов и времени)
        и shared_question_stats (счётчики верных ответов на вопросы).
        """
        self.current_student = student
        self.total_students += 1

        passed, start_t, end_t, question_results = student.take_exam(questions, self.name)
        if not passed:
            self.failed_count += 1
        self.work_time += (end_t - start_t)
        
        with stats_lock:
            shared_stats[student.name] = {
                'passed': passed,
                'start': start_t,
                'end': end_t
            }
            for q, correct in question_results:
                if correct:
                    shared_question_stats[q] = shared_question_stats.get(q, 0) + 1

        self.current_student = None
        return passed