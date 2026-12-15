from datetime import date
from repositories import competition_repository, sport_repository

def create_competition(name, event_date, sport_id):
    name = name.strip()
    if not name:
        raise ValueError("Название соревнования не может быть пустым")
    try:
        date.fromisoformat(event_date)
    except ValueError:
        raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД")
    if not sport_repository.get_by_id(sport_id):
        raise ValueError("Указанный вид спорта не найден")
    return competition_repository.create(
        name=name, event_date=event_date, sport_id=sport_id
    )

def list_competitions():
    sports = {s.sport_id: s.name for s in sport_repository.get_all()}
    result = []
    for item in competition_repository.get_all():
        item.sport_name = sports.get(item.sport_id, "Неизвестно")
        result.append(item)
    return result
