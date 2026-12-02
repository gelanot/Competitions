from models.competition import Competition
from repositories.base_repository import BaseRepository

repository = BaseRepository('competitions', Competition, 'competition_id', ['competition_id', 'name', 'event_date', 'sport_id'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
