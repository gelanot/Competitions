from models.user_role import UserRole
from repositories.base_repository import BaseRepository

repository = BaseRepository('user_roles', UserRole, 'user_role_id', ['user_role_id', 'name'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
