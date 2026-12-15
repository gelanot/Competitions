from dataclasses import dataclass


@dataclass
class Competition:
    competition_id: int
    name: str
    event_date: str
    sport_id: int
    sport_name: str | None = None
