from services.auth_service import authenticate, register_viewer, create_judge_account
from services import competition_service, participant_service, registration_service, result_service, reference_service
from repositories import (sport_repository, team_repository, judge_repository,
                          registration_repository, competition_repository,
                          participant_repository, result_repository)

def ask_int(prompt):
    try:
        return int(input(prompt).strip())
    except ValueError:
        raise ValueError("Введите целое число")

def show(items, formatter):
    if not items:
        print("Записей пока нет.")
        return
    for item in items:
        print(formatter(item))

def login_screen():
    while True:
        print("\n=== Система учёта результатов соревнований ===")
        print("1. Войти")
        print("2. Зарегистрироваться (роль Viewer)")
        print("0. Выход")
        choice = input("Выбор: ").strip()
        if choice == "0":
            return None
        if choice == "2":
            try:
                login = input("Новый логин: ")
                password = input("Пароль: ")
                register_viewer(login, password)
                print("Регистрация завершена. Теперь войдите.")
            except Exception as exc:
                print("Ошибка:", exc)
            continue
        if choice == "1":
            user = authenticate(input("Логин: "), input("Пароль: "))
            if user:
                print(f"Добро пожаловать, {user.login} ({user.role_name})")
                return user
            print("Неверный логин или пароль.")

def admin_menu(user):
    while True:
        print("\n=== Администратор ===")
        print("1. Список соревнований")
        print("2. Добавить соревнование")
        print("3. Список участников")
        print("4. Добавить участника")
        print("5. Зарегистрировать участника на соревнование")
        print("6. Список видов спорта")
        print("7. Добавить вид спорта")
        print("8. Список команд")
        print("9. Добавить команду")
        print("10. Создать учётную запись судьи")
        print("11. Итоговый протокол")
        print("0. Выйти из аккаунта")
        choice = input("Выбор: ").strip()
        try:
            if choice == "0": break
            elif choice == "1":
                show(competition_service.list_competitions(),
                     lambda x: f"{x.competition_id}. {x.name} | {x.event_date} | {x.sport_name}")
            elif choice == "2":
                show(sport_repository.get_all(), lambda x: f"{x.sport_id}. {x.name}")
                competition_service.create_competition(
                    input("Название: "), input("Дата (ГГГГ-ММ-ДД): "),
                    ask_int("ID вида спорта: "))
                print("Соревнование добавлено.")
            elif choice == "3":
                show(participant_service.list_participants(),
                     lambda x: f"{x.participant_id}. {x.full_name} | {x.category} | {x.team_name}")
            elif choice == "4":
                show(team_repository.get_all(), lambda x: f"{x.team_id}. {x.name} ({x.city})")
                raw = input("ID команды (Enter — без команды): ").strip()
                participant_service.create_participant(
                    input("ФИО: "), input("Категория: "), int(raw) if raw else None)
                print("Участник добавлен.")
            elif choice == "5":
                show(competition_service.list_competitions(),
                     lambda x: f"{x.competition_id}. {x.name}")
                show(participant_service.list_participants(),
                     lambda x: f"{x.participant_id}. {x.full_name}")
                registration_service.register_participant(
                    ask_int("ID соревнования: "), ask_int("ID участника: "),
                    ask_int("Стартовый номер: "))
                print("Регистрация добавлена.")
            elif choice == "6":
                show(sport_repository.get_all(), lambda x: f"{x.sport_id}. {x.name}")
            elif choice == "7":
                reference_service.add_sport(input("Название вида спорта: "))
                print("Вид спорта добавлен.")
            elif choice == "8":
                show(team_repository.get_all(), lambda x: f"{x.team_id}. {x.name} | {x.city}")
            elif choice == "9":
                reference_service.add_team(input("Название команды: "), input("Город: "))
                print("Команда добавлена.")
            elif choice == "10":
                create_judge_account(input("Логин: "), input("Пароль: "),
                                     input("ФИО судьи: "), input("Специализация: "))
                print("Учётная запись судьи создана.")
            elif choice == "11":
                show(competition_service.list_competitions(),
                     lambda x: f"{x.competition_id}. {x.name}")
                cid = ask_int("ID соревнования: ")
                show(result_service.list_protocol(cid),
                     lambda x: f"№{x['start_number']} | {x['participant']} | "
                               f"время={x['time_seconds']} | очки={x['points']} | место={x['place']}")
            else: print("Неизвестная команда.")
        except Exception as exc:
            print("Ошибка:", exc)

def judge_menu(user):
    judge = next((j for j in judge_repository.get_all() if j.user_id == user.user_id), None)
    if not judge:
        print("Для аккаунта не назначен профиль судьи.")
        return
    while True:
        print("\n=== Судья ===")
        print("1. Просмотреть регистрации")
        print("2. Внести/изменить результат")
        print("0. Выйти из аккаунта")
        choice = input("Выбор: ").strip()
        try:
            if choice == "0": break
            elif choice == "1":
                show(registration_service.list_registrations(),
                     lambda x: f"{x.registration_id}. {x.competition_name} | "
                               f"{x.participant_name} | старт №{x.start_number}")
            elif choice == "2":
                show(registration_service.list_registrations(),
                     lambda x: f"{x.registration_id}. {x.competition_name} | {x.participant_name}")
                rid = ask_int("ID регистрации: ")
                time_raw = input("Время в секундах (Enter — пропустить): ").strip()
                points_raw = input("Очки (Enter — пропустить): ").strip()
                result_service.save_result(
                    rid, judge.judge_id,
                    float(time_raw) if time_raw else None,
                    float(points_raw) if points_raw else None)
                print("Результат сохранён.")
            else: print("Неизвестная команда.")
        except Exception as exc:
            print("Ошибка:", exc)

def viewer_menu(user):
    while True:
        print("\n=== Просмотр результатов ===")
        print("1. Список соревнований")
        print("2. Итоговый протокол")
        print("0. Выйти из аккаунта")
        choice = input("Выбор: ").strip()
        try:
            if choice == "0": break
            elif choice == "1":
                show(competition_service.list_competitions(),
                     lambda x: f"{x.competition_id}. {x.name} | {x.event_date} | {x.sport_name}")
            elif choice == "2":
                show(competition_service.list_competitions(),
                     lambda x: f"{x.competition_id}. {x.name}")
                cid = ask_int("ID соревнования: ")
                show(result_service.list_protocol(cid),
                     lambda x: f"№{x['start_number']} | {x['participant']} | "
                               f"время={x['time_seconds']} | очки={x['points']} | место={x['place']}")
            else: print("Неизвестная команда.")
        except Exception as exc:
            print("Ошибка:", exc)

def run():
    while True:
        user = login_screen()
        if user is None:
            print("Работа программы завершена.")
            return
        if user.role_name == "Administrator":
            admin_menu(user)
        elif user.role_name == "Judge":
            judge_menu(user)
        else:
            viewer_menu(user)
