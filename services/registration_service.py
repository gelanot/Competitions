from repositories import (registration_repository, competition_repository,
                          participant_repository)

def register_participant(competition_id, participant_id, start_number):
    if not competition_repository.get_by_id(competition_id):
        raise ValueError("Соревнование не найдено")
    if not participant_repository.get_by_id(participant_id):
        raise ValueError("Участник не найден")
    if int(start_number) <= 0:
        raise ValueError("Стартовый номер должен быть положительным")
    existing = registration_repository.get_all()
    if any(r.competition_id == competition_id and
           r.participant_id == participant_id for r in existing):
        raise ValueError("Участник уже зарегистрирован на это соревнование")
    if any(r.competition_id == competition_id and
           r.start_number == int(start_number) for r in existing):
        raise ValueError("Этот стартовый номер уже занят")
    return registration_repository.create(
        competition_id=competition_id, participant_id=participant_id,
        start_number=int(start_number)
    )

def list_registrations():
    competitions = {c.competition_id: c.name for c in competition_repository.get_all()}
    participants = {p.participant_id: p.full_name for p in participant_repository.get_all()}
    items = registration_repository.get_all()
    for item in items:
        item.competition_name = competitions.get(item.competition_id, "?")
        item.participant_name = participants.get(item.participant_id, "?")
    return items
