import flet as ft
from openpyxl import load_workbook
import sys
import os

from db import get_db_connection
from utils import (
    show_alert, show_confirm,
    generate_theory_template, generate_test_template,
    generate_task_template, generate_test_cases_template,
    import_theories_new, import_tests_new,
    import_tasks_new, import_test_cases_by_task_name,
)
from views import (
    build_theory_step, build_quiz_step, build_task_step,
    build_profile_view, build_leaderboard_view,
    build_certificate_view, build_delete_topics_view,
    BG_DARK, BG_DARK2, BG_DARKER,
    ACCENT_BLUE, ACCENT_GREEN, ACCENT_ORANGE,
    ACCENT_PURPLE, ACCENT_RED, ACCENT_TEAL,
    TEXT_LIGHT, TEXT_GREY, TEXT_MUTED,
    WHITE, BG_PAGE,
)

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def build_admin_view(page: ft.Page, on_show_delete_topics=None):
    log_field = ft.TextField(
        multiline=True, min_lines=10, max_lines=18, read_only=True,
        hint_text="Результат загрузки появится здесь...",
        text_style=ft.TextStyle(font_family="monospace", size=12),
        bgcolor="#f8f9fa", border_radius=14, expand=True,
    )

    def append_log(text: str):
        cur_val = log_field.value or ""
        log_field.value = cur_val + text + "\n"
        page.update()

    def clear_log():
        log_field.value = ""
        page.update()

    def download_theory_template(e):
        try:
            path = generate_theory_template()
            show_alert(page, "Шаблон сохранён", f"Шаблон для теории:\n{path}")
            append_log(f"[Шаблон] Теория → {path}")
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось создать шаблон:\n{ex}")

    def download_test_template(e):
        try:
            path = generate_test_template()
            show_alert(page, "Шаблон сохранён", f"Шаблон для тестов:\n{path}")
            append_log(f"[Шаблон] Тесты → {path}")
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось создать шаблон:\n{ex}")

    def download_task_template(e):
        try:
            path = generate_task_template()
            show_alert(page, "Шаблон сохранён", f"Шаблон для задач:\n{path}")
            append_log(f"[Шаблон] Задачи → {path}")
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось создать шаблон:\n{ex}")

    def download_test_cases_template(e):
        try:
            path = generate_test_cases_template()
            show_alert(page, "Шаблон сохранён", f"Шаблон для тест-кейсов:\n{path}")
            append_log(f"[Шаблон] Тест-кейсы → {path}")
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось создать шаблон:\n{ex}")

    current_import_type = ["theory"]
    type_selector = ft.RadioGroup(
        content=ft.Row(controls=[
            ft.Radio(value="theory", label="Теория"),
            ft.Radio(value="test", label="Тесты"),
            ft.Radio(value="task", label="Задачи"),
            ft.Radio(value="test_cases", label="Тест-кейсы"),
        ], spacing=20),
        value="theory",
    )

    def on_type_changed(e):
        current_import_type[0] = type_selector.value
        page.update()

    type_selector.on_change = on_type_changed

    async def pick_file(e):
        result = await ft.FilePicker().pick_files(
            allowed_extensions=["xlsx"],
            dialog_title="Выберите Excel файл"
        )
        if not result or len(result) == 0:
            return
        path = result[0].path
        if not path:
            append_log("Не удалось получить путь к файлу.")
            return
        import_type = current_import_type[0]
        clear_log()
        append_log(f"Файл: {path}\nТип: {import_type}\n")
        try:
            if import_type == "theory":
                wb = load_workbook(path)
                ws = wb.active
                import_theories_new(ws, append_log, page)
            elif import_type == "test":
                wb = load_workbook(path)
                ws = wb.active
                import_tests_new(ws, append_log, page)
            elif import_type == "task":
                import_tasks_new(path, append_log, page)
            elif import_type == "test_cases":
                wb = load_workbook(path)
                ws = wb.active
                import_test_cases_by_task_name(ws, append_log, page)
        except Exception as ex:
            append_log(f"Критическая ошибка: {ex}")
            show_alert(page, "Ошибка", str(ex))

    def make_type_card(label: str, icon_name, color: str, on_download):
        return ft.Container(
            content=ft.Column(controls=[
                ft.Row(controls=[ft.Icon(icon_name, color=color, size=26),
                                 ft.Text(label, size=15, weight=ft.FontWeight.BOLD, color="#2c3e50")], spacing=10),
                ft.ElevatedButton(
                    content=ft.Row(
                        controls=[ft.Icon(ft.Icons.DOWNLOAD_ROUNDED, size=15), ft.Text("Скачать шаблон", size=12)],
                        spacing=6, tight=True),
                    on_click=on_download, bgcolor=color, color=WHITE,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
                ),
            ], spacing=8),
            bgcolor=WHITE, padding=16, border_radius=14, border=ft.border.all(1, "#dee2e6"),
            width=220,
        )

    def make_delete_card():
        return ft.Container(
            content=ft.Column(controls=[
                ft.Row(controls=[
                    ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, color=ACCENT_RED, size=26),
                    ft.Text("Удалить темы", size=15, weight=ft.FontWeight.BOLD, color="#2c3e50")
                ], spacing=10),
                ft.ElevatedButton(
                    content=ft.Row(controls=[
                        ft.Icon(ft.Icons.LIST_ROUNDED, size=15),
                        ft.Text("Управление", size=12)
                    ], spacing=6, tight=True),
                    on_click=lambda e: on_show_delete_topics() if on_show_delete_topics else None,
                    bgcolor=ACCENT_RED,
                    color=WHITE,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10)),
                ),
            ], spacing=8),
            bgcolor=WHITE,
            padding=16,
            border_radius=14,
            border=ft.border.all(1, "#dee2e6"),
            width=220,
        )

    cards_row = ft.Row(
        controls=[
            make_type_card("Теория", ft.Icons.MENU_BOOK_ROUNDED, ACCENT_BLUE, download_theory_template),
            make_type_card("Тесты", ft.Icons.QUIZ_ROUNDED, "#17a2b8", download_test_template),
            make_type_card("Задачи", ft.Icons.CODE_ROUNDED, ACCENT_GREEN, download_task_template),
            make_type_card("Тест-кейсы", ft.Icons.BUG_REPORT_ROUNDED, ACCENT_ORANGE, download_test_cases_template),
            make_delete_card(),
        ],
        spacing=16, expand=False, wrap=True,
    )

    return ft.Column(
        controls=[
            ft.Text("Админ-панель", size=22, weight=ft.FontWeight.BOLD, color="#2c3e50"),
            ft.Container(
                content=ft.Column(controls=[
                    ft.Text("Шаблоны Excel", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text("Скачайте шаблон, заполните и загрузите. Темы создаются автоматически.", size=12,
                            color=TEXT_MUTED),
                    cards_row,
                ], spacing=12),
                bgcolor="#f8f9fa", padding=20, border_radius=16, border=ft.border.all(1, "#dee2e6"), width=float("inf"),
            ),
            ft.Container(
                content=ft.Column(controls=[
                    ft.Text("Загрузка данных", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text("1. Выберите тип:", size=13),
                    type_selector,
                    ft.Text("2. Выберите файл:", size=13),
                    ft.ElevatedButton(
                        content=ft.Row(controls=[ft.Icon(ft.Icons.UPLOAD_FILE_ROUNDED, size=18),
                                                 ft.Text("Выбрать и загрузить", size=14)], spacing=8, tight=True),
                        on_click=pick_file, bgcolor=ACCENT_GREEN, color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)), height=46,
                    ),
                ], spacing=12),
                bgcolor=WHITE, padding=20, border_radius=16, border=ft.border.all(1, "#dee2e6"), width=float("inf"),
            ),
            ft.Container(
                content=ft.Column(controls=[
                    ft.Row(controls=[ft.Text("Лог загрузки", size=16, weight=ft.FontWeight.BOLD),
                                     ft.Container(expand=True),
                                     ft.TextButton("Очистить", on_click=lambda e: clear_log(),
                                                   style=ft.ButtonStyle(color=TEXT_MUTED))]),
                    log_field,
                ], spacing=10, expand=True),
                bgcolor=WHITE, padding=20, border_radius=16, border=ft.border.all(1, "#dee2e6"), expand=True,
                width=float("inf"),
            ),
        ],
        spacing=20, expand=True, scroll=ft.ScrollMode.AUTO,
    )


