from dataclasses import dataclass


@dataclass
class Result:
    result_id: int
    registration_id: int
    judge_id: int
    time_seconds: float | None = None
    points: float | None = None
    place: int | None = None
    participant_name: str | None = None
    competition_name: str | None = None
    judge_name: str | None = None
