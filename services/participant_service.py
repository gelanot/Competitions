from repositories import participant_repository, team_repository

def create_participant(full_name, category, team_id=None):
    if not full_name.strip() or not category.strip():
        raise ValueError("ФИО и категория обязательны")
    if team_id is not None and not team_repository.get_by_id(team_id):
        raise ValueError("Команда не найдена")
    return participant_repository.create(
        full_name=full_name.strip(), category=category.strip(), team_id=team_id
    )

def list_participants():
    teams = {t.team_id: t.name for t in team_repository.get_all()}
    items = participant_repository.get_all()
    for item in items:
        item.team_name = teams.get(item.team_id, "Без команды")
    return items
