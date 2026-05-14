from utils import create_database, create_tables, fill_data
from db_manager import DBManager


def main():
    print("Добро пожаловать в программу работы с вакансиями hh.ru!")

    # Шаг 1: создание БД и таблиц
    create_database()
    create_tables()

    # Шаг 2: заполнение данными (выполняется один раз)
    print("\nНачинаем загрузку данных с hh.ru...")
    fill_data()
    print("Загрузка завершена.\n")

    # Шаг 3: работа с DBManager
    db = DBManager()
    try:
        while True:
            print("\nВыберите действие:")
            print("1 - Список компаний и количество вакансий")
            print("2 - Список всех вакансий")
            print("3 - Средняя зарплата по вакансиям")
            print("4 - Вакансии с зарплатой выше средней")
            print("5 - Поиск вакансий по ключевому слову")
            print("0 - Выход")
            choice = input("Ваш выбор: ").strip()

            if choice == '1':
                companies = db.get_companies_and_vacancies_count()
                if not companies:
                    print("Нет данных.")
                for name, count in companies:
                    print(f"{name}: {count} вакансий")

            elif choice == '2':
                vacancies = db.get_all_vacancies()
                if not vacancies:
                    print("Нет данных.")
                for name, title, salary, url in vacancies:
                    salary_str = f"{salary} руб." if salary else "не указана"
                    print(f"{name}: {title} - {salary_str}")
                    print(f"   {url}\n")

            elif choice == '3':
                avg = db.get_avg_salary()
                print(f"Средняя зарплата: {avg} руб.")

            elif choice == '4':
                high_vac = db.get_vacancies_with_higher_salary()
                if not high_vac:
                    print("Нет вакансий с зарплатой выше средней.")
                else:
                    print("Вакансии с зарплатой выше средней:")
                    for name, title, salary, url in high_vac:
                        print(f"{name}: {title} - {salary} руб. -> {url}")

            elif choice == '5':
                keyword = input("Введите ключевое слово (например, python): ").strip()
                found = db.get_vacancies_with_keyword(keyword)
                if not found:
                    print("Ничего не найдено.")
                else:
                    print(f"Найдено {len(found)} вакансий:")
                    for name, title, salary, url in found:
                        salary_str = f"{salary} руб." if salary else "не указана"
                        print(f"{name}: {title} - {salary_str}")
                        print(f"   {url}\n")

            elif choice == '0':
                print("До свидания!")
                break
            else:
                print("Неверный выбор, попробуйте снова.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
