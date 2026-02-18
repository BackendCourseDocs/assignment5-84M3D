from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from pydantic import BaseModel, Field, validator
from typing import Optional, List
import os
import uuid

app = FastAPI()


UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


class Book(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    author: str = Field(..., min_length=1)
    publisher: str = Field(..., min_length=1)
    cover_image_path: Optional[str] = None 

    @validator('title')
    def validate_title(cls, v):
        if len(v.strip()) < 3:
            raise ValueError('Title must be at least 3 characters')
        if len(v.strip()) > 100:
            raise ValueError('Title must be at most 100 characters')
        return v.strip()

books_db = [
    Book(title="Clean Code", author="Robert C. Martin", publisher="Prentice Hall"),
    Book(title="The Pragmatic Programmer", author="Andrew Hunt", publisher="Addison-Wesley"),
    Book(title="Learning Python", author="Mark Lutz", publisher="O'Reilly Media"),
    Book(title="FastAPI Modern APIs", author="Sebastian Ramirez", publisher="Tech Press"),
    Book(title="Python Crash Course", author="Eric Matthes", publisher="No Starch Press"),
    Book(title="Python Programming", author="John Zelle", publisher="Franklin Beedle"),
    Book(title="Fluent Python", author="Luciano Ramalho", publisher="O'Reilly Media"),
    Book(title="Python Cookbook", author="David Beazley", publisher="O'Reilly Media"),
    Book(title="Automate Boring Stuff Python", author="Al Sweigart", publisher="No Starch Press"),
    Book(title="Effective Python", author="Brett Slatkin", publisher="Addison-Wesley"),
    Book(title="Clean Architecture", author="Robert C. Martin", publisher="Prentice Hall"),
    Book(title="Clean Agile", author="Robert C. Martin", publisher="Prentice Hall"),
    Book(title="Design Patterns", author="Erich Gamma", publisher="Addison-Wesley"),
    Book(title="Refactoring", author="Martin Fowler", publisher="Addison-Wesley"),
    Book(title="Code Complete", author="Steve McConnell", publisher="Microsoft Press"),
    Book(title="JavaScript Good Parts", author="Douglas Crockford", publisher="O'Reilly Media"),
    Book(title="You Don't Know JS", author="Kyle Simpson", publisher="O'Reilly Media"),
    Book(title="Eloquent JavaScript", author="Marijn Haverbeke", publisher="No Starch Press"),
    Book(title="React Up and Running", author="Stoyan Stefanov", publisher="O'Reilly Media"),
    Book(title="Vue.js Design Patterns", author="Mike Street", publisher="Packt"),
    Book(title="Python Data Science Handbook", author="Jake VanderPlas", publisher="O'Reilly Media"),
    Book(title="Machine Learning with Python", author="Sebastian Raschka", publisher="Packt"),
    Book(title="Deep Learning with Python", author="Francois Chollet", publisher="Manning"),
    Book(title="Python for Data Analysis", author="Wes McKinney", publisher="O'Reilly Media"),
    Book(title="Think Python", author="Allen Downey", publisher="O'Reilly Media"),
    Book(title="Introduction to Algorithms", author="CLRS", publisher="MIT Press"),
    Book(title="Algorithm Design Manual", author="Steven Skiena", publisher="Springer"),
    Book(title="Cracking Coding Interview", author="Gayle McDowell", publisher="CareerCup"),
    Book(title="Grokking Algorithms", author="Aditya Bhargava", publisher="Manning"),
    Book(title="Algorithms Unlocked", author="Thomas Cormen", publisher="MIT Press"),
    Book(title="Database Design", author="Joe Celko", publisher="Morgan Kaufmann"),
    Book(title="SQL Performance Explained", author="Markus Winand", publisher="Self-published"),
    Book(title="MongoDB Definitive Guide", author="Shannon Bradshaw", publisher="O'Reilly Media"),
    Book(title="PostgreSQL Cookbook", author="Chandrasekar", publisher="Packt"),
    Book(title="Redis in Action", author="Josiah Carlson", publisher="Manning"),
    Book(title="The DevOps Handbook", author="Gene Kim", publisher="IT Revolution"),
    Book(title="Site Reliability Engineering", author="Google", publisher="O'Reilly Media"),
    Book(title="Docker Deep Dive", author="Nigel Poulton", publisher="Self-published"),
    Book(title="Kubernetes Patterns", author="Bilgin Ibryam", publisher="O'Reilly Media"),
    Book(title="Terraform Up and Running", author="Yevgeniy Brikman", publisher="O'Reilly Media"),
    Book(title="Web Security Handbook", author="Peter Yaworski", publisher="No Starch Press"),
    Book(title="Hacking Art of Exploitation", author="Jon Erickson", publisher="No Starch Press"),
    Book(title="Python Security", author="Justin Seitz", publisher="No Starch Press"),
    Book(title="Security Engineering", author="Ross Anderson", publisher="Wiley"),
    Book(title="Cryptography Engineering", author="Niels Ferguson", publisher="Wiley"),
    Book(title="Test Driven Development", author="Kent Beck", publisher="Addison-Wesley"),
    Book(title="Working with Legacy Code", author="Michael Feathers", publisher="Prentice Hall"),
    Book(title="Python Testing with Pytest", author="Brian Okken", publisher="Pragmatic Bookshelf"),
    Book(title="Unit Testing Principles", author="Vladimir Khorikov", publisher="Manning"),
    Book(title="Agile Testing", author="Lisa Crispin", publisher="Addison-Wesley"),
    Book(title="The Mythical Man-Month", author="Fred Brooks", publisher="Addison-Wesley"),
    Book(title="Peopleware", author="Tom DeMarco", publisher="Dorset House"),
    Book(title="Domain Driven Design", author="Eric Evans", publisher="Addison-Wesley"),
    Book(title="Implementing DDD", author="Vaughn Vernon", publisher="Addison-Wesley"),
    Book(title="Microservices Patterns", author="Chris Richardson", publisher="Manning"),
]

class SearchResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    results: List[Book]

@app.post("/books", response_model=Book, status_code=201)
async def add_book(
    title: str = Form(..., min_length=3, max_length=100),
    author: str = Form(...),
    publisher: str = Form(...),
    cover_image: UploadFile = File(None)
):
    
    cover_image_path = None
    if cover_image and cover_image.filename:
        file_name = str(uuid.uuid4()) + "_" + cover_image.filename
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        content = await cover_image.read()
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        cover_image_path = file_path
    
    new_book = Book(
        title=title.strip(),
        author=author.strip(),
        publisher=publisher.strip(),
        cover_image_path=cover_image_path
    )
    
    books_db.append(new_book)
    return new_book

@app.get("/books/search", response_model=SearchResponse)
def search_books(
    query: str = Query(..., min_length=3, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50)
):
    if len(query.strip()) < 3 or len(query.strip()) > 100:
        raise HTTPException(status_code=400, detail="Search query must be between 3-100 characters")
    
    query_lower = query.lower().strip()
    
    filtered_books = [
        book for book in books_db
        if query_lower in book.title.lower()
        or query_lower in book.author.lower()
        or query_lower in book.publisher.lower()
    ]
    
    total = len(filtered_books)
    total_pages = (total + page_size - 1) // page_size
    
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated_results = filtered_books[start_idx:end_idx]
    
    return SearchResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        results=paginated_results
    )

@app.get("/books", response_model=SearchResponse)
def get_all_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50)
):
    total = len(books_db)
    total_pages = (total + page_size - 1) // page_size
    
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated_results = books_db[start_idx:end_idx]
    
    return SearchResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        results=paginated_results
    )