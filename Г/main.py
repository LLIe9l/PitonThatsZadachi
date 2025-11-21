from fastapi import FastAPI, HTTPException, Form, UploadFile, File, Request, Depends, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from models import Movietop, movies_data
import uvicorn
import os
import jwt
import json
from datetime import datetime, timedelta

app = FastAPI(title="Movie Top 10 API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Конфигурация JWT
SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

VALID_USERS = {
    "admin": "password123",
    "user": "123456"
}

study_info = {
    "name": "Национальный исследовательский университет ИТМО",
    "faculty": "Факультет информационных технологий и программирования", 
    "specialization": "Программная инженерия",
    "year": "2024",
    "photo_url": "/static/study_photo.jpg"
}

#  Функции для сохранения фильмов 
def load_movies():
    try:
        with open("movies_data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_movies(movies):
    with open("movies_data.json", "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False, indent=2)

new_movies = load_movies()

@app.post("/login")
async def login(request: Request):
    """
    ЗАДАНИЕ 1: /login с JSON аутентификацией
    ЗАДАНИЕ 2: Генерация JWT токена
    ЗАДАНИЕ 3: Ошибка при неверных учетных данных
    """
    try:
        # ЗАДАНИЕ 1: Принимает JSON
        data = await request.json()
        username = data.get("username")
        password = data.get("password")
        
        # ЗАДАНИЕ 1: Аутентификация
        if username not in VALID_USERS or VALID_USERS[username] != password:
            # ЗАДАНИЕ 3: Ошибка аутентификации
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # ЗАДАНИЕ 2: Создание JWT
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        expire = datetime.utcnow() + access_token_expires
        
        payload = {"sub": username, "exp": expire}
        token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
        
        return {"access_token": token, "token_type": "bearer"}
    
    except Exception as e:
        # ЗАДАНИЕ 3: Обработка ошибок
        raise HTTPException(status_code=400, detail=str(e))

def verify_token(authorization: str = Header(...)):
    """
    ЗАДАНИЕ 5: Проверка JWT в заголовке Authorization
    ЗАДАНИЕ 6: Обработка невалидных/просроченных токенов
    """
    try:
        # ЗАДАНИЕ 5: Извлечение токена
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.split(" ")[1]
        
        # ЗАДАНИЕ 5: Проверка токена
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return username
    
    except jwt.ExpiredSignatureError:
        # ЗАДАНИЕ 6: Просроченный токен
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        # ЗАДАНИЕ 6: Невалидный токен
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        # ЗАДАНИЕ 6: Общая ошибка
        raise HTTPException(status_code=401, detail="Authentication failed")

# ЗАДАНЕ 4 
@app.get("/add-movie", response_class=HTMLResponse)
async def add_movie_form(request: Request):
    """Форма добавления фильма"""
    return templates.TemplateResponse("add_movie.html", {"request": request})

@app.post("/add-movie")
async def create_movie(
    name: str = Form(...),
    director: str = Form(...),
    cost: int = Form(...),
    is_oscar_winner: bool = Form(False),
    description_file: UploadFile = File(None),
    cover_file: UploadFile = File(None),
    username: str = Depends(verify_token)  # ЗАДАНИЕ 4, 5: Защита endpoint'а
):
    """
    ЗАДАНИЕ 4: Защищенный endpoint
    ЗАДАНИЕ 5: Проверка JWT для каждого запроса
    """
    movie_id = len(new_movies) + 1
    
    description_filename = None
    if description_file:
        description_filename = f"desc_{movie_id}.txt"
        with open(f"static/{description_filename}", "wb") as f:
            f.write(await description_file.read())
    
    cover_filename = None
    if cover_file:
        file_extension = cover_file.filename.split('.')[-1]
        cover_filename = f"cover_{movie_id}.{file_extension}"
        with open(f"static/{cover_filename}", "wb") as f:
            f.write(await cover_file.read())
    
    movie = {
        "id": movie_id,
        "name": name,
        "director": director,
        "cost": cost,
        "is_oscar_winner": is_oscar_winner,
        "description_file": description_filename,
        "cover_file": cover_filename
    }
    
    new_movies.append(movie)
    save_movies(new_movies)

    return {"message": "Фильм добавлен", "id": movie_id, "added_by": username}

@app.get("/")
async def root():
    return RedirectResponse(url="/login-page")

@app.get("/study", response_class=HTMLResponse)
async def get_study_info(request: Request):
    return templates.TemplateResponse("study.html", {"request": request, "study_info": study_info})

@app.get("/movietop/")
async def get_all_movies():
    return movies_data

@app.get("/movietop/{movie_name}")
async def get_movie_by_name(movie_name: str):
    movie = next((m for m in movies_data if m.name.lower() == movie_name.lower()), None)
    if movie is None:
        raise HTTPException(status_code=404, detail="Фильм не найден")
    return movie

@app.get("/movietop/id/{movie_id}")
async def get_movie_by_id(movie_id: int):
    movie = next((m for m in movies_data if m.id == movie_id), None)
    if movie is None:
        raise HTTPException(status_code=404, detail="Фильм не найден")
    return movie 

@app.get("/new-movies", response_class=HTMLResponse)
async def get_new_movies_html(request: Request):
    movies_with_covers = [
        {
            **movie,
            "cover_url": f"/cover/{movie['id']}" if movie['cover_file'] else None
        }
        for movie in new_movies
    ]
    return templates.TemplateResponse("movies_list.html", {
        "request": request, 
        "movies": movies_with_covers
    })

@app.get("/movie-description/{movie_id}")
async def get_movie_description(movie_id: int):
    movie = next((m for m in new_movies if m['id'] == movie_id), None)
    if not movie or not movie['description_file']:
        return {"error": "Описание не найдено"}
    return FileResponse(f"static/{movie['description_file']}")

@app.get("/cover/{movie_id}")
async def get_cover(movie_id: int):
    movie = next((m for m in new_movies if m['id'] == movie_id), None)
    if not movie or not movie['cover_file']:
        return {"error": "Cover not found"}
    return FileResponse(f"static/{movie['cover_file']}")

@app.get("/login-page", response_class=HTMLResponse)
async def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    
    new_movies = load_movies()
    print(f"Загружено {len(new_movies)} фильмов из файла")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8165,
        reload=True  
    )