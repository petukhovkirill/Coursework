import flet as ft
from db import get_db_connection
from utils import (
    show_alert, show_confirm, run_code_safely, generate_certificate_pdf
)

# === Цвета панелей ===
BG_DARK = "#3a5a6a"
BG_DARK2 = "#4a6a7a"
BG_DARKER = "#2a404a"
ACCENT_BLUE = "#2980b9"
ACCENT_GREEN = "#27ae60"
ACCENT_ORANGE = "#e67e22"
ACCENT_PURPLE = "#8e44ad"
ACCENT_RED = "#e74c3c"
ACCENT_TEAL = "#16a085"
TEXT_LIGHT = "#ecf0f1"
TEXT_GREY = "#bdc3c7"
TEXT_MUTED = "#95a5a6"
WHITE = "#ffffff"
BG_PAGE = "#f5f6fa"


def build_theory_step(step: dict, on_next, on_prev, on_back_to_themes, on_skip):
    return ft.Column(
        controls=[
            ft.TextButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED, size=14, color=ACCENT_BLUE),
                        ft.Text("Вернуться к списку тем", size=13, color=ACCENT_BLUE),
                    ],
                    spacing=4,
                    tight=True,
                ),
                on_click=lambda e: on_back_to_themes(),
            ),
            ft.Text(step["title"], size=22, weight=ft.FontWeight.BOLD, color=ACCENT_BLUE),
            ft.Container(
                content=ft.Text("Теория", color="#0c5460", size=13),
                bgcolor="#d1ecf1",
                padding=ft.padding.symmetric(horizontal=16, vertical=6),
                border_radius=15,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            step.get("theory_content", ""),
                            size=13,
                            font_family="monospace",
                            selectable=True,
                        )
                    ],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                ),
                bgcolor="#f8f9fa",
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                expand=True,
                width=float("inf"),
            ),
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Назад",
                        on_click=lambda e: on_prev(),
                        bgcolor="#6c757d", color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                    ft.Container(expand=True),
                    ft.ElevatedButton(
                        "Далее",
                        on_click=lambda e: on_next(),
                        bgcolor=ACCENT_BLUE, color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                ]
            ),
        ],
        spacing=15,
        expand=True,
    )


def build_quiz_step(page: ft.Page, step: dict, user_id: int,
                    on_next, on_prev, mark_completed, on_back_to_themes, on_skip):
    question = step.get("question", "")
    options = step.get("options", [])
    correct_option = step.get("correct_option", 1)

    rg = ft.RadioGroup(
        content=ft.Column(
            controls=[
                ft.Radio(value=str(opt["num"]), label=f"  {opt['text']}")
                for opt in options
            ],
            spacing=5,
        ),
        value=None,
    )

    quiz_control = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(question, size=14, weight=ft.FontWeight.BOLD),
                rg,
            ],
            spacing=8,
        ),
        bgcolor=WHITE,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, "#dee2e6"),
        width=float("inf"),
    ) if options else ft.Text(
        "Варианты ответа для этого теста ещё не добавлены.",
        italic=True, color=TEXT_MUTED, size=13,
    )

    def check_quiz(e):
        if not options:
            mark_completed(step["step_id"])
            on_next()
            return

        selected = rg.value
        if selected is None:
            show_alert(page, "Ошибка", "Вы не выбрали ответ.")
            return

        selected_id = int(selected)
        is_correct = (selected_id == correct_option)

        if is_correct:
            mark_completed(step["step_id"])
            show_alert(page, "Отлично!", "Верный ответ! Переходим дальше.", on_close=on_next)
        else:
            show_alert(page, "Неверно", "Ответ неправильный. Попробуйте ещё раз!")

    return ft.Column(
        controls=[
            ft.TextButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED, size=14, color=ACCENT_BLUE),
                        ft.Text("Вернуться к списку тем", size=13, color=ACCENT_BLUE),
                    ],
                    spacing=4,
                    tight=True,
                ),
                on_click=lambda e: on_back_to_themes(),
            ),
            ft.Text(step["title"], size=22, weight=ft.FontWeight.BOLD, color=ACCENT_BLUE),
            ft.Container(
                content=ft.Text("Тест", color="#856404", size=13),
                bgcolor="#fff3cd",
                padding=ft.padding.symmetric(horizontal=16, vertical=6),
                border_radius=15,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[quiz_control],
                    spacing=15,
                    scroll=ft.ScrollMode.AUTO,
                ),
                expand=True,
                width=float("inf"),
                padding=ft.padding.only(right=8),
            ),
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Назад",
                        on_click=lambda e: on_prev(),
                        bgcolor="#6c757d", color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                    ft.Container(expand=True),
                    ft.ElevatedButton(
                        "Пропустить",
                        on_click=lambda e: on_skip(),
                        bgcolor="#ffc107", color="#212529",
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                    ft.ElevatedButton(
                        "Проверить ответ",
                        on_click=check_quiz,
                        bgcolor="#17a2b8", color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                ]
            ),
        ],
        spacing=15,
        expand=True,
    )


