import requests
from typing import List, Dict, Any


class HHAPI:
    """Класс для работы с публичным API hh.ru."""

    BASE_URL = 'https://api.hh.ru'

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'HH-User-Agent/1.0',
            'Content-Type': 'application/json'
        })

    def get_employers(self, employer_ids: List[int]) -> List[Dict[str, Any]]:
        """Получение списка работодателей по их ID."""
        employers = []
        for emp_id in employer_ids:
            url = f'{self.BASE_URL}/employers/{emp_id}'
            response = self.session.get(url)
            if response.status_code == 200:
                employers.append(response.json())
            else:
                print(f'Ошибка получения работодателя {emp_id}: {response.status_code}')
        return employers

    def get_vacancies(self, employer_id: int, page: int = 0, per_page: int = 100) -> Dict[str, Any]:
        """Получение вакансий для конкретного работодателя."""
        url = f'{self.BASE_URL}/vacancies'
        params = {
            'employer_id': employer_id,
            'page': page,
            'per_page': per_page,
            'only_with_salary': True  # для получения вакансий с зарплатой
        }
        response = self.session.get(url, params=params)
        if response.status_code == 200:
            return response.json()
        print(f'Ошибка получения вакансий для работодателя {employer_id}: {response.status_code}')
        return {'items': [], 'found': 0}

    def get_all_vacancies_for_employer(self, employer_id: int) -> List[Dict[str, Any]]:
        """Получение всех вакансий работодателя (пагинация)."""
        all_vacancies = []
        page = 0
        while True:
            data = self.get_vacancies(employer_id, page)
            if not data['items']:
                break
            all_vacancies.extend(data['items'])
            if len(all_vacancies) >= data['found']:
                break
            page += 1
        return all_vacancies
