import unittest
from utils import (
    run_code_safely,
    generate_theory_template,
    generate_test_template,
    generate_task_template,
    generate_test_cases_template,
)
from db import get_db_connection


class TestPythonDojo(unittest.TestCase):

    def test_code_execution_print(self):
        """Проверка: программа может выводить текст через print()"""
        result = run_code_safely("print('Hello')", "")
        self.assertIn("Hello", result)

    def test_code_execution_with_input(self):
        """Проверка: программа может читать ввод пользователя"""
        code = "name = input()\nprint('Hi', name)"
        result = run_code_safely(code, "Alice")
        self.assertIn("Hi Alice", result)

    def test_code_execution_timeout(self):
        """Проверка: бесконечный цикл прерывается через 1 секунду"""
        infinite_loop = "while True: pass"
        result = run_code_safely(infinite_loop, "", timeout=1)
        self.assertIn("истекло", result)

    def test_code_execution_error_handling(self):
        """Проверка: ошибки в коде не ломают систему"""
        bad_code = "print(1/0)"  # Деление на ноль
        result = run_code_safely(bad_code, "")
        self.assertIn("error", result.lower())

    def test_theory_template_generation(self):
        """Проверка: создаётся Excel-шаблон для теории"""
        path = generate_theory_template()
        self.assertTrue(path.endswith(".xlsx"))
        print(f"✓ Шаблон теории создан: {path}")

    def test_test_template_generation(self):
        """Проверка: создаётся Excel-шаблон для тестов"""
        path = generate_test_template()
        self.assertTrue(path.endswith(".xlsx"))
        print(f"✓ Шаблон тестов создан: {path}")

    def test_task_template_generation(self):
        """Проверка: создаётся Excel-шаблон для задач"""
        path = generate_task_template()
        self.assertTrue(path.endswith(".xlsx"))
        print(f"✓ Шаблон задач создан: {path}")

    def test_testcases_template_generation(self):
        """Проверка: создаётся Excel-шаблон для тест-кейсов"""
        path = generate_test_cases_template()
        self.assertTrue(path.endswith(".xlsx"))
        print(f"✓ Шаблон тест-кейсов создан: {path}")

    def test_db_topic_crud_cycle(self):
        """Интеграционный тест: полный цикл создания и удаления темы"""
        conn = get_db_connection()
        cur = conn.cursor()
        test_name = "AutoTest_Topic_123"
        try:
            # 1. CREATE: создаём тестовую тему
            cur.execute("INSERT INTO topics (name) VALUES (%s)", (test_name,))
            conn.commit()

            # 2. READ: проверяем, что она действительно записалась
            cur.execute("SELECT id FROM topics WHERE name = %s", (test_name,))
            row = cur.fetchone()
            self.assertIsNotNone(row, "Тема не найдена после создания")
            topic_id = row[0]
            self.assertGreater(topic_id, 0)

            # 3. DELETE: убираем за собой тестовые данные
            cur.execute("DELETE FROM topics WHERE id = %s", (topic_id,))
            conn.commit()
            print(f"✓ CRUD-цикл пройден. Тестовая тема создана и удалена (ID: {topic_id})")
        finally:
            cur.close()
            conn.close()


# Запуск тестов
if __name__ == "__main__":
    print("\n" + "="*50)
    print("ЗАПУСК ТЕСТОВ PYTHON DOJO")
    print("="*50 + "\n")
    unittest.main(verbosity=2)