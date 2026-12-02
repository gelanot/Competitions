from models.registration import Registration
from repositories.base_repository import BaseRepository

repository = BaseRepository('registrations', Registration, 'registration_id', ['registration_id', 'competition_id', 'participant_id', 'start_number'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
