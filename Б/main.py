from fastapi import FastAPI, Form, UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse,RedirectResponse
from fastapi.templating import Jinja2Templates
import uvicorn
import os
import json

app = FastAPI(title="Movie API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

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

# ЗАДАЧА Б.1: Форма добавления фильмов (4 поля)
@app.get("/add-movie", response_class=HTMLResponse)
async def add_movie_form(request: Request):
    return templates.TemplateResponse("add_movie.html", {"request": request})

# ЗАДАЧА Б.1 + Б.2: Добавление фильма с загрузкой файлов
@app.post("/add-movie")
async def create_movie(
    name: str = Form(...),           
    director: str = Form(...),       
    cost: int = Form(...),           
    is_oscar_winner: bool = Form(False),  
    description_file: UploadFile = File(None),  
    cover_file: UploadFile = File(None)         
):
    movie_id = len(new_movies) + 1
    
    # ЗАДАЧА Б.2: Загрузка файла описания
    description_filename = None
    if description_file:
        description_filename = f"desc_{movie_id}.txt"
        with open(f"static/{description_filename}", "wb") as f:
            f.write(await description_file.read())
    
    # ЗАДАЧА Б.2: Загрузка файла обложки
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

    return {"message": "Фильм добавлен", "id": movie_id}

# ЗАДАЧА Б.3: Вывод данных о фильме с фото
@app.get("/movies", response_class=HTMLResponse)
async def get_movies_html(request: Request):
    movies_with_covers = [
        {
            **movie,
            "cover_url": f"/static/{movie['cover_file']}" if movie['cover_file'] else None
        }
        for movie in new_movies
    ]
    return templates.TemplateResponse("movies.html", {
        "request": request, 
        "movies": movies_with_covers
    })

@app.get("/")
async def root():
    return RedirectResponse(url="/add-movie")

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    
    new_movies = load_movies()
    print(f"Загружено {len(new_movies)} фильмов")
    
    uvicorn.run("main:app", host="127.0.0.1", port=8165, reload=True)