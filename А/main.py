from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from models import Movietop, movies_data
import uvicorn
import os

app = FastAPI(title="Movie Top 10 API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ЗАДАНИЕ 2: Данные об учебе
study_info = {
    "name": "Национальный исследовательский университет ИТМО",
    "faculty": "Факультет информационных технологий и программирования", 
    "specialization": "Программная инженерия",
    "year": "2024",
    "photo_url": "/static/study_photo.jpg"
}

from fastapi.responses import RedirectResponse

@app.get("/")
async def root():
    return RedirectResponse(url="/study")

# ЗАДАНИЕ 3.3: Поиск фильма по названию
@app.get("/movietop/{movie_name}")
async def get_movie_by_name(movie_name: str):
    movie = next((m for m in movies_data if m.name.lower() == movie_name.lower()), None)
    if movie is None:
        raise HTTPException(status_code=404, detail="Фильм не найден")
    return movie

# ЗАДАНИЕ 2: Страница с информацией об учебе
@app.get("/study", response_class=HTMLResponse)
async def get_study_info(request: Request):
    return templates.TemplateResponse("study.html", {"request": request, "study_info": study_info})

# ЗАДАНИЕ 1: Запуск сервера
if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8165,
        reload=True  
    )