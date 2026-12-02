from models.team import Team
from repositories.base_repository import BaseRepository

repository = BaseRepository('teams', Team, 'team_id', ['team_id', 'name', 'city'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
