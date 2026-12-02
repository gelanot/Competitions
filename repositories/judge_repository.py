from models.judge import Judge
from repositories.base_repository import BaseRepository

repository = BaseRepository('judges', Judge, 'judge_id', ['judge_id', 'full_name', 'specialization', 'user_id'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
