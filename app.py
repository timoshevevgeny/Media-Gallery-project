from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil
from PIL import Image
import io

import models, schemas, crud
from database import SessionLocal, engine, get_db

# Создаем таблицы
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Media Gallery API")

# Настройка шаблонов
templates = Jinja2Templates(directory="templates")

# Статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Главная страница
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Фотографии - HTML интерфейс
@app.get("/photos", response_class=HTMLResponse)
async def read_photos(request: Request, db: Session = Depends(get_db)):
    photos = crud.get_photos(db)
    return templates.TemplateResponse("photos.html", {"request": request, "photos": photos})

@app.get("/photos/{photo_id}", response_class=HTMLResponse)
async def read_photo(request: Request, photo_id: int, db: Session = Depends(get_db)):
    photo = crud.get_photo(db, photo_id)
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")
    
    reviews = crud.get_reviews_by_media(db, "photo", photo_id)
    return templates.TemplateResponse("photo_detail.html", {
        "request": request, 
        "photo": photo,
        "reviews": reviews
    })

# Документы - HTML интерфейс
@app.get("/documents", response_class=HTMLResponse)
async def read_documents(request: Request, db: Session = Depends(get_db)):
    documents = crud.get_documents(db)
    return templates.TemplateResponse("documents.html", {"request": request, "documents": documents})

@app.get("/documents/{document_id}", response_class=HTMLResponse)
async def read_document(request: Request, document_id: int, db: Session = Depends(get_db)):
    document = crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    reviews = crud.get_reviews_by_media(db, "document", document_id)
    return templates.TemplateResponse("document_detail.html", {
        "request": request, 
        "document": document,
        "reviews": reviews
    })

# Рецензии - HTML интерфейс
@app.get("/reviews", response_class=HTMLResponse)
async def read_reviews(request: Request, db: Session = Depends(get_db)):
    reviews = crud.get_reviews(db)
    return templates.TemplateResponse("reviews.html", {"request": request, "reviews": reviews})


# Страница добавления фото
@app.get("/api/photos/upload", response_class=HTMLResponse)
async def photo_upload_form(request: Request):
    return templates.TemplateResponse("photo_upload.html", {"request": request})

# Страница добавления документа
@app.get("/api/documents/upload", response_class=HTMLResponse)
async def document_upload_form(request: Request):
    return templates.TemplateResponse("document_upload.html", {"request": request})

# Страница добавления рецензии
@app.get("/api/reviews/create", response_class=HTMLResponse)
async def review_create_form(request: Request):
    return templates.TemplateResponse("review_create.html", {"request": request})

# Страница подробностей фотографии
@app.get("/photos/{photo_id}", response_class=HTMLResponse)
async def photo_detail(request: Request, photo_id: int, db: Session = Depends(get_db)):
    photo = crud.get_photo(db, photo_id)
    if not photo:
        raise HTTPException(status_code=404, detail="Фото не найдено")
    reviews = crud.get_reviews_by_media(db, "photo", photo_id)
    return templates.TemplateResponse("photo_detail.html", {"request": request, "photo": photo, "reviews": reviews})

# Страница подробностей документа
@app.get("/documents/{document_id}", response_class=HTMLResponse)
async def document_detail(request: Request, document_id: int, db: Session = Depends(get_db)):
    document = crud.get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    reviews = crud.get_reviews_by_media(db, "document", document_id)
    return templates.TemplateResponse("document_detail.html", {"request": request, "document": document, "reviews": reviews})


# API endpoints для фотографий
@app.post("/api/photos/", response_model=schemas.Photo)
async def create_photo(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Сохраняем файл
    file_path = f"uploads/photos/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Получаем информацию о изображении
    try:
        with Image.open(file_path) as img:
            width, height = img.size
    except:
        width, height = 0, 0
    
    # Получаем размер файла
    file_size = os.path.getsize(file_path)
    
    photo_data = schemas.PhotoCreate(
        title=title,
        description=description,
        file_path=file_path,
        file_size=file_size,
        file_type=file.content_type,
        width=width,
        height=height
    )
    
    return crud.create_photo(db=db, photo=photo_data)

@app.get("/api/photos/", response_model=List[schemas.Photo])
def read_photos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    photos = crud.get_photos(db, skip=skip, limit=limit)
    return photos

@app.get("/api/photos/{photo_id}", response_model=schemas.Photo)
def read_photo(photo_id: int, db: Session = Depends(get_db)):
    db_photo = crud.get_photo(db, photo_id=photo_id)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    return db_photo

@app.put("/api/photos/{photo_id}", response_model=schemas.Photo)
def update_photo(photo_id: int, photo: schemas.PhotoBase, db: Session = Depends(get_db)):
    db_photo = crud.update_photo(db, photo_id, photo)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    return db_photo

@app.delete("/api/photos/{photo_id}")
def delete_photo(photo_id: int, db: Session = Depends(get_db)):
    db_photo = crud.delete_photo(db, photo_id)
    if db_photo is None:
        raise HTTPException(status_code=404, detail="Photo not found")
    return {"message": "Photo deleted successfully"}


# API endpoints для документов
@app.post("/api/documents/", response_model=schemas.UserDocument)
async def create_document(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    review: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Сохраняем файл
    file_path = f"uploads/documents/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Получаем размер файла
    file_size = os.path.getsize(file_path)
    
    document_data = schemas.UserDocumentCreate(
        title=title,
        description=description,
        review=review,
        file_path=file_path,
        file_size=file_size
    )
    
    return crud.create_document(db=db, document=document_data)

@app.get("/api/documents/", response_model=List[schemas.UserDocument])
def read_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    documents = crud.get_documents(db, skip=skip, limit=limit)
    return documents

@app.get("/api/documents/{document_id}", response_model=schemas.UserDocument)
def read_document(document_id: int, db: Session = Depends(get_db)):
    db_document = crud.get_document(db, document_id=document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

@app.put("/api/documents/{document_id}", response_model=schemas.UserDocument)
def update_document(document_id: int, document: schemas.UserDocumentBase, db: Session = Depends(get_db)):
    db_document = crud.update_document(db, document_id, document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    db_document = crud.delete_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted successfully"}

# API endpoints для рецензий
@app.post("/api/reviews/", response_model=schemas.Review)
def create_review(review: schemas.ReviewCreate, db: Session = Depends(get_db)):
    return crud.create_review(db=db, review=review)

@app.get("/api/reviews/", response_model=List[schemas.Review])
def read_reviews(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    reviews = crud.get_reviews(db, skip=skip, limit=limit)
    return reviews

@app.get("/api/reviews/{review_id}", response_model=schemas.Review)
def read_review(review_id: int, db: Session = Depends(get_db)):
    db_review = crud.get_review(db, review_id=review_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review

@app.put("/api/reviews/{review_id}", response_model=schemas.Review)
def update_review(review_id: int, review: schemas.ReviewBase, db: Session = Depends(get_db)):
    db_review = crud.update_review(db, review_id, review)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review

@app.delete("/api/reviews/{review_id}")
def delete_review(review_id: int, db: Session = Depends(get_db)):
    db_review = crud.delete_review(db, review_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

