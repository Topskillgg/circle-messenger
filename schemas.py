from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    
    
class RoomCreate(BaseModel):
    title: str

    
class MessageCreate(BaseModel):
    text: str
  
    
class JoinRoom(BaseModel):
    invite_code: str
    
