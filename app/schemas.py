from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class CreateAlbum(BaseModel):
    album_name: str

class SongResponse(BaseModel):
    song_id: int 
    song_name: str
    album_id: int
    song_url: str
    song_path: Optional[str] = None
    like_count: int
    uploaded_at: Optional[datetime] = None
    duration: Optional[int] = None

class AlbumResponse(BaseModel):
    user_id: str
    album_id: int
    album_name: str
    like_count: int
    created_at: Optional[datetime] = None


class LikesResponse(BaseModel):
    like_id: int
    user_id: str 
    entity_type: str 
    entity_id: int
    created_at: Optional[datetime] = None
    
class CreateLike(BaseModel):
    entity_type: str 
    entity_id: int
    created_at: Optional[datetime] = None    