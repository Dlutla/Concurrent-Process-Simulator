import multiprocessing
import time
import os
from prettytable import PrettyTable
from models import Student, Examiner, Question
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def examiner_process(examiner_name, examiner_gender, student_queue,
                     shared_stats, shared_question_stats, stats_lock,
                     questions, start_time_global):
    examiner = Examiner(examiner_name, examiner_gender)
    examiner.last_event_time = start_time_global

    while True:
        now = time.time()
        if now - examiner.last_event_time >= 30:
            with stats_lock:
                shared_stats[f"{examiner_name}_current"] = "-"
            examiner.take_break()
            with stats_lock:
                shared_stats[f"{examiner_name}_current"] = None
            examiner.last_event_time = time.time()
            continue

        try:
            student = student_queue.get(timeout=0.5)
        except:
            if student_queue.empty():
                break
            continue

        with stats_lock:
            shared_stats[f"{examiner_name}_current"] = student.name

        examiner.conduct_exam(student, questions, stats_lock, shared_stats, shared_question_stats)

        with stats_lock:
            shared_stats[f"{examiner_name}_current"] = None

        examiner.last_event_time = time.time()

    with stats_lock:
        shared_stats[f"{examiner_name}_current"] = None
        shared_stats[f"{examiner_name}_total"] = examiner.total_students
        shared_stats[f"{examiner_name}_failed"] = examiner.failed_count
        shared_stats[f"{examiner_name}_work_time"] = examiner.work_time

def display_loop(students, examiners_data, student_queue, shared_stats,
                 shared_question_stats, stats_lock, start_time):
    student_status = {s.name: "Очередь" for s in students}
    running = True
    while running:
        clear_screen()
        now = time.time()
        elapsed = now - start_time

        with stats_lock:
            for name, data in shared_stats.items():
                if isinstance(data, dict) and 'passed' in data:
                    student_status[name] = "Сдал" if data['passed'] else "Провалил"

        student_table = PrettyTable()
        student_table.field_names = ["Студент", "Статус"]
        student_table.align["Студент"] = "l"
        student_table.align["Статус"] = "l"
        def status_order(st):
            return 0 if st == "Очередь" else 1 if st == "Сдал" else 2
        sorted_students = sorted(student_status.items(), key=lambda x: status_order(x[1]))
        for name, stat in sorted_students:
            student_table.add_row([name, stat])
        print(student_table)
        print()

        examiner_table = PrettyTable()
        examiner_table.field_names = ["Экзаменатор", "Текущий студент", "Всего студентов",
                                      "Завалил", "Время работы"]
        examiner_table.align["Экзаменатор"] = "l"
        examiner_table.align["Текущий студент"] = "l"
        examiner_table.align["Всего студентов"] = "r"
        examiner_table.align["Завалил"] = "r"
        examiner_table.align["Время работы"] = "r"

        for name, _ in examiners_data:
            with stats_lock:
                current = shared_stats.get(f"{name}_current")
                if current is None or current == "-":
                    current_display = "-"
                else:
                    current_display = current
                total = shared_stats.get(f"{name}_total", 0)
                failed = shared_stats.get(f"{name}_failed", 0)
                work = shared_stats.get(f"{name}_work_time", 0.0)
            examiner_table.add_row([name, current_display, total, failed, f"{work:.2f}"])
        print(examiner_table)
        print()

        remaining = sum(1 for st in student_status.values() if st == "Очередь")
        total_students = len(students)
        print(f"Осталось в очереди: {remaining} из {total_students}")
        print(f"Время с момента начала экзамена: {elapsed:.2f}")

        if student_queue.empty() and remaining == 0:
            running = False
        else:
            time.sleep(0.5)

