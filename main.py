from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database import engine, Base, SessionLocal
from deps import get_db
from schemas import UserCreate, RoomCreate, MessageCreate, JoinRoom
from datetime import datetime, timezone
import models as md
from security import (
    get_current_user,
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)
import secrets as s
import string

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/")
def home():
    return {"data": "Hello World"}


@app.get("/hello/{name}")
def name(name):
    return {"message": f"Hello, {name}!"}


@app.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    new_user = md.User(
        username=user_data.username, password_hash=get_password_hash(user_data.password)
    )
    try:
        db.add(new_user)
        db.commit()
    except Exception as e:
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(409, detail=f"Ошибка: имя {user_data.username} уже занято!")
        else:
            return {"user": f"Пользователь не создан: {e}"}
    return {"user": f"Пользователь {user_data.username} зарегестрирован"}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(md.User).filter(md.User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(401, detail="Неверный логин и пароль")

    else:
        TOKEN = create_access_token(form_data.username)
        return {
            "user": f"Пользователь вошёл",
            "access_token": TOKEN,
            "token_type": "bearer",
        }


@app.get("/me")
def read_me(current_user: str = Depends(get_current_user)):
    return {"username": current_user.username}


class ConnectionManager:

    def __init__(self):
        self.active = {}

    async def connect(self, room_id, websocket: WebSocket):
        if room_id not in self.active:
            self.active[room_id] = []
        self.active[room_id].append(websocket)
        await websocket.accept()

    def disconnect(self, room_id, websocket: WebSocket):
        if room_id in self.active:
            self.active[room_id].remove(websocket)

    async def broadcast(self, room_id, message: str):
        dead = []
        for conn in self.active[room_id]:
            try:
                await conn.send_text(message)
            except Exception:
                dead.append(conn)

        for conn in dead:
            self.active[room_id].remove(conn)


manager = ConnectionManager()


@app.websocket("/ws/{room_id}")
async def room(room_id, websocket: WebSocket, token: str):

    if decode_access_token(token):
        await manager.connect(room_id, websocket)
        db = SessionLocal()
        try:
            username_str = decode_access_token(token).get("username")
            user = db.query(md.User).filter(md.User.username == username_str).first()
            user_id = user.id
            while True:
                data = await websocket.receive_text()
                message = md.Message(text=data, room_id=room_id, user_id=user_id, )
                db.add(message)
                db.commit()
                await manager.broadcast(room_id, data)
        except WebSocketDisconnect:
            manager.disconnect(room_id, websocket)
        finally:
            db.close()


@app.post("/rooms") # Создание комнаты
def create_room(room_data: RoomCreate,current_user: str = Depends(get_current_user),db: Session = Depends(get_db),):
    symbols = string.digits + string.ascii_letters
    invite_code = "".join(s.choice(symbols) for _ in range(16))
    new_room = md.Room(title=room_data.title, invite_code=invite_code)
    try:
        db.add(new_room)
        db.commit()
        new_room_member = md.ReadMembers(user_id=current_user.id, room_id = new_room.id)
        db.add(new_room_member)
        db.commit()
        return {"Room_id": new_room.id, "invite_code": invite_code}
    except:
        raise HTTPException(500)

@app.get("/rooms")
def read_rooms(db: Session = Depends(get_db),current_user: str = Depends(get_current_user)):
    rooms = db.query(md.Room).join(md.ReadMembers, md.ReadMembers.room_id == md.Room.id).filter(md.ReadMembers.user_id == current_user.id).all()

    return rooms



@app.get("/rooms/{room_id}/messages") # Получить все сообщения комнаты room_id
def read_messages(
    room_id,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db),
): 
    member = db.query(md.ReadMembers).filter(md.ReadMembers.room_id == room_id, md.ReadMembers.user_id == current_user.id).first()
    if member:
        messages = (
        db.query(md.Message, md.User).join(md.User, md.User.id == md.Message.user_id)
        .filter(md.Message.room_id == room_id)
        .order_by(desc(md.Message.created_at))
        .all()
    ) 
    else:
        raise HTTPException(403, detail=f'Такого пользователя нет в комнате {room_id}')
    msgs = []
    for msg, user in messages:
        msgs.append({'id': msg.id, 'username': user.username, 'text': msg.text})
    return msgs

@app.post("/rooms/{room_id}/messages")   # Создать сообщение
def create_message(message_data: MessageCreate, room_id, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    user= db.query(md.ReadMembers).filter(md.ReadMembers.room_id == room_id, md.ReadMembers.user_id == current_user.id).first()
    if user:
        new_message = md.Message(text= message_data.text,created_at = datetime.now(timezone.utc), user_id = current_user.id, room_id=room_id )
        try:
            db.add(new_message)
            db.commit()
            return {"Message_id": new_message.id, "message_text": new_message.text}
        except:
            raise HTTPException(500)
    else:
        raise HTTPException(403)
    
@app.post("/rooms/join")
def join_in_room(invite_code_data: JoinRoom, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    room = db.query(md.Room).filter(md.Room.invite_code == invite_code_data.invite_code).first()
    if room:
        member = db.query(md.ReadMembers).filter(md.ReadMembers.user_id == current_user.id, md.ReadMembers.room_id == room.id).first()
        if not member:
            new_member = md.ReadMembers(user_id = current_user.id, room_id = room.id)
            try:
                db.add(new_member)
                db.commit()
                return {'Member_id': new_member.user_id, 'Room_id': room.id}
            except:
                raise HTTPException(500)
        else:
            raise HTTPException(404, detail='Вы уже есть в данной комнате')
    else:
        raise HTTPException(404, detail='Такого кода не существует')
    
    
@app.delete("/rooms/{room_id}/messages/{msg_id}")
def delete_message(msg_id, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    message = db.query(md.Message).filter(md.Message.id == msg_id).first()
    if message:
        if message.user_id == current_user.id:
            try:
                db.delete(message)
                db.commit()
                return {"Deleted_message": message.text}
            except:
                raise HTTPException(500)
        else:
            raise HTTPException(403)
    else:
        raise HTTPException(404)