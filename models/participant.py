from dataclasses import dataclass


@dataclass
class Participant:
    participant_id: int
    full_name: str
    category: str
    team_id: int | None = None
    team_name: str | None = None
