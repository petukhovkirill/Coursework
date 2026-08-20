import sys
import subprocess
import tempfile
import os
import flet as ft
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
from pathlib import Path
from fpdf import FPDF

from db import get_db_connection, _get_or_create_topic, _get_or_create_step

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# === Диалоги ===
def show_alert(page: ft.Page, title: str, message: str, on_close=None):
    def _close(e):
        dlg.open = False
        page.update()
        if on_close:
            on_close()

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        content=ft.Text(message),
        actions=[ft.TextButton("OK", on_click=_close)],
        actions_alignment=ft.MainAxisAlignment.END,
        on_dismiss=lambda e: None,
    )
    page.overlay.append(dlg)
    dlg.open = True
    page.update()


def show_confirm(page: ft.Page, title: str, message: str, on_yes=None, on_no=None):
    def _yes(e):
        dlg.open = False
        page.update()
        if on_yes:
            on_yes()

    def _no(e):
        dlg.open = False
        page.update()
        if on_no:
            on_no()

    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        content=ft.Text(message),
        actions=[
            ft.TextButton("Да", on_click=_yes),
            ft.TextButton("Нет", on_click=_no),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
        on_dismiss=lambda e: None,
    )
    page.overlay.append(dlg)
    dlg.open = True
    page.update()


def run_code_safely(code: str, input_data: str, timeout: int = 5) -> str:
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(code)
            temp_path = f.name

        result = subprocess.run(
            [sys.executable, temp_path],
            input=input_data, text=True, capture_output=True,
            timeout=timeout, encoding='utf-8'
        )
        if result.returncode == 0:
            return result.stdout
        else:
            return f"Runtime error:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Ошибка: время выполнения истекло"
    except Exception as e:
        return f"Системная ошибка: {str(e)}"
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)


