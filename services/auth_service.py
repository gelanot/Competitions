import hashlib
import hmac
import os
from repositories import user_repository, user_role_repository

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), 200_000
        ).hex()
        return hmac.compare_digest(actual, digest_hex)
    except (ValueError, TypeError):
        return False

def register_viewer(login, password):
    login = login.strip()
    if len(login) < 3:
        raise ValueError("Логин должен содержать не менее 3 символов")
    if len(password) < 6:
        raise ValueError("Пароль должен содержать не менее 6 символов")
    if any(u.login.lower() == login.lower() for u in user_repository.get_all()):
        raise ValueError("Пользователь с таким логином уже существует")
    role = next((r for r in user_role_repository.get_all()
                 if r.name == "Viewer"), None)
    if not role:
        raise ValueError("Роль Viewer не найдена")
    return user_repository.create(
        login=login, password_hash=hash_password(password),
        user_role=role.user_role_id
    )

def authenticate(login, password):
    user = next((u for u in user_repository.get_all()
                 if u.login.lower() == login.strip().lower()), None)
    if not user or not verify_password(password, user.password_hash):
        return None
    role = user_role_repository.get_by_id(user.user_role)
    user.role_name = role.name if role else "Unknown"
    return user

def create_judge_account(login, password, full_name, specialization):
    from repositories import judge_repository
    if len(login.strip()) < 3 or len(password) < 6:
        raise ValueError("Логин: от 3 символов, пароль: от 6 символов")
    if not full_name.strip() or not specialization.strip():
        raise ValueError("ФИО и специализация обязательны")
    if any(u.login.lower() == login.strip().lower()
           for u in user_repository.get_all()):
        raise ValueError("Такой логин уже существует")
    role = next(r for r in user_role_repository.get_all() if r.name == "Judge")
    user_id = user_repository.create(
        login=login.strip(), password_hash=hash_password(password),
        user_role=role.user_role_id
    )
    try:
        judge_repository.create(full_name=full_name.strip(),
                                specialization=specialization.strip(),
                                user_id=user_id)
    except Exception:
        user_repository.delete(user_id)
        raise
    return user_id
