from repositories import result_repository, registration_repository, judge_repository, competition_repository, participant_repository

def save_result(registration_id, judge_id, time_seconds=None, points=None):
    if not registration_repository.get_by_id(registration_id):
        raise ValueError("Регистрация не найдена")
    if not judge_repository.get_by_id(judge_id):
        raise ValueError("Судья не найден")
    if time_seconds is None and points is None:
        raise ValueError("Нужно указать время или количество очков")
    if time_seconds is not None and float(time_seconds) < 0:
        raise ValueError("Время не может быть отрицательным")
    if points is not None and float(points) < 0:
        raise ValueError("Количество очков не может быть отрицательным")
    old = next((r for r in result_repository.get_all()
                if r.registration_id == registration_id), None)
    values = dict(judge_id=judge_id,
                  time_seconds=float(time_seconds) if time_seconds not in (None, "") else None,
                  points=float(points) if points not in (None, "") else None)
    if old:
        result_repository.update(old.result_id, **values)
        return old.result_id
    return result_repository.create(registration_id=registration_id, **values)

def list_protocol(competition_id):
    regs = [r for r in registration_repository.get_all()
            if r.competition_id == competition_id]
    participants = {p.participant_id: p.full_name for p in participant_repository.get_all()}
    results = {r.registration_id: r for r in result_repository.get_all()}
    protocol = []
    for reg in regs:
        result = results.get(reg.registration_id)
        protocol.append({
            "start_number": reg.start_number,
            "participant": participants.get(reg.participant_id, "?"),
            "time_seconds": result.time_seconds if result else None,
            "points": result.points if result else None,
            "place": result.place if result else None,
        })
    protocol.sort(key=lambda x: (
        x["place"] is None, x["place"] if x["place"] is not None else 9999,
        x["time_seconds"] if x["time_seconds"] is not None else 999999
    ))
    return protocol
