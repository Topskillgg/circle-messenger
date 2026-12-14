from passlib.hash import pbkdf2_sha256
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer
from fastapi import HTTPException, Depends
from deps import get_db
from sqlalchemy.orm import Session
import models as md


def get_password_hash(password):  # Хеширование пароля
    return pbkdf2_sha256.hash(password)


def verify_password(password, hash_value):  # Проверка верности хеширования
    return pbkdf2_sha256.verify(password, hash_value)


def create_access_token(username):  # Создание токена
    return jwt.encode(
        {"username": username, "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
        "secret_key",
        algorithm="HS256",
    )


def decode_access_token(TOKEN):  # Декодирование токена
    return jwt.decode(TOKEN, "secret_key", algorithms="HS256")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)): # Получение текущего пользователя
    try:
        payload = decode_access_token(token)
        username = payload.get("username")
        if username is None:
            raise HTTPException(401)
        else:
            user = db.query(md.User).filter(md.User.username == username).first()
            if not user:
                raise HTTPException(401)
        return user
    except JWTError as e:
        raise HTTPException(401, detail="Неверный токен")