def build_task_step(
        page: ft.Page, step: dict, user_id: int,
        on_next, on_prev, mark_completed, mark_skipped, on_back_to_themes, on_skip
):
    test_cases = step.get("test_cases", [])

    code_field = ft.TextField(
        multiline=True,
        min_lines=10,
        max_lines=20,
        hint_text="Напишите ваш код здесь...",
        text_style=ft.TextStyle(font_family="monospace", size=13, color="#d4d4d4"),
        bgcolor="#1e1e1e",
        border_color="#555",
        focused_border_color="#2980b9",
        border_radius=14,
        expand=True,
    )

    result_container = ft.Ref[ft.Container]()
    result_text = ft.Ref[ft.Text]()

    def submit_code(e):
        code = code_field.value.strip() if code_field.value else ""
        if not code:
            show_alert(page, "Ошибка", "Поле кода пустое!")
            return

        if not test_cases:
            result_text.current.value = "Тестов нет — решение принято."
            result_container.current.bgcolor = "#d4edda"
            result_container.current.border = ft.border.all(1, "#c3e6cb")
            result_container.current.visible = True
            page.update()
            mark_completed(step["step_id"])
            show_alert(page, "Успех!", "Решение принято! Переходим дальше.", on_close=on_next)
            return

        all_passed = True
        results_text = []
        total = len(test_cases)
        passed = 0

        for i, case in enumerate(test_cases, 1):
            inp = case["input"]
            expected = case["output"].strip()
            actual = run_code_safely(code, inp).strip()
            ok = (actual == expected)
            if ok:
                passed += 1
                results_text.append(f"  Тест {i}: ✓ Пройден")
            else:
                all_passed = False
                results_text.append(
                    f"  Тест {i}: ✗ Провален\n"
                    f"      Вход:     {repr(inp)}\n"
                    f"      Ожидание: {repr(expected)}\n"
                    f"      Выход:    {repr(actual)}"
                )

        header = f"Результат: {passed}/{total} тестов пройдено\n"
        result_text.current.value = header + "\n".join(results_text)
        result_container.current.visible = True

        if all_passed:
            result_container.current.bgcolor = "#d4edda"
            result_container.current.border = ft.border.all(1, "#c3e6cb")
            mark_completed(step["step_id"])
            page.update()
            show_alert(page, "Отлично!", f"Задача решена!", on_close=on_next)
        else:
            result_container.current.bgcolor = "#f8d7da"
            result_container.current.border = ft.border.all(1, "#f5c6cb")
            page.update()

    result_ctrl = ft.Container(
        ref=result_container,
        content=ft.Text(ref=result_text, value="", size=12, font_family="monospace", selectable=True),
        bgcolor="#f8f9fa",
        padding=12,
        border_radius=14,
        border=ft.border.all(1, "#dee2e6"),
        visible=False,
        width=float("inf"),
    )

    return ft.Column(
        controls=[
            ft.TextButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED, size=14, color=ACCENT_BLUE),
                        ft.Text("Вернуться к списку тем", size=13, color=ACCENT_BLUE),
                    ],
                    spacing=4,
                    tight=True,
                ),
                on_click=lambda e: on_back_to_themes(),
            ),
            ft.Text(step["title"], size=22, weight=ft.FontWeight.BOLD, color=ACCENT_BLUE),
            ft.Container(
                content=ft.Text("Задача", color="#155724", size=13),
                bgcolor="#d4edda",
                padding=ft.padding.symmetric(horizontal=16, vertical=6),
                border_radius=15,
            ),
            ft.Container(
                content=ft.Text(
                    step.get("task_description", "Описание отсутствует."),
                    size=13, selectable=True,
                ),
                bgcolor="#f1f8ff",
                padding=15,
                border_radius=16,
                border=ft.border.all(1, "#cfe2ff"),
                width=float("inf"),
            ),
            ft.Text("Ваш код:", size=14, weight=ft.FontWeight.BOLD),
            code_field,
            result_ctrl,
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Назад",
                        on_click=lambda e: on_prev(),
                        bgcolor="#6c757d", color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                    ft.Container(expand=True),
                    ft.ElevatedButton(
                        "Пропустить",
                        on_click=lambda e: on_skip(),
                        bgcolor="#ffc107", color="#212529",
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                    ft.ElevatedButton(
                        "Проверить решение",
                        on_click=submit_code,
                        bgcolor=ACCENT_GREEN, color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=14)),
                    ),
                ]
            ),
        ],
        spacing=12,
        expand=True,
    )