# === Генерация PDF-сертификата ===
def generate_certificate_pdf(user_id: int, username: str, page: ft.Page,
                             topic_id: int, topic_title: str, fio: str = None):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        """SELECT COUNT(ts.id) AS total,
                  COUNT(up.id) AS done
           FROM topic_steps ts
           LEFT JOIN user_progress up ON up.id_step = ts.id AND up.id_user = %s
           WHERE ts.id_theme = %s""",
        (user_id, topic_id)
    )
    progress_row = cur.fetchone()
    total_steps = progress_row[0] if progress_row else 0
    completed_steps = progress_row[1] if progress_row else 0

    cur.execute("SELECT fio FROM users WHERE id = %s", (user_id,))
    user_row = cur.fetchone()
    user_fio = fio or (user_row[0] if user_row and user_row[0] else username)

    cur.close()
    conn.close()

    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    font_name = 'Arial'
    possible_fonts = [
        (r"C:\Windows\Fonts\Arial.ttf", 'Arial'),
        (r"C:\Windows\Fonts\DejaVuSans.ttf", 'DejaVu'),
        (r"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 'DejaVu'),
        (r"/usr/share/fonts/TTF/DejaVuSans.ttf", 'DejaVu'),
    ]

    for font_path, font_label in possible_fonts:
        if os.path.exists(font_path):
            try:
                pdf.add_font(font_label, '', font_path, uni=True)
                pdf.add_font(font_label, 'B', font_path, uni=True)
                pdf.add_font(font_label, 'I', font_path, uni=True)
                font_name = font_label
                break
            except Exception:
                continue

    # Фон
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(0, 0, 297, 210, 'F')

    # Внешняя рамка
    pdf.set_draw_color(41, 128, 185)
    pdf.set_line_width(4)
    pdf.rect(12, 12, 273, 186, 'D')

    # Внутренняя рамка
    pdf.set_draw_color(39, 174, 96)
    pdf.set_line_width(2)
    pdf.rect(22, 22, 253, 166, 'D')

    # Угловые элементы рамки
    pdf.set_draw_color(41, 128, 185)
    pdf.set_line_width(3)
    for x, y in [(25, 25), (262, 25), (25, 175), (262, 175)]:
        pdf.rect(x, y, 15, 15, 'D')

    # Логотип сверху по центру
    logo_path = resource_path("logo.png")
    if os.path.exists(logo_path):
        try:
            pdf.image(logo_path, x=133, y=28, w=30, h=30)
        except Exception:
            pass

    # Заголовок
    pdf.set_y(65)
    pdf.set_font(font_name, 'B', 38)
    pdf.set_text_color(41, 128, 185)
    pdf.cell(0, 20, 'СЕРТИФИКАТ', 0, 1, 'C')

    # Подзаголовок
    pdf.set_font(font_name, 'I', 12)
    pdf.set_text_color(100, 100, 100)

    # Разделитель
    pdf.set_draw_color(200, 200, 200)
    pdf.set_line_width(0.5)
    pdf.line(70, 92, 227, 92)

    # Текст сертификации
    pdf.set_y(102)
    pdf.set_font(font_name, '', 13)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 10, 'Настоящим подтверждается, что', 0, 1, 'C')

    # ФИО пользователя
    pdf.set_font(font_name, 'B', 24)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 16, user_fio, 0, 1, 'C')

    # Логин
    pdf.set_font(font_name, 'I', 13)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 10, f'(@{username})', 0, 1, 'C')

    # Тема
    pdf.set_y(135)
    pdf.set_font(font_name, 'I', 14)
    pdf.set_text_color(39, 174, 96)
    pdf.cell(0, 12, 'успешно завершил(а) тему:', 0, 1, 'C')
    pdf.set_font(font_name, 'B', 20)
    pdf.set_text_color(44, 62, 80)
    pdf.cell(0, 12, topic_title, 0, 1, 'C')

    # Прогресс
    pdf.set_y(160)
    pdf.set_font(font_name, '', 11)
    pdf.set_text_color(80, 80, 80)

    # Дата
    pdf.set_y(175)
    pdf.set_font(font_name, 'I', 10)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, f'Дата выдачи: {datetime.now().strftime("%d.%m.%Y")}', 0, 1, 'C')

    # Сохранение
    try:
        documents_path = Path.home() / "Documents" / "Python_Dojo_Certificates"
        documents_path.mkdir(parents=True, exist_ok=True)
        filename = f"Certificate_{topic_title}_{username}_{datetime.now().strftime('%Y%m%d')}.pdf"
        filename = "".join(c for c in filename if c not in r'\/:*?"<>|')
        filepath = documents_path / filename
        pdf.output(str(filepath))
        return str(filepath)
    except Exception as e:
        raise Exception(f"Не удалось сохранить в Документы: {e}")


# === Excel шаблоны ===
def _apply_header_style(cell, text: str):
    cell.value = text
    cell.font = Font(bold=True, color="FFFFFF", size=12)
    cell.fill = PatternFill(fill_type="solid", fgColor="2980B9")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin = Side(style="thin", color="FFFFFF")
    cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)


def _apply_example_style(cell, text: str):
    cell.value = text
    cell.font = Font(size=11)
    cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)


def generate_theory_template() -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Теория"
    headers = ["Тема", "Номер шага в теме", "Название теории", "Содержание теории"]
    for col_idx, h in enumerate(headers, 1):
        _apply_header_style(ws.cell(row=1, column=col_idx), h)
    example = ["Введение в Python", "1", "Знакомство с языком", "Python — это..."]
    for col_idx, val in enumerate(example, 1):
        _apply_example_style(ws.cell(row=2, column=col_idx), val)
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 32
    ws.column_dimensions["D"].width = 60
    ws.row_dimensions[1].height = 30
    return _save_template(wb, "Шаблон_Теория.xlsx")


