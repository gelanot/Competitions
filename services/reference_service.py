from repositories import sport_repository, team_repository

def add_sport(name):
    if not name.strip():
        raise ValueError("Название вида спорта обязательно")
    return sport_repository.create(name=name.strip())

def add_team(name, city):
    if not name.strip() or not city.strip():
        raise ValueError("Название команды и город обязательны")
    return team_repository.create(name=name.strip(), city=city.strip())