def build_profile_view(page: ft.Page, user_id: int, is_admin: bool, on_progress_reset, on_logout):
    login_text = ft.Text("Логин: ", size=14)
    fio_text = ft.Text("ФИО: ", size=14)
    role_text = ft.Text("Роль: ", size=14)
    reg_text = ft.Text("Дата регистрации: ", size=14)

    total_steps_text = ft.Text("Пройдено шагов: 0/0", size=14)
    progress_bar = ft.ProgressBar(value=0, color=ACCENT_GREEN, bgcolor="#e9ecef", height=7, border_radius=4)
    progress_label = ft.Text("0%", size=12, color=ACCENT_GREEN, weight=ft.FontWeight.BOLD)

    def load_data():
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT login, fio, is_admin, created_at FROM users WHERE id = %s",
            (user_id,)
        )
        row = cur.fetchone()
        if row:
            login_text.value = f"Логин: {row[0]}"
            fio_text.value = f"ФИО: {row[1] if row[1] else 'Не указано'}"
            role_text.value = f"Роль: {'Администратор' if row[2] else 'Пользователь'}"
            try:
                created = row[3].strftime("%d.%m.%Y %H:%M") if row[3] else "Неизвестно"
                reg_text.value = f"Дата регистрации: {created}"
            except Exception:
                reg_text.value = "Дата регистрации: Неизвестно"

        cur.execute("SELECT COUNT(*) FROM topic_steps")
        total = cur.fetchone()[0]

        cur.execute(
            "SELECT COUNT(*) FROM user_progress WHERE id_user = %s",
            (user_id,)
        )
        completed = cur.fetchone()[0]

        total_steps_text.value = f"Пройдено шагов: {completed}/{total}"

        pct = int(completed / total * 100) if total > 0 else 0
        progress_bar.value = pct / 100
        progress_label.value = f"{pct}%"

        cur.close()
        conn.close()
        page.update()

    def do_reset():
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM user_progress WHERE id_user = %s", (user_id,))
        conn.commit()
        cur.close()
        conn.close()
        show_alert(page, "Готово", "Прогресс успешно сброшен.")
        load_data()
        on_progress_reset()

    def confirm_reset(e):
        show_confirm(
            page,
            "Подтверждение",
            "Вы уверены, что хотите сбросить весь прогресс?\n"
            "Это действие удалит прогресс по всем шагам.\n"
            "Отменить будет невозможно.",
            on_yes=do_reset,
        )

    def confirm_logout(e):
        show_confirm(
            page,
            "Выход из аккаунта",
            "Вы уверены, что хотите выйти из аккаунта?",
            on_yes=on_logout,
        )

    load_data()

    return ft.Column(
        controls=[
            ft.Text("Профиль пользователя", size=24, weight=ft.FontWeight.BOLD, color="#2c3e50"),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Информация", size=16, weight=ft.FontWeight.BOLD),
                        login_text,
                        fio_text,
                        role_text,
                        reg_text,
                    ],
                    spacing=8,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                width=float("inf"),
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Статистика", size=16, weight=ft.FontWeight.BOLD),
                        total_steps_text,
                        progress_bar,
                        progress_label,
                    ],
                    spacing=8,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                width=float("inf"),
            ),
            ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Сбросить прогресс",
                        on_click=confirm_reset,
                        bgcolor=ACCENT_RED, color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=16)),
                    ),
                    ft.Container(expand=True),
                    ft.ElevatedButton(
                        "Выйти из аккаунта",
                        on_click=confirm_logout,
                        bgcolor=BG_DARK2, color=WHITE,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=16)),
                    ),
                ],
            ),
        ],
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def build_leaderboard_view(page: ft.Page, user_id: int):
    user_place_text = ft.Text("", size=16, weight=ft.FontWeight.BOLD, color=ACCENT_BLUE)

    lb_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Место", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Логин", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("ФИО", weight=ft.FontWeight.BOLD)),
            ft.DataColumn(ft.Text("Пройденные шаги", weight=ft.FontWeight.BOLD), numeric=True),
        ],
        rows=[],
        border=ft.border.all(1, "#dee2e6"),
        border_radius=12,
        vertical_lines=ft.border.BorderSide(1, "#dee2e6"),
        horizontal_lines=ft.border.BorderSide(1, "#dee2e6"),
        column_spacing=40,
        expand=True,
    )

    def load_data():
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT u.id, u.login, COALESCE(u.fio, '-'), COUNT(up.id) AS solved
            FROM users u
            LEFT JOIN user_progress up ON u.id = up.id_user
            GROUP BY u.id, u.login, u.fio
            ORDER BY solved DESC
        """)
        leaders = cur.fetchall()
        cur.close()
        conn.close()

        lb_table.rows.clear()
        medal_colors = ["#ffd700", "#c0c0c0", "#cd7f32"]
        my_place = 0

        for idx, (uid, login, fio, solved) in enumerate(leaders):
            if uid == user_id:
                my_place = idx + 1
            place_str = f"#{idx + 1}"
            cell_bg = medal_colors[idx] if idx < 3 else None
            is_me = (uid == user_id)

            text_color = None
            row_bg = "#d4edda" if is_me else None

            def make_cell(content, bg=None):
                if bg:
                    return ft.DataCell(
                        ft.Container(content=content, bgcolor=bg, padding=ft.padding.all(4), border_radius=4)
                    )
                return ft.DataCell(content)

            lb_table.rows.append(
                ft.DataRow(
                    cells=[
                        make_cell(
                            ft.Text(place_str, size=13, weight=ft.FontWeight.BOLD, color=text_color),
                            bg=cell_bg
                        ),
                        make_cell(
                            ft.Text(login, size=13, weight=ft.FontWeight.BOLD, color=text_color),
                            bg=row_bg if is_me else None
                        ),
                        make_cell(
                            ft.Text(fio, size=13, color=text_color),
                            bg=row_bg if is_me else None
                        ),
                        make_cell(
                            ft.Text(str(solved), size=13, color=text_color),
                            bg=row_bg if is_me else None
                        ),
                    ]
                )
            )

        if my_place > 0:
            user_place_text.value = f"Вы на {my_place}-м месте"
        else:
            user_place_text.value = "Вы ещё не в рейтинге"

        page.update()

    load_data()

    return ft.Column(
        controls=[
            ft.Text("Таблица лидеров", size=24, weight=ft.FontWeight.BOLD, color="#2c3e50"),
            user_place_text,
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[lb_table],
                            expand=True,
                        ),
                    ],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                ),
                bgcolor=WHITE,
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                expand=True,
                width=float("inf"),
            ),
        ],
        spacing=20,
        expand=True,
    )


def build_certificate_view(page: ft.Page, user_id: int, on_back):
    topics_list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT login, fio FROM users WHERE id = %s", (user_id,))
    row = cur.fetchone()
    username = row[0] if row else "Пользователь"
    user_fio = row[1] if row and row[1] else None

    cur.execute(
        """SELECT t.id, t.name, COUNT(ts.id) AS total, COUNT(up.id) AS done
           FROM topics t
           JOIN topic_steps ts ON ts.id_theme = t.id
           LEFT JOIN user_progress up ON up.id_step = ts.id AND up.id_user = %s
           GROUP BY t.id, t.name
           ORDER BY t.id""",
        (user_id,)
    )
    all_topics = cur.fetchall()
    cur.close()
    conn.close()

    completed_topics = [(tid, name, total, done) for tid, name, total, done in all_topics if
                        done == total and total > 0]

    def generate_certificate(topic_id: int, topic_title: str):
        try:
            filepath = generate_certificate_pdf(user_id, username, page, topic_id, topic_title, user_fio)
            show_alert(page, "Сертификат создан", f"Сертификат сохранён:\n{filepath}")
        except Exception as ex:
            show_alert(page, "Ошибка", f"Не удалось создать сертификат:\n{ex}")

    if not completed_topics:
        topics_list.controls.append(
            ft.Container(
                content=ft.Text(
                    "Вы ещё не завершили ни одной темы полностью.\nПройдите тему на 100%, чтобы получить сертификат.",
                    size=14, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                padding=40,
                width=float("inf"),
            )
        )
    else:
        for topic_id, name, total, done in completed_topics:
            def make_click_handler(tid, t):
                def handler(e):
                    generate_certificate(tid, t)

                return handler

            topics_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.CHECK_CIRCLE, color=ACCENT_GREEN, size=28),
                            ft.Column(
                                controls=[
                                    ft.Text(name, size=15, weight=ft.FontWeight.BOLD, color="#2c3e50"),
                                    ft.Text(f"Пройдено: {done} из {total} шагов", size=12, color=TEXT_MUTED),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.ElevatedButton(
                                "Получить",
                                on_click=make_click_handler(topic_id, name),
                                bgcolor=ACCENT_TEAL, color=WHITE,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                            ),
                        ],
                        spacing=12,
                    ),
                    padding=ft.padding.symmetric(horizontal=20, vertical=14),
                    border_radius=14,
                    bgcolor=WHITE,
                    border=ft.border.all(2, ACCENT_GREEN),
                )
            )

    return ft.Column(
        controls=[
            ft.TextButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED, size=14, color=ACCENT_BLUE),
                        ft.Text("Назад", size=13, color=ACCENT_BLUE),
                    ],
                    spacing=4,
                    tight=True,
                ),
                on_click=lambda e: on_back(),
            ),
            ft.Text("Сертификаты", size=24, weight=ft.FontWeight.BOLD, color="#2c3e50"),
            ft.Text(
                "Выберите завершённую тему для получения сертификата",
                size=13, color=TEXT_MUTED,
            ),
            ft.Container(
                content=topics_list,
                bgcolor=BG_PAGE,
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                expand=True,
            ),
        ],
        spacing=20,
        expand=True,
    )


def build_delete_topics_view(page: ft.Page, on_back):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM topics ORDER BY id")
    topics = cur.fetchall()
    cur.close()
    conn.close()

    topics_list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)

    if not topics:
        topics_list.controls.append(
            ft.Container(
                content=ft.Text("Тем пока нет в базе данных.",
                                size=14, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                padding=40,
                width=float("inf"),
            )
        )
    else:
        def do_delete_topic(topic_id: int, topic_name: str):
            conn = get_db_connection()
            cur = conn.cursor()
            try:
                cur.execute(
                    """DELETE FROM user_progress WHERE id_step IN (
                        SELECT id FROM topic_steps WHERE id_theme = %s
                    )""",
                    (topic_id,)
                )
                cur.execute(
                    """DELETE FROM test_cases WHERE id_task IN (
                        SELECT id FROM tasks WHERE id_step IN (
                            SELECT id FROM topic_steps WHERE id_theme = %s
                        )
                    )""",
                    (topic_id,)
                )
                cur.execute(
                    """DELETE FROM test_options WHERE test_id IN (
                        SELECT id FROM tests WHERE id_step IN (
                            SELECT id FROM topic_steps WHERE id_theme = %s
                        )
                    )""",
                    (topic_id,)
                )
                cur.execute("DELETE FROM theory WHERE id_step IN (SELECT id FROM topic_steps WHERE id_theme = %s)",
                            (topic_id,))
                cur.execute("DELETE FROM tests WHERE id_step IN (SELECT id FROM topic_steps WHERE id_theme = %s)",
                            (topic_id,))
                cur.execute("DELETE FROM tasks WHERE id_step IN (SELECT id FROM topic_steps WHERE id_theme = %s)",
                            (topic_id,))
                cur.execute("DELETE FROM topic_steps WHERE id_theme = %s", (topic_id,))
                cur.execute("DELETE FROM topics WHERE id = %s", (topic_id,))
                conn.commit()
                show_alert(page, "Удалено", f"Тема «{topic_name}» успешно удалена.", on_close=on_back)
            except Exception as ex:
                conn.rollback()
                show_alert(page, "Ошибка", f"Не удалось удалить тему:\n{ex}")
            finally:
                cur.close()
                conn.close()

        for topic_id, name in topics:
            def make_delete_handler(tid, t):
                def handler(e):
                    show_confirm(
                        page,
                        "Подтверждение удаления",
                        f"Вы уверены, что хотите удалить тему «{t}»?\n\n"
                        "Это действие удалит:\n"
                        "• Все шаги темы\n"
                        "• Теорию, тесты и задачи\n"
                        "• Прогресс пользователей по этой теме\n\n"
                        "Отменить будет невозможно.",
                        on_yes=lambda: do_delete_topic(tid, t),
                    )

                return handler

            topics_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, color=ACCENT_RED, size=28),
                            ft.Column(
                                controls=[
                                    ft.Text(name, size=15, weight=ft.FontWeight.BOLD, color="#2c3e50"),
                                    ft.Text("Нажмите для удаления", size=11, color=TEXT_MUTED),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.ElevatedButton(
                                "Удалить",
                                on_click=make_delete_handler(topic_id, name),
                                bgcolor=ACCENT_RED, color=WHITE,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                            ),
                        ],
                        spacing=12,
                    ),
                    padding=ft.padding.symmetric(horizontal=20, vertical=14),
                    border_radius=14,
                    bgcolor=WHITE,
                    border=ft.border.all(2, ACCENT_RED),
                )
            )

    return ft.Column(
        controls=[
            ft.TextButton(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ARROW_BACK_IOS_NEW_ROUNDED, size=14, color=ACCENT_BLUE),
                        ft.Text("Назад", size=13, color=ACCENT_BLUE),
                    ],
                    spacing=4,
                    tight=True,
                ),
                on_click=lambda e: on_back(),
            ),
            ft.Text("Удаление тем", size=24, weight=ft.FontWeight.BOLD, color="#2c3e50"),
            ft.Text(
                "Выберите тему для полного удаления из базы данных",
                size=13, color=TEXT_MUTED,
            ),
            ft.Container(
                content=topics_list,
                bgcolor=BG_PAGE,
                padding=20,
                border_radius=16,
                border=ft.border.all(1, "#dee2e6"),
                expand=True,
            ),
        ],
        spacing=20,
        expand=True,
    )
