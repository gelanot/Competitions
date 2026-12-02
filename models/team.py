from dataclasses import dataclass


@dataclass
class Team:
    team_id: int
    name: str
    city: str
