from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator

app = FastAPI(
    title="Books API",
    description="REST API для управления библиотекой книг",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Модели данных
class Book(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=200, description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    year: int = Field(..., ge=1000, description="Год издания")
    isbn: Optional[str] = Field(
        None, min_length=10, max_length=13, description="ISBN книги"
    )

    @validator("year")
    def year_cannot_be_future(cls, v):
        if v > datetime.now().year:
            raise ValueError("Год издания не может быть в будущем")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Мастер и Маргарита",
                "author": "Михаил Булгаков",
                "year": 1967,
                "isbn": "9785170123456",
            }
        }


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    year: Optional[int] = Field(None, ge=1000)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)


# Хранилище данных
books_db: List[Book] = [
    Book(
        id=1, title="Война и мир", author="Лев Толстой", year=1869, isbn="9785170987654"
    ),
    Book(
        id=2,
        title="Преступление и наказание",
        author="Федор Достоевский",
        year=1866,
        isbn="9785170876543",
    ),
    Book(
        id=3,
        title="Евгений Онегин",
        author="Александр Пушкин",
        year=1833,
        isbn="9785170765432",
    ),
]

# Счетчик ID
next_id = 4


# Эндпоинты
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Добро пожаловать в Books API!",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/books", response_model=List[Book], tags=["Books"])
async def get_books(
    author: Optional[str] = Query(None, description="Фильтр по автору"),
    year_from: Optional[int] = Query(None, ge=1000, description="Год издания от"),
    year_to: Optional[int] = Query(None, ge=1000, description="Год издания до"),
    skip: int = Query(0, ge=0, description="Пропустить первых N книг"),
    limit: int = Query(100, ge=1, le=1000, description="Лимит книг в ответе"),
):
    """
    Получить список книг с фильтрацией и пагинацией.

    - **author**: Фильтр по автору (частичное совпадение)
    - **year_from**: Минимальный год издания
    - **year_to**: Максимальный год издания
    - **skip**: Количество книг для пропуска
    - **limit**: Максимальное количество книг в ответе
    """
    filtered_books = books_db

    if author:
        filtered_books = [
            b for b in filtered_books if author.lower() in b.author.lower()
        ]
    if year_from:
        filtered_books = [b for b in filtered_books if b.year >= year_from]
    if year_to:
        filtered_books = [b for b in filtered_books if b.year <= year_to]

    return filtered_books[skip : skip + limit]


@app.get("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"Книга с ID {book_id} не найдена"
    )


@app.post(
    "/api/books",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    tags=["Books"],
)
async def create_book(book: Book):
    global next_id
    book.id = next_id
    next_id += 1
    books_db.append(book)
    return book


@app.put("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def update_book(book_id: int, updated_book: Book):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            updated_book.id = book_id
            books_db[index] = updated_book
            return updated_book
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"Книга с ID {book_id} не найдена"
    )


@app.patch("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def partial_update_book(book_id: int, book_update: BookUpdate):
    for book in books_db:
        if book.id == book_id:
            update_data = book_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(book, field, value)
            return book
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"Книга с ID {book_id} не найдена"
    )


@app.delete(
    "/api/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Books"]
)
async def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            books_db.pop(index)
            return
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"Книга с ID {book_id} не найдена"
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
