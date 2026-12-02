from dataclasses import dataclass


@dataclass
class Judge:
    judge_id: int
    full_name: str
    specialization: str
    user_id: int | None = None
