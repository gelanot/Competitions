from models.user import User
from repositories.base_repository import BaseRepository

repository = BaseRepository('users', User, 'user_id', ['user_id', 'login', 'password_hash', 'user_role'])

create = repository.create
get_by_id = repository.get_by_id
get_all = repository.get_all
update = repository.update
delete = repository.delete