def generate_test_template() -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Тесты"
    headers = ["Тема", "Номер шага в теме", "Название теста", "Вопрос", "Номер правильного ответа (1-4)", "Вариант 1",
               "Вариант 2", "Вариант 3", "Вариант 4"]
    for col_idx, h in enumerate(headers, 1):
        _apply_header_style(ws.cell(row=1, column=col_idx), h)
    example = ["Введение в Python", "3", "Базовые типы данных", "Какой тип данных у значения 3.14?", "2", "int",
               "float", "str", "bool"]
    for col_idx, val in enumerate(example, 1):
        _apply_example_style(ws.cell(row=2, column=col_idx), val)
    for col in ["A", "B", "C", "D", "E", "F", "G", "H", "I"]:
        ws.column_dimensions[col].width = 22
    ws.row_dimensions[1].height = 40
    return _save_template(wb, "Шаблон_Тесты.xlsx")


def generate_task_template() -> str:
    wb = Workbook()
    ws_tasks = wb.active
    ws_tasks.title = "Задачи"
    headers_tasks = ["Тема", "Номер шага в теме", "Название задачи", "Описание задачи"]
    for col_idx, h in enumerate(headers_tasks, 1):
        _apply_header_style(ws_tasks.cell(row=1, column=col_idx), h)
    example = ["Введение в Python", "4", "Приветствие",
               "Прочитайте имя пользователя (строку) и выведите: Привет, <имя>!"]
    for col_idx, val in enumerate(example, 1):
        _apply_example_style(ws_tasks.cell(row=2, column=col_idx), val)
    ws_tasks.column_dimensions["A"].width = 28
    ws_tasks.column_dimensions["B"].width = 22
    ws_tasks.column_dimensions["C"].width = 30
    ws_tasks.column_dimensions["D"].width = 60
    ws_tasks.row_dimensions[1].height = 30
    return _save_template(wb, "Шаблон_Задачи.xlsx")


def generate_test_cases_template() -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Тест-кейсы"
    headers = ["Название задачи", "Входные данные", "Ожидаемый вывод"]
    for col_idx, h in enumerate(headers, 1):
        _apply_header_style(ws.cell(row=1, column=col_idx), h)
    example = ["Приветствие", "Анна", "Привет, Анна!"]
    for col_idx, val in enumerate(example, 1):
        _apply_example_style(ws.cell(row=2, column=col_idx), val)
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 30
    ws.row_dimensions[1].height = 30
    return _save_template(wb, "Шаблон_Тест-кейсы.xlsx")


def _save_template(wb: Workbook, filename: str) -> str:
    documents_path = Path.home() / "Documents" / "Python_Dojo_Templates"
    documents_path.mkdir(parents=True, exist_ok=True)
    filepath = documents_path / filename
    wb.save(str(filepath))
    return str(filepath)


# === Import functions ===
def import_theories_new(ws, append_log, page):
    conn = get_db_connection()
    cur = conn.cursor()
    count = 0
    errors = []
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        if len(row) < 4:
            errors.append(f"Строка {row_idx}: недостаточно столбцов")
            continue
        topic_name = str(row[0]).strip() if row[0] else ""
        step_number_raw = row[1]
        name = str(row[2]).strip() if row[2] else ""
        content = str(row[3]).strip() if row[3] else ""
        if not topic_name or not step_number_raw or not name or not content:
            errors.append(f"Строка {row_idx}: пропущены обязательные поля")
            continue
        try:
            step_number = int(step_number_raw)
        except (ValueError, TypeError):
            errors.append(f"Строка {row_idx}: номер шага должен быть числом")
            continue
        try:
            topic_id = _get_or_create_topic(cur, topic_name)
            step_id = _get_or_create_step(cur, topic_id, step_number)
            cur.execute("SELECT id FROM tests WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"Строка {row_idx}: шаг уже является тестом")
                continue
            cur.execute("SELECT id FROM tasks WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"Строка {row_idx}: шаг уже является задачей")
                continue
            cur.execute(
                """INSERT INTO theory (id_step, name, content)
                   VALUES (%s, %s, %s)
                   ON CONFLICT (id_step) DO UPDATE
                     SET name = EXCLUDED.name, content = EXCLUDED.content""",
                (step_id, name, content)
            )
            count += 1
        except Exception as ex:
            conn.rollback()
            errors.append(f"Строка {row_idx}: ошибка БД — {ex}")
            continue
    conn.commit()
    cur.close()
    conn.close()
    msg = f"Загружено теорий: {count}"
    if errors:
        msg += f"\nОшибки ({len(errors)}):\n" + "\n".join(errors[:10])
    append_log(msg)
    show_alert(page, "Готово", f"Загружено теорий: {count}" + (f"\nОшибок: {len(errors)}" if errors else ""))


def import_tests_new(ws, append_log, page):
    conn = get_db_connection()
    cur = conn.cursor()
    count = 0
    errors = []
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        if len(row) < 5:
            errors.append(f"Строка {row_idx}: недостаточно столбцов")
            continue
        topic_name = str(row[0]).strip() if row[0] else ""
        step_number_raw = row[1]
        name = str(row[2]).strip() if row[2] else ""
        question = str(row[3]).strip() if row[3] else ""
        correct_option_raw = row[4]
        if not topic_name or not step_number_raw or not name or not question or not correct_option_raw:
            errors.append(f"Строка {row_idx}: пропущены обязательные поля")
            continue
        try:
            step_number = int(step_number_raw)
            correct_option = int(correct_option_raw)
        except (ValueError, TypeError):
            errors.append(f"Строка {row_idx}: номер шага и правильный ответ должны быть числами")
            continue
        if correct_option < 1 or correct_option > 4:
            errors.append(f"Строка {row_idx}: номер правильного ответа должен быть от 1 до 4")
            continue
        options = []
        for col_idx in range(5, 9):
            if col_idx < len(row) and row[col_idx] is not None and str(row[col_idx]).strip():
                options.append(str(row[col_idx]).strip())
        if len(options) < 2:
            errors.append(f"Строка {row_idx}: нужно минимум 2 варианта ответа")
            continue
        if correct_option > len(options):
            errors.append(f"Строка {row_idx}: номер правильного ответа больше количества вариантов")
            continue
        try:
            topic_id = _get_or_create_topic(cur, topic_name)
            step_id = _get_or_create_step(cur, topic_id, step_number)
            cur.execute("SELECT id FROM theory WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"Строка {row_idx}: шаг уже является теорией")
                continue
            cur.execute("SELECT id FROM tasks WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"Строка {row_idx}: шаг уже является задачей")
                continue
            cur.execute(
                """INSERT INTO tests (id_step, name, question, correct_option)
                   VALUES (%s, %s, %s, %s)
                   ON CONFLICT (id_step) DO UPDATE
                     SET name = EXCLUDED.name, question = EXCLUDED.question,
                         correct_option = EXCLUDED.correct_option
                   RETURNING id""",
                (step_id, name, question, correct_option)
            )
            test_id = cur.fetchone()[0]
            cur.execute("DELETE FROM test_options WHERE test_id = %s", (test_id,))
            for num, text in enumerate(options, 1):
                cur.execute(
                    "INSERT INTO test_options (test_id, option_text, option_number) VALUES (%s, %s, %s)",
                    (test_id, text, num)
                )
            count += 1
        except Exception as ex:
            conn.rollback()
            errors.append(f"Строка {row_idx}: ошибка БД — {ex}")
            continue
    conn.commit()
    cur.close()
    conn.close()
    msg = f"Загружено тестов: {count}"
    if errors:
        msg += f"\nОшибки ({len(errors)}):\n" + "\n".join(errors[:10])
    append_log(msg)
    show_alert(page, "Готово", f"Загружено тестов: {count}" + (f"\nОшибок: {len(errors)}" if errors else ""))


def import_tasks_new(wb_path: str, append_log, page):
    try:
        wb = load_workbook(wb_path)
    except Exception as ex:
        append_log(f"Не удалось открыть файл: {ex}")
        show_alert(page, "Ошибка", f"Не удалось открыть файл:\n{ex}")
        return
    ws_tasks = wb.active
    conn = get_db_connection()
    cur = conn.cursor()
    count_tasks = 0
    errors = []
    for row_idx, row in enumerate(ws_tasks.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        if len(row) < 4:
            errors.append(f"[Задачи] Строка {row_idx}: недостаточно столбцов")
            continue
        topic_name = str(row[0]).strip() if row[0] else ""
        step_number_raw = row[1]
        name = str(row[2]).strip() if row[2] else ""
        description = str(row[3]).strip() if row[3] else ""
        if not topic_name or not step_number_raw or not name or not description:
            errors.append(f"[Задачи] Строка {row_idx}: пропущены обязательные поля")
            continue
        try:
            step_number = int(step_number_raw)
        except (ValueError, TypeError):
            errors.append(f"[Задачи] Строка {row_idx}: номер шага должен быть числом")
            continue
        try:
            topic_id = _get_or_create_topic(cur, topic_name)
            step_id = _get_or_create_step(cur, topic_id, step_number)
            cur.execute("SELECT id FROM theory WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"[Задачи] Строка {row_idx}: шаг уже является теорией")
                continue
            cur.execute("SELECT id FROM tests WHERE id_step = %s", (step_id,))
            if cur.fetchone():
                errors.append(f"[Задачи] Строка {row_idx}: шаг уже является тестом")
                continue
            cur.execute(
                """INSERT INTO tasks (id_step, name, description)
                   VALUES (%s, %s, %s)
                   ON CONFLICT (id_step) DO UPDATE
                     SET name = EXCLUDED.name, description = EXCLUDED.description
                   RETURNING id""",
                (step_id, name, description)
            )
            count_tasks += 1
        except Exception as ex:
            conn.rollback()
            errors.append(f"[Задачи] Строка {row_idx}: ошибка БД — {ex}")
            continue
    conn.commit()
    cur.close()
    conn.close()
    msg = f"Загружено задач: {count_tasks}"
    if errors:
        msg += f"\nОшибки ({len(errors)}):\n" + "\n".join(errors[:15])
    append_log(msg)
    show_alert(page, "Готово", f"Загружено задач: {count_tasks}" + (f"\nОшибок: {len(errors)}" if errors else ""))


def import_test_cases_by_task_name(ws, append_log, page):
    conn = get_db_connection()
    cur = conn.cursor()
    count = 0
    errors = []
    skipped = 0

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        if len(row) < 3:
            errors.append(
                f"Строка {row_idx}: недостаточно столбцов (нужно: Название задачи, Входные данные, Ожидаемый вывод)")
            continue

        task_name = str(row[0]).strip() if row[0] else ""
        input_data = str(row[1]) if row[1] is not None else ""
        expected_output = str(row[2]).strip() if row[2] is not None else ""

        if not task_name:
            errors.append(f"Строка {row_idx}: не указано название задачи")
            continue

        cur.execute(
            """SELECT t.id FROM tasks t
               WHERE LOWER(t.name) = LOWER(%s)""",
            (task_name,)
        )
        task_row = cur.fetchone()

        if not task_row:
            skipped += 1
            errors.append(f"Строка {row_idx}: задача «{task_name}» не найдена (пропущено)")
            continue

        task_id = task_row[0]

        try:
            cur.execute(
                "INSERT INTO test_cases (id_task, input_data, expected_output) VALUES (%s, %s, %s)",
                (task_id, input_data, expected_output)
            )
            count += 1
        except Exception as ex:
            conn.rollback()
            errors.append(f"Строка {row_idx}: ошибка БД — {ex}")
            continue

    conn.commit()
    cur.close()
    conn.close()

    msg = f"Загружено тест-кейсов: {count}"
    if skipped > 0:
        msg += f"\nПропущено (задача не найдена): {skipped}"
    if errors:
        msg += f"\nОшибки ({len(errors)}):\n" + "\n".join(errors[:10])

    append_log(msg)
    show_alert(page, "Готово", f"Загружено тест-кейсов: {count}" +
               (f"\nПропущено: {skipped}" if skipped > 0 else "") +
               (f"\nОшибок: {len(errors)}" if errors else ""))