def final_statistics(students, examiners_data, shared_stats, shared_question_stats, start_time):
    clear_screen()
    end_time = time.time()
    total_time = end_time - start_time

    student_results = []
    for s in students:
        data = shared_stats.get(s.name)
        if data and isinstance(data, dict) and 'passed' in data:
            status = "Сдал" if data['passed'] else "Провалил"
            duration = data['end'] - data['start']
            end_t = data['end']
        else:
            status = "Провалил"
            duration = 0
            end_t = 0
        student_results.append((s.name, status, duration, end_t))

    student_table = PrettyTable()
    student_table.field_names = ["Студент", "Статус"]
    student_table.align["Студент"] = "l"
    student_table.align["Статус"] = "l"
    sorted_students = sorted(student_results, key=lambda x: 0 if x[1] == "Сдал" else 1)
    for name, status, _, _ in sorted_students:
        student_table.add_row([name, status])
    print(student_table)
    print()

    examiner_table = PrettyTable()
    examiner_table.field_names = ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"]
    examiner_table.align["Экзаменатор"] = "l"
    examiner_table.align["Всего студентов"] = "r"
    examiner_table.align["Завалил"] = "r"
    examiner_table.align["Время работы"] = "r"
    for name, _ in examiners_data:
        total = shared_stats.get(f"{name}_total", 0)
        failed = shared_stats.get(f"{name}_failed", 0)
        work = shared_stats.get(f"{name}_work_time", 0.0)
        examiner_table.add_row([name, total, failed, f"{work:.2f}"])
    print(examiner_table)
    print()

    print(f"Время с момента начала экзамена и до момента его завершения: {total_time:.2f}")

    passed = [(name, dur) for name, status, dur, _ in student_results if status == "Сдал"]
    if passed:
        min_dur = min(d for _, d in passed)
        best_students = [name for name, d in passed if d == min_dur]
        print(f"Имена лучших студентов: {', '.join(best_students)}")
    else:
        print("Имена лучших студентов: нет")

    exam_percent = []
    for name, _ in examiners_data:
        total = shared_stats.get(f"{name}_total", 0)
        failed = shared_stats.get(f"{name}_failed", 0)
        if total > 0:
            exam_percent.append((name, failed / total))
    if exam_percent:
        min_p = min(p for _, p in exam_percent)
        best_ex = [name for name, p in exam_percent if p == min_p]
        print(f"Имена лучших экзаменаторов: {', '.join(best_ex)}")
    else:
        print("Имена лучших экзаменаторов: нет")

    failed_students = [(name, end_t) for name, status, _, end_t in student_results if status == "Провалил"]
    if failed_students:
        min_end = min(end for _, end in failed_students)
        expelled = [name for name, end in failed_students if end == min_end]
        print(f"Имена студентов, которых после экзамена отчислят: {', '.join(expelled)}")
    else:
        print("Имена студентов, которых после экзамена отчислят: нет")

    if shared_question_stats:
        max_correct = max(shared_question_stats.values())
        best_q = [ " ".join(q.words) for q, cnt in shared_question_stats.items() if cnt == max_correct ]
        print(f"Лучшие вопросы: {', '.join(best_q)}")
    else:
        print("Лучшие вопросы: нет")

    passed_count = sum(1 for _, status, _, _ in student_results if status == "Сдал")
    pass_rate = passed_count / len(students) * 100
    print(f"Вывод: экзамен {'удался' if pass_rate > 85 else 'не удался'}")

def main():
    multiprocessing.set_start_method('spawn', force=True)

    with open('examiners.txt', 'r', encoding='utf-8') as f:
        examiners_data = [line.strip().split() for line in f if line.strip()]
    with open('students.txt', 'r', encoding='utf-8') as f:
        students_data = [line.strip().split() for line in f if line.strip()]
    with open('questions.txt', 'r', encoding='utf-8') as f:
        questions_text = [line.strip() for line in f if line.strip()]

    students = [Student(name, gender) for name, gender in students_data]
    questions = [Question(text) for text in questions_text]

    student_queue = multiprocessing.Queue()
    for s in students:
        student_queue.put(s)

    manager = multiprocessing.Manager()
    shared_stats = manager.dict()
    shared_question_stats = manager.dict()
    stats_lock = manager.Lock()

    start_time = time.time()
    processes = []
    for name, gender in examiners_data:
        p = multiprocessing.Process(
            target=examiner_process,
            args=(name, gender, student_queue, shared_stats, shared_question_stats,
                  stats_lock, questions, start_time)
        )
        processes.append(p)
        p.start()

    display_loop(students, examiners_data, student_queue, shared_stats,
                 shared_question_stats, stats_lock, start_time)

    for p in processes:
        p.join()

    final_statistics(students, examiners_data, shared_stats, shared_question_stats, start_time)

if __name__ == "__main__":
    main()