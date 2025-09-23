import bcrypt


def hash_password(password: str) -> str:
    """Хэширование пароля с помощью bcrypt"""
    salt = bcrypt.gensalt()
    password_bytes = password.encode("utf-8")
    hash_bytes = bcrypt.hashpw(password_bytes, salt)
    return hash_bytes.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Проверка пароля"""
    password_bytes = password.encode("utf-8")
    hash_bytes = password_hash.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hash_bytes)

