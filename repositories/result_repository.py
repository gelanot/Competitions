from models.result import Result
from repositories.base_repository import BaseRepository

repository = BaseRepository('results', Result, 'result_id', ['result_id', 'registration_id', 'judge_id', 'time_seconds', 'points', 'place'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
