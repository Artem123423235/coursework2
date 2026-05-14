import psycopg2
from config import DB_CONFIG
from api_hh import HHAPI


def create_database():
    """Создаёт базу данных, если её нет."""
    conn = psycopg2.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database='postgres'  # подключаемся к стандартной БД
    )
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_CONFIG['database']}'")
    exists = cursor.fetchone()
    if not exists:
        cursor.execute(f"CREATE DATABASE {DB_CONFIG['database']}")
        print(f'База данных {DB_CONFIG["database"]} создана.')
    else:
        print(f'База данных {DB_CONFIG["database"]} уже существует.')
    cursor.close()
    conn.close()


def create_tables():
    """Создаёт таблицы employers и vacancies."""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            id SERIAL PRIMARY KEY,
            hh_id INTEGER UNIQUE NOT NULL,
            name VARCHAR(255) NOT NULL,
            description TEXT,
            site_url VARCHAR(255),
            logo_url VARCHAR(255)
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vacancies (
            id SERIAL PRIMARY KEY,
            employer_id INTEGER NOT NULL REFERENCES employers(id),
            hh_id INTEGER UNIQUE NOT NULL,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            salary_from INTEGER,
            salary_to INTEGER,
            currency VARCHAR(10),
            url VARCHAR(255) NOT NULL,
            published_at TIMESTAMP
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print('Таблицы созданы.')


def fill_data():
    """Заполняет таблицы данными о 10 компаниях и их вакансиях с hh.ru."""
    # Список ID компаний (можно выбрать любые 10+ интересных)
    employer_ids = [
        3529,   # Сбер
        80,     # Альфа-Банк
        106,    # Яндекс
        1740,   # VK
        78638,  # Тинькофф
        87021,  # Wildberries
        3776,   # Ozon
        8458,   # 2ГИС
        1122462, # Avito
        4934,   # Ростелеком
    ]

    hh = HHAPI()
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Получаем работодателей и вставляем
    employers = hh.get_employers(employer_ids)
    for emp in employers:
        cursor.execute("""
            INSERT INTO employers (hh_id, name, description, site_url, logo_url)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (hh_id) DO NOTHING
            RETURNING id;
        """, (
            emp.get('id'),
            emp.get('name'),
            emp.get('description', ''),
            emp.get('site_url'),
            emp.get('logo_urls', {}).get('original', '') if emp.get('logo_urls') else ''
        ))
        employer_db_id = cursor.fetchone()
        if employer_db_id:
            # Получаем вакансии
            vacancies = hh.get_all_vacancies_for_employer(emp['id'])
            for vac in vacancies:
                salary = vac.get('salary') or {}
                cursor.execute("""
                    INSERT INTO vacancies (employer_id, hh_id, title, description,
                                           salary_from, salary_to, currency, url, published_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (hh_id) DO NOTHING;
                """, (
                    employer_db_id[0],
                    vac['id'],
                    vac.get('name'),
                    vac.get('snippet', {}).get('requirement', ''),
                    salary.get('from'),
                    salary.get('to'),
                    salary.get('currency'),
                    vac.get('alternate_url'),
                    vac.get('published_at')
                ))
    conn.commit()
    cursor.close()
    conn.close()
    print('Данные загружены.')
