import os
import sqlite3
from datetime import datetime, timedelta
import random
from faker import Faker

def init_database():
    # Создаем директории если их нет
    os.makedirs("uploads/photos", exist_ok=True)
    os.makedirs("uploads/documents", exist_ok=True)
    
    # Подключаемся к базе данных
    conn = sqlite3.connect('media_gallery.db')
    cursor = conn.cursor()
    
    # Создаем таблицы
    cursor.executescript('''
    -- Таблица фотографий
    CREATE TABLE IF NOT EXISTS photos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        file_path TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        file_type TEXT NOT NULL,
        width INTEGER NOT NULL,
        height INTEGER NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Таблица документов
    CREATE TABLE IF NOT EXISTS user_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        file_path TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        review TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Таблица рецензий
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        media_type TEXT NOT NULL,
        media_id INTEGER NOT NULL,
        rating INTEGER NOT NULL,
        comment TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Создаем индексы
    CREATE INDEX IF NOT EXISTS idx_photos_created_at ON photos(created_at);
    CREATE INDEX IF NOT EXISTS idx_documents_created_at ON user_documents(created_at);
    CREATE INDEX IF NOT EXISTS idx_reviews_created_at ON reviews(created_at);
    CREATE INDEX IF NOT EXISTS idx_reviews_media ON reviews(media_type, media_id);
    
    -- Уникальный индекс для рецензий (одна рецензия на медиаобъект)
    CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_review ON reviews(media_type, media_id);
    ''')
    
    # Заполняем тестовыми данными
    fake = Faker()
    
    # Генерируем 20 фотографий
    for i in range(20):
        cursor.execute('''
        INSERT INTO photos (title, description, file_path, file_size, file_type, width, height, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            f"Photo {i+1}",
            fake.text(max_nb_chars=200),
            f"/uploads/photos/photo_{i+1}.jpg",
            random.randint(100000, 5000000),
            "image/jpeg",
            random.randint(800, 4000),
            random.randint(600, 3000),
            (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat()
        ))
    
    # Генерируем 20 документов
    for i in range(20):
        cursor.execute('''
        INSERT INTO user_documents (title, description, file_path, file_size, review, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            f"Document {i+1}",
            fake.text(max_nb_chars=200),
            f"/uploads/documents/doc_{i+1}.pdf",
            random.randint(50000, 2000000),
            fake.text(max_nb_chars=300) if random.random() > 0.3 else None,
            (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat()
        ))
    
    # Генерируем 20 рецензий
    for i in range(20):
        media_type = random.choice(['photo', 'document'])
        media_id = random.randint(1, 20)
        
        cursor.execute('''
        INSERT OR REPLACE INTO reviews (media_type, media_id, rating, comment, created_at)
        VALUES (?, ?, ?, ?, ?)
        ''', (
            media_type,
            media_id,
            random.randint(1, 10),
            fake.text(max_nb_chars=200) if random.random() > 0.2 else None,
            (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat()
        ))
    
    conn.commit()
    conn.close()
    print("Database initialized with test data!")

if __name__ == "__main__":
    init_database()
