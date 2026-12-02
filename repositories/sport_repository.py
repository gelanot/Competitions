from models.sport import Sport
from repositories.base_repository import BaseRepository

repository = BaseRepository('sports', Sport, 'sport_id', ['sport_id', 'name'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
