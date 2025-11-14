from sqlalchemy.orm import Session
from sqlalchemy import and_
import models, schemas

# Photo CRUD operations
def get_photo(db: Session, photo_id: int):
    return db.query(models.Photo).filter(models.Photo.id == photo_id).first()

def get_photos(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Photo).offset(skip).limit(limit).all()

def create_photo(db: Session, photo: schemas.PhotoCreate):
    db_photo = models.Photo(
        title=photo.title,
        description=photo.description,
        file_path=photo.file_path,
        file_size=photo.file_size,
        file_type=photo.file_type,
        width=photo.width,
        height=photo.height
    )
    db.add(db_photo)
    db.commit()
    db.refresh(db_photo)
    return db_photo

def update_photo(db: Session, photo_id: int, photo: schemas.PhotoBase):
    db_photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if db_photo:
        for key, value in photo.dict().items():
            setattr(db_photo, key, value)
        db.commit()
        db.refresh(db_photo)
    return db_photo

def delete_photo(db: Session, photo_id: int):
    db_photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()
    if db_photo:
        db.delete(db_photo)
        db.commit()
    return db_photo

# UserDocument CRUD operations
def get_document(db: Session, document_id: int):
    return db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()

def get_documents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.UserDocument).offset(skip).limit(limit).all()

def create_document(db: Session, document: schemas.UserDocumentCreate):
    db_document = models.UserDocument(
        title=document.title,
        description=document.description,
        file_path=document.file_path,
        file_size=document.file_size,
        review=document.review
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

def update_document(db: Session, document_id: int, document: schemas.UserDocumentBase):
    db_document = db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()
    if db_document:
        for key, value in document.dict().items():
            setattr(db_document, key, value)
        db.commit()
        db.refresh(db_document)
    return db_document

def delete_document(db: Session, document_id: int):
    db_document = db.query(models.UserDocument).filter(models.UserDocument.id == document_id).first()
    if db_document:
        db.delete(db_document)
        db.commit()
    return db_document

# Review CRUD operations
def get_review(db: Session, review_id: int):
    return db.query(models.Review).filter(models.Review.id == review_id).first()

def get_reviews(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Review).offset(skip).limit(limit).all()

def get_reviews_by_media(db: Session, media_type: str, media_id: int):
    return db.query(models.Review).filter(
        and_(models.Review.media_type == media_type, models.Review.media_id == media_id)
    ).all()

def create_review(db: Session, review: schemas.ReviewCreate):
    # Проверяем, существует ли уже рецензия для этого медиа
    existing_review = db.query(models.Review).filter(
        and_(models.Review.media_type == review.media_type, 
             models.Review.media_id == review.media_id)
    ).first()
    
    if existing_review:
        # Обновляем существующую рецензию
        for key, value in review.dict().items():
            setattr(existing_review, key, value)
        db.commit()
        db.refresh(existing_review)
        return existing_review
    else:
        # Создаем новую рецензию
        db_review = models.Review(
            media_type=review.media_type,
            media_id=review.media_id,
            rating=review.rating,
            comment=review.comment
        )
        db.add(db_review)
        db.commit()
        db.refresh(db_review)
        return db_review

def update_review(db: Session, review_id: int, review: schemas.ReviewBase):
    db_review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if db_review:
        for key, value in review.dict().items():
            setattr(db_review, key, value)
        db.commit()
        db.refresh(db_review)
    return db_review

def delete_review(db: Session, review_id: int):
    db_review = db.query(models.Review).filter(models.Review.id == review_id).first()
    if db_review:
        db.delete(db_review)
        db.commit()
    return db_review
