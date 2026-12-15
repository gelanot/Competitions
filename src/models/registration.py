from dataclasses import dataclass


@dataclass
class Registration:
    registration_id: int
    competition_id: int
    participant_id: int
    start_number: int
    competition_name: str | None = None
    participant_name: str | None = None
