import psycopg2
from config import DB_CONFIG
from typing import List, Tuple, Any, Optional


class DBManager:
    """Класс для управления данными в БД PostgreSQL."""

    def __init__(self):
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.cursor = self.conn.cursor()

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """Получает список всех компаний и количество вакансий у каждой."""
        query = """
        SELECT e.name, COUNT(v.id) AS vacancy_count
        FROM employers e
        LEFT JOIN vacancies v ON e.id = v.employer_id
        GROUP BY e.name
        ORDER BY vacancy_count DESC;
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_all_vacancies(self) -> List[Tuple[str, str, Optional[int], str]]:
        """Получает список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию."""
        query = """
        SELECT e.name, v.title, v.salary_from, v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
        ORDER BY e.name, v.title;
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям (учитываются только с salary_from)."""
        query = "SELECT AVG(salary_from) FROM vacancies WHERE salary_from IS NOT NULL;"
        self.cursor.execute(query)
        result = self.cursor.fetchone()[0]
        return round(result, 2) if result else 0.0

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, int, str]]:
        """Получает список всех вакансий, у которых зарплата выше средней."""
        avg = self.get_avg_salary()
        query = """
        SELECT e.name, v.title, v.salary_from, v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
        WHERE v.salary_from > %s
        ORDER BY v.salary_from DESC;
        """
        self.cursor.execute(query, (avg,))
        return self.cursor.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, Optional[int], str]]:
        """Получает список всех вакансий, в названии которых содержатся переданные слова."""
        query = """
        SELECT e.name, v.title, v.salary_from, v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
        WHERE LOWER(v.title) LIKE %s
        ORDER BY v.title;
        """
        self.cursor.execute(query, (f'%{keyword.lower()}%',))
        return self.cursor.fetchall()

    def close(self):
        """Закрывает соединение с БД."""
        self.cursor.close()
        self.conn.close()