def build_main_view(page: ft.Page, user_id: int, is_admin: bool, on_logout=None):
    page.title = "Python Dojo - Образовательная платформа"
    topics = []
    steps = []
    completed_steps = set()
    current_topic_id = [None]
    current_step_index = [0]
    current_username = [""]
    current_view = ["themes"]
    topic_completion_shown = [False]

    def load_topics():
        nonlocal topics
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM topics ORDER BY id")
        rows = cur.fetchall()
        topics = [{"id": r[0], "name": r[1]} for r in rows]
        cur.close()
        conn.close()

    def load_steps_for_topic(topic_id: int):
        nonlocal steps
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """SELECT ts.id, ts.number,
                      th.id   AS theory_id,
                      te.id   AS test_id,
                      ta.id   AS task_id
               FROM topic_steps ts
               LEFT JOIN theory th ON th.id_step = ts.id
               LEFT JOIN tests  te ON te.id_step  = ts.id
               LEFT JOIN tasks  ta ON ta.id_step  = ts.id
               WHERE ts.id_theme = %s
               ORDER BY ts.number""",
            (topic_id,)
        )
        raw_steps = cur.fetchall()
        steps = []
        step_ids = []
        for step_id, number, theory_id, test_id, task_id in raw_steps:
            step_ids.append(step_id)
            if theory_id is not None:
                step_type = "theory"
            elif test_id is not None:
                step_type = "test"
            elif task_id is not None:
                step_type = "task"
            else:
                step_type = "unknown"
            steps.append({
                "step_id": step_id, "number": number, "step_type": step_type,
                "theory_id": theory_id, "test_id": test_id, "task_id": task_id,
            })
        for s in steps:
            if s["step_type"] == "theory" and s["theory_id"]:
                cur.execute("SELECT name, content FROM theory WHERE id = %s", (s["theory_id"],))
                r = cur.fetchone()
                if r:
                    s["title"] = r[0]
                    s["theory_content"] = r[1]
                else:
                    s["title"] = f"Теория (шаг {s['number']})"
                    s["theory_content"] = ""
        for s in steps:
            if s["step_type"] == "test" and s["test_id"]:
                cur.execute("SELECT name, question, correct_option FROM tests WHERE id = %s", (s["test_id"],))
                r = cur.fetchone()
                if r:
                    s["title"] = r[0]
                    s["question"] = r[1]
                    s["correct_option"] = r[2]
                else:
                    s["title"] = f"Тест (шаг {s['number']})"
                    s["question"] = ""
                    s["correct_option"] = 1
                cur.execute(
                    "SELECT option_number, option_text FROM test_options WHERE test_id = %s ORDER BY option_number",
                    (s["test_id"],)
                )
                s["options"] = [{"num": r[0], "text": r[1]} for r in cur.fetchall()]
        for s in steps:
            if s["step_type"] == "task" and s["task_id"]:
                cur.execute("SELECT name, description FROM tasks WHERE id = %s", (s["task_id"],))
                r = cur.fetchone()
                if r:
                    s["title"] = r[0]
                    s["task_description"] = r[1]
                else:
                    s["title"] = f"Задача (шаг {s['number']})"
                    s["task_description"] = ""
                cur.execute(
                    "SELECT input_data, expected_output FROM test_cases WHERE id_task = %s",
                    (s["task_id"],)
                )
                s["test_cases"] = [{"input": r[0], "output": r[1]} for r in cur.fetchall()]
        completed_steps.clear()
        if step_ids:
            cur.execute(
                "SELECT id_step FROM user_progress WHERE id_user = %s AND id_step = ANY(%s)",
                (user_id, step_ids)
            )
            for (sid,) in cur.fetchall():
                completed_steps.add(sid)
        cur.execute("SELECT login FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
        if row:
            current_username[0] = row[0]
        cur.close()
        conn.close()

    content_area = ft.Ref[ft.Container]()
    steps_list_ref = ft.Ref[ft.ListView]()
    progress_bar_ref = ft.Ref[ft.ProgressBar]()
    progress_label_ref = ft.Ref[ft.Text]()

    def update_steps_list():
        lv = steps_list_ref.current
        if lv is None:
            return
        lv.controls.clear()
        total = len(steps)
        completed_count = len(completed_steps)
        for i, step in enumerate(steps):
            sid = step["step_id"]
            if sid in completed_steps:
                icon, icon_color = "✓", ACCENT_GREEN
            else:
                icon, icon_color = "○", TEXT_GREY
            type_map = {"theory": "Теория", "test": "Тест", "task": "Задача"}
            type_text = type_map.get(step["step_type"], "Шаг")
            is_selected = (i == current_step_index[0])

            def make_step_click(idx):
                def handler(e):
                    current_step_index[0] = idx
                    show_step(idx)

                return handler

            lv.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(icon, size=14, color=icon_color, weight=ft.FontWeight.BOLD, width=22),
                            ft.Column(
                                controls=[
                                    ft.Text(f"{i + 1}. {step.get('title', '...')}", size=12, color=TEXT_LIGHT,
                                            no_wrap=False),
                                    ft.Text(type_text, size=10, color=TEXT_MUTED),
                                ],
                                spacing=1, expand=True,
                            ),
                        ],
                        spacing=8,
                    ),
                    bgcolor=ACCENT_TEAL if is_selected else BG_DARK2,
                    padding=ft.padding.symmetric(horizontal=10, vertical=8),
                    border_radius=8,
                    margin=ft.margin.only(bottom=2),
                    on_click=make_step_click(i),
                    ink=True,
                )
            )
        pct = int(completed_count / total * 100) if total > 0 else 0
        if progress_bar_ref.current:
            progress_bar_ref.current.value = pct / 100
        if progress_label_ref.current:
            progress_label_ref.current.value = f"{completed_count} / {total} шагов  ({pct}%)"
        page.update()

    def mark_step_completed(step_id: int):
        already_done = step_id in completed_steps
        completed_steps.add(step_id)
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO user_progress (id_user, id_step)
               VALUES (%s, %s)
               ON CONFLICT (id_user, id_step) DO NOTHING""",
            (user_id, step_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        update_steps_list()
        if (
                len(completed_steps) == len(steps)
                and len(steps) > 0
                and not topic_completion_shown[0]
                and not already_done
        ):
            topic_completion_shown[0] = True
            show_alert(page, "Тема завершена! 🎉", "Поздравляем! Вы прошли все шаги этой темы!")

    def mark_step_skipped(step_id: int):
        completed_steps.discard(step_id)
        update_steps_list()

    def go_next():
        if current_step_index[0] < len(steps) - 1:
            current_step_index[0] += 1
            show_step(current_step_index[0])
            update_steps_list()
        else:
            update_steps_list()
            if (
                    len(completed_steps) == len(steps)
                    and len(steps) > 0
                    and not topic_completion_shown[0]
            ):
                topic_completion_shown[0] = True
                show_alert(page, "Тема завершена! 🎉", "Поздравляем! Вы прошли все шаги этой темы!")
            else:
                show_alert(page, "Последний шаг", "Это последний шаг темы. Выберите другую тему в списке.")

    def go_prev():
        if current_step_index[0] > 0:
            current_step_index[0] -= 1
            show_step(current_step_index[0])

    def back_to_themes():
        current_view[0] = "themes"
        show_themes_screen()

    def on_skip():
        go_next()

    def show_step(index: int):
        if index < 0 or index >= len(steps):
            return
        current_step_index[0] = index
        step = steps[index]
        update_steps_list()
        stype = step["step_type"]
        if stype == "theory":
            widget = build_theory_step(step, on_next=go_next, on_prev=go_prev, on_back_to_themes=back_to_themes,
                                       on_skip=on_skip)
            mark_step_completed(step["step_id"])
        elif stype == "test":
            widget = build_quiz_step(page, step, user_id, on_next=go_next, on_prev=go_prev,
                                     mark_completed=mark_step_completed, on_back_to_themes=back_to_themes,
                                     on_skip=on_skip)
        elif stype == "task":
            widget = build_task_step(page, step, user_id, on_next=go_next, on_prev=go_prev,
                                     mark_completed=mark_step_completed, mark_skipped=mark_step_skipped,
                                     on_back_to_themes=back_to_themes, on_skip=on_skip)
        else:
            widget = ft.Text("Неизвестный тип шага.")
        set_lesson_layout(widget)

    def set_content(ctrl):
        content_area.current.content = ft.Container(content=ctrl, padding=30, expand=True)
        page.update()

    themes_grid_ref = ft.Ref[ft.Column]()

    def build_themes_grid(filter_text: str = ""):
        col = themes_grid_ref.current
        if col is None:
            return
        col.controls.clear()
        filtered = [t for t in topics if filter_text.lower() in t["name"].lower()]
        if not filtered:
            col.controls.append(
                ft.Container(
                    content=ft.Text("Темы не найдены", size=15, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                    padding=40,
                    width=float("inf"),
                )
            )
            page.update()
            return
        topic_ids = [t["id"] for t in filtered]
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """SELECT ts.id_theme, COUNT(ts.id) AS total, COUNT(up.id) AS done
               FROM topic_steps ts
               LEFT JOIN user_progress up ON up.id_step = ts.id AND up.id_user = %s
               WHERE ts.id_theme = ANY(%s)
               GROUP BY ts.id_theme""",
            (user_id, topic_ids)
        )
        progress_map = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
        cur.close()
        conn.close()
        row_items = []
        for topic in filtered:
            tid = topic["id"]
            total_s, done_s = progress_map.get(tid, (0, 0))
            pct = int(done_s / total_s * 100) if total_s > 0 else 0
            if pct == 100 and total_s > 0:
                status_color, status_label, border_color = ACCENT_GREEN, "Завершено ✓", ACCENT_GREEN
            elif done_s > 0:
                status_color, status_label, border_color = ACCENT_BLUE, f"В процессе  {pct}%", ACCENT_BLUE
            else:
                status_color, status_label, border_color = TEXT_MUTED, "Не начато", "#dee2e6"

            def make_click(topic_id):
                def handler(e):
                    on_topic_selected(topic_id)

                return handler

            card = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.MENU_BOOK_ROUNDED, color=ACCENT_BLUE, size=22),
                                ft.Text(topic["name"], size=14, weight=ft.FontWeight.BOLD, color="#2c3e50", expand=True,
                                        no_wrap=False),
                            ],
                            spacing=10, vertical_alignment=ft.CrossAxisAlignment.START,
                        ),
                        ft.Container(height=6),
                        ft.ProgressBar(value=pct / 100, color=status_color, bgcolor="#e9ecef", height=7,
                                       border_radius=4),
                        ft.Row(
                            controls=[
                                ft.Text(f"{done_s}/{total_s} шагов", size=11, color=TEXT_MUTED),
                                ft.Container(expand=True),
                                ft.Text(status_label, size=11, color=status_color, weight=ft.FontWeight.BOLD),
                            ]
                        ),
                    ],
                    spacing=6,
                ),
                bgcolor=WHITE, padding=ft.padding.all(16), border_radius=14, border=ft.border.all(2, border_color),
                on_click=make_click(tid), ink=True,
                shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.with_opacity(0.07, ft.Colors.BLACK),
                                    offset=ft.Offset(0, 2)),
                expand=True,
            )
            row_items.append(card)
            if len(row_items) == 3:
                col.controls.append(ft.Row(controls=row_items[:], spacing=16, expand=False))
                row_items.clear()
        if row_items:
            while len(row_items) < 3:
                row_items.append(ft.Container(expand=True))
            col.controls.append(ft.Row(controls=row_items[:], spacing=16, expand=False))
        page.update()

    def on_themes_search_change(e):
        build_themes_grid(e.control.value or "")

    def show_themes_screen():
        current_view[0] = "themes"
        load_topics()
        themes_grid = ft.Column(ref=themes_grid_ref, spacing=16)
        search_field = ft.TextField(
            hint_text="Поиск темы...", hint_style=ft.TextStyle(color=TEXT_MUTED),
            text_style=ft.TextStyle(color="#2c3e50", size=14), bgcolor=WHITE,
            border_color="#dee2e6", focused_border_color=ACCENT_BLUE, border_radius=14,
            content_padding=ft.padding.symmetric(horizontal=16, vertical=12),
            on_change=on_themes_search_change, width=480,
        )
        screen = ft.Column(
            controls=[
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text("Выберите тему для изучения", size=26, weight=ft.FontWeight.BOLD, color="#2c3e50",
                                    text_align=ft.TextAlign.CENTER),
                            ft.Text("Нажмите на карточку, чтобы начать или продолжить урок", size=13, color=TEXT_MUTED,
                                    text_align=ft.TextAlign.CENTER),
                            ft.Container(height=4), search_field,
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8,
                    ),
                    padding=ft.padding.only(bottom=20),
                ),
                ft.Container(content=ft.Column(controls=[themes_grid], scroll=ft.ScrollMode.AUTO, expand=True),
                             expand=True),
            ],
            expand=True,
        )
        content_area.current.content = ft.Container(content=screen,
                                                    padding=ft.padding.symmetric(horizontal=40, vertical=30),
                                                    expand=True)
        page.update()
        build_themes_grid()

    def set_lesson_layout(step_widget):
        steps_lv = ft.ListView(ref=steps_list_ref, spacing=2, expand=True)
        steps_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text("Шаги урока:", size=12, color=TEXT_GREY, weight=ft.FontWeight.BOLD),
                    ft.Container(content=steps_lv, expand=True),
                    ft.Divider(color="#34495e", thickness=1),
                    ft.Text("Прогресс:", size=11, color=TEXT_GREY),
                    ft.ProgressBar(ref=progress_bar_ref, value=0, color=ACCENT_GREEN, bgcolor=BG_DARK2, height=12,
                                   border_radius=6),
                    ft.Text(ref=progress_label_ref, value="0 / 0 шагов", size=10, color=TEXT_MUTED),
                ],
                spacing=8, expand=True,
            ),
            width=240, bgcolor=BG_DARK, padding=ft.padding.symmetric(horizontal=12, vertical=16),
        )
        lesson_layout = ft.Row(
            controls=[
                steps_panel,
                ft.VerticalDivider(width=1, color=BG_DARKER),
                ft.Container(content=ft.Container(content=step_widget, padding=25, expand=True), expand=True,
                             bgcolor=WHITE),
            ],
            expand=True, spacing=0,
        )
        content_area.current.content = lesson_layout
        page.update()
        update_steps_list()

    def on_topic_selected(topic_id: int):
        current_topic_id[0] = topic_id
        current_step_index[0] = 0
        topic_completion_shown[0] = False
        load_steps_for_topic(topic_id)
        current_view[0] = "lesson"
        if steps:
            first_incomplete = next((i for i, s in enumerate(steps) if s["step_id"] not in completed_steps), 0)
            current_step_index[0] = first_incomplete
            show_step(first_incomplete)
        else:
            set_lesson_layout(
                ft.Container(content=ft.Text("В этой теме пока нет материалов.", size=16, color="#999"), padding=30))

    def show_profile_view(e=None):
        def on_reset():
            completed_steps.clear()

        ctrl = build_profile_view(page, user_id, is_admin, on_progress_reset=on_reset, on_logout=on_logout)
        set_content(ctrl)

    def show_leaderboard_view(e=None):
        ctrl = build_leaderboard_view(page, user_id)
        set_content(ctrl)

    def show_certificate_view(e=None):
        ctrl = build_certificate_view(page, user_id, on_back=show_themes_screen)
        set_content(ctrl)

    def show_admin_view(e=None):
        if not is_admin:
            show_alert(page, "Доступ ограничен", "У вас нет прав для доступа к админ-панели.")
            return
        ctrl = build_admin_view(page, on_show_delete_topics=show_delete_topics_view)
        set_content(ctrl)

    def show_delete_topics_view(e=None):
        if not is_admin:
            show_alert(page, "Доступ ограничен", "У вас нет прав для доступа к этой функции.")
            return
        ctrl = build_delete_topics_view(page, on_back=lambda: show_admin_view(None))
        set_content(ctrl)

    load_topics()
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT login FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
        if row:
            current_username[0] = row[0]
        cur.close()
        conn.close()
    except Exception:
        pass

    topbar = ft.Container(
        content=ft.Row(
            controls=[
                ft.Row(controls=[
                    ft.Text("Python Dojo", size=18, weight=ft.FontWeight.BOLD, color=TEXT_LIGHT)
                ], spacing=10),
                ft.Container(expand=True),
                ft.ElevatedButton(
                    content=ft.Row(controls=[ft.Icon(ft.Icons.HOME_ROUNDED, size=16), ft.Text("Темы", size=13)],
                                   spacing=6, tight=True),
                    on_click=lambda e: show_themes_screen(), bgcolor=ACCENT_BLUE, color=WHITE,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
                ft.ElevatedButton(
                    content=ft.Row(controls=[ft.Icon(ft.Icons.PERSON_ROUNDED, size=16), ft.Text("Профиль", size=13)],
                                   spacing=6, tight=True),
                    on_click=show_profile_view, bgcolor=ACCENT_PURPLE, color=WHITE,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
                ft.ElevatedButton(content=ft.Row(
                    controls=[ft.Icon(ft.Icons.LEADERBOARD_ROUNDED, size=16), ft.Text("Рейтинг", size=13)], spacing=6,
                    tight=True),
                                  on_click=show_leaderboard_view, bgcolor=ACCENT_ORANGE, color=WHITE,
                                  style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
                ft.ElevatedButton(content=ft.Row(
                    controls=[ft.Icon(ft.Icons.WORKSPACE_PREMIUM_ROUNDED, size=16), ft.Text("Сертификаты", size=13)],
                    spacing=6, tight=True),
                                  on_click=show_certificate_view, bgcolor=ACCENT_TEAL, color=WHITE,
                                  style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
                ft.ElevatedButton(content=ft.Row(controls=[ft.Icon(ft.Icons.ADMIN_PANEL_SETTINGS_ROUNDED, size=16),
                                                           ft.Text("Админ-панель", size=13)], spacing=6, tight=True),
                                  on_click=show_admin_view, bgcolor="#636e72", color=WHITE,
                                  style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))),
            ],
            spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=BG_DARK, padding=ft.padding.symmetric(horizontal=20, vertical=10),
        shadow=ft.BoxShadow(blur_radius=12, color=ft.Colors.with_opacity(0.3, ft.Colors.BLACK), offset=ft.Offset(0, 2)),
    )
    main_content = ft.Container(ref=content_area, expand=True, bgcolor=BG_PAGE)
    page_layout = ft.Column(controls=[topbar, main_content], spacing=0, expand=True)

    def _init(e=None):
        show_themes_screen()

    page.on_resized = _init
    return page_layout


def build_register_view(page: ft.Page, on_back):
    login_field = ft.TextField(label="Придумайте логин", border_radius=14, bgcolor=WHITE, width=320)
    fio_field = ft.TextField(label="ФИО (опционально)", border_radius=14, bgcolor=WHITE, width=320)
    pass_field = ft.TextField(label="Пароль", password=True, can_reveal_password=True, border_radius=14, bgcolor=WHITE,
                              width=320)
    pass2_field = ft.TextField(label="Повторите пароль", password=True, can_reveal_password=True, border_radius=14,
                               bgcolor=WHITE, width=320)
    admin_code_field = ft.TextField(label="Код администратора (опционально)", password=True, can_reveal_password=True,
                                    border_radius=14, bgcolor=WHITE, width=320, hint_text="Код для прав админа")

    def do_register(e):
        login = login_field.value.strip() if login_field.value else ""
        fio = fio_field.value.strip() if fio_field.value else None
        pwd = pass_field.value or ""
        pwd2 = pass2_field.value or ""
        admin_code = admin_code_field.value.strip() if admin_code_field.value else None
        if not login or not pwd:
            show_alert(page, "Ошибка", "Заполните все обязательные поля!")
            return
        if pwd != pwd2:
            show_alert(page, "Ошибка", "Пароли не совпадают!")
            return
        is_admin = False
        if admin_code:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM admin_codes WHERE code = %s", (admin_code,))
            if cur.fetchone():
                is_admin = True
            else:
                show_alert(page, "Ошибка", "Неверный код администратора!")
                cur.close()
                conn.close()
                return
            cur.close()
            conn.close()
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE login = %s", (login,))
        if cur.fetchone():
            show_alert(page, "Ошибка", "Пользователь с таким логином уже существует!")
            cur.close()
            conn.close()
            return
        try:
            cur.execute("INSERT INTO users (login, password, fio, is_admin) VALUES (%s, %s, %s, %s)",
                        (login, pwd, fio if fio else None, is_admin))
            conn.commit()
            msg = "Вы успешно зарегистрированы!"
            if is_admin:
                msg += "\nВам предоставлены права администратора."
            show_alert(page, "Успех", msg + "\nТеперь вы можете войти.", on_close=on_back)
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось зарегистрироваться:\n{ex}")
        finally:
            cur.close()
            conn.close()

    # === ИСПРАВЛЕНИЕ: используем resource_path ===
    logo_src = resource_path("logo.png")

    return ft.Column(
        controls=[
            ft.Container(expand=True),
            ft.Container(
                content=ft.Column(controls=[
                    ft.Image(src=logo_src, width=180, height=180, fit="contain"),  # ← ИСПРАВЛЕНО
                    ft.Text("Регистрация", size=24, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                    login_field, fio_field, pass_field, pass2_field, admin_code_field,
                    ft.ElevatedButton("Зарегистрироваться", on_click=do_register, bgcolor=ACCENT_GREEN, color=WHITE,
                                      width=320, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=16))),
                    ft.TextButton("Назад ко входу", on_click=lambda e: on_back()),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                bgcolor=WHITE, padding=40, border_radius=20,
                shadow=ft.BoxShadow(blur_radius=20, color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK)),
                width=420,
            ),
            ft.Container(expand=True),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER, expand=True,
    )


def build_login_view(page: ft.Page, on_login_success, on_register):
    login_field = ft.TextField(label="Логин", border_radius=14, bgcolor=WHITE, width=320)
    pass_field = ft.TextField(label="Пароль", password=True, can_reveal_password=True, border_radius=14, bgcolor=WHITE,
                              width=320)

    def do_login(e):
        login = login_field.value.strip() if login_field.value else ""
        password = pass_field.value or ""
        if not login or not password:
            show_alert(page, "Ошибка", "Заполните все поля!")
            return
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, is_admin FROM users WHERE login = %s AND password = %s", (login, password))
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            on_login_success(user[0], user[1])
        else:
            show_alert(page, "Ошибка", "Неверный логин или пароль!")

    # === ИСПРАВЛЕНИЕ: используем resource_path ===
    logo_src = resource_path("logo.png")

    return ft.Column(
        controls=[
            ft.Container(expand=True),
            ft.Container(
                content=ft.Column(controls=[
                    ft.Image(src=logo_src, width=180, height=180, fit="contain"),  # ← ИСПРАВЛЕНО
                    ft.Text("Вход", size=28, weight=ft.FontWeight.BOLD, color="#2c3e50",
                            text_align=ft.TextAlign.CENTER),
                    ft.Divider(height=10),
                    login_field, pass_field,
                    ft.ElevatedButton("Войти", on_click=do_login, bgcolor=ACCENT_BLUE, color=WHITE,
                                      width=320, style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=16))),
                    ft.TextButton("Создать аккаунт", on_click=lambda e: on_register()),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
                bgcolor=WHITE, padding=40, border_radius=20,
                shadow=ft.BoxShadow(blur_radius=20, color=ft.Colors.with_opacity(0.15, ft.Colors.BLACK)),
                width=420,
            ),
            ft.Container(expand=True),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER, expand=True,
    )


def main(page: ft.Page):
    page.title = "Python Dojo - Образовательная платформа"
    page.bgcolor = BG_PAGE
    page.window.width = 1300
    page.window.height = 800
    page.window.min_width = 900
    page.window.min_height = 600
    page.fonts = {}
    page.padding = 0

    def show_login():
        page.controls.clear()
        page.add(build_login_view(page, on_login_success=show_main, on_register=show_register))
        page.update()

    def show_register():
        page.controls.clear()
        page.add(build_register_view(page, on_back=show_login))
        page.update()

    def show_main(user_id: int, is_admin: bool):
        page.controls.clear()
        main_view = build_main_view(page, user_id, is_admin, on_logout=show_login)
        page.add(main_view)
        page.update()
        if page.on_resized:
            page.on_resized(None)

    show_login()


ft.app(target=main)
