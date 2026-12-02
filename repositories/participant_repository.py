from models.participant import Participant
from repositories.base_repository import BaseRepository

repository = BaseRepository('participants', Participant, 'participant_id', ['participant_id', 'full_name', 'category', 'team_id'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
