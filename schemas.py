from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

class PhotoBase(BaseModel):
    title: str
    description: Optional[str] = None

class PhotoCreate(PhotoBase):
    file_path: str
    file_size: int
    file_type: str
    width: int
    height: int

class Photo(PhotoBase):
    id: int
    file_path: str
    file_size: int
    file_type: str
    width: int
    height: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class UserDocumentBase(BaseModel):
    title: str
    description: Optional[str] = None
    review: Optional[str] = None

class UserDocumentCreate(UserDocumentBase):
    file_path: str
    file_size: int

class UserDocument(UserDocumentBase):
    id: int
    file_path: str
    file_size: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class ReviewBase(BaseModel):
    media_type: str
    media_id: int
    rating: int
    comment: Optional[str] = None
    
    @validator('rating')
    def rating_must_be_between_1_and_10(cls, v):
        if v < 1 or v > 10:
            raise ValueError('Rating must be between 1 and 10')
        return v
    
    @validator('media_type')
    def media_type_must_be_valid(cls, v):
        if v not in ['photo', 'document']:
            raise ValueError('Media type must be either "photo" or "document"')
        return v

class ReviewCreate(ReviewBase):
    pass

class Review(ReviewBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True
