from fastapi import FastAPI, HTTPException, Form, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from models import movies_data
import uvicorn
import os
import json
import uuid
from datetime import datetime, timedelta

app = FastAPI(title="Movie Top 10 API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

sessions = {}

VALID_USERS = {
    "admin": "password123", 
    "user": "123456"
}

SESSION_EXPIRE_MINUTES = 2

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

def create_session(username: str):
    """Создание новой сессии"""
    session_token = str(uuid.uuid4())
    expire_time = datetime.utcnow() + timedelta(minutes=SESSION_EXPIRE_MINUTES)
    
    sessions[session_token] = {
        "username": username,
        "created_at": datetime.utcnow(),
        "expires_at": expire_time,
        "last_accessed": datetime.utcnow()
    }
    
    return session_token, expire_time

def validate_session(session_token: str):
    """Проверка валидности сессии и обновление времени"""
    if session_token not in sessions:
        return None
    
    session = sessions[session_token]
    
    if datetime.utcnow() > session["expires_at"]:
        del sessions[session_token]
        return None
    
    new_expire_time = datetime.utcnow() + timedelta(minutes=SESSION_EXPIRE_MINUTES)
    sessions[session_token]["expires_at"] = new_expire_time
    sessions[session_token]["last_accessed"] = datetime.utcnow()
    
    return session

@app.post("/login")
async def login(request: Request, response: Response):
    """
    ЗАДАЧА B: Аутентификация через форму/JSON с установкой сессионной куки
    """
    try:
        content_type = request.headers.get("content-type", "")
        
        if "application/json" in content_type:
            data = await request.json()
            username = data.get("username")
            password = data.get("password")
        else:
            form_data = await request.form()
            username = form_data.get("username")
            password = form_data.get("password")
        
        if username not in VALID_USERS or VALID_USERS[username] != password:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        session_token, expire_time = create_session(username)
        
        response.set_cookie(
            key="session_token",
            value=session_token,
            httponly=True,
            secure=False,
            max_age=SESSION_EXPIRE_MINUTES * 60,
            samesite="lax"
        )
        
        return {"message": "Login successful", "username": username}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/user")
async def get_user_profile(request: Request):
    """
    ЗАДАЧА B: Защищенный маршрут, требующий сессионную куку
    Возвращает профиль пользователя и все фильмы
    """
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        return JSONResponse(
            status_code=401,
            content={"message": "Unauthorized"}
        )
    
    session = validate_session(session_token)
    
    if not session:
        response = JSONResponse(
            status_code=401,
            content={"message": "Unauthorized"}
        )
        response.delete_cookie("session_token")
        return response
    
    now = datetime.utcnow()
    user_info = {
        "username": session["username"],
        "session_created": session["created_at"].isoformat(),
        "session_expires": session["expires_at"].isoformat(),
        "last_accessed": session["last_accessed"].isoformat(),
        "current_time": now.isoformat(),
        "session_duration_seconds": int((now - session["created_at"]).total_seconds()),
        "time_until_expiry_seconds": int((session["expires_at"] - now).total_seconds()),
        "session_token": session_token
    }
    
    original_movies = [movie.dict() for movie in movies_data]
    all_movies = original_movies + new_movies
    
    return {
        "user_profile": user_info,
        "movies": all_movies,
        "total_movies_count": len(all_movies)
    }

@app.get("/login-page", response_class=HTMLResponse)
async def login_form(request: Request):
    """HTML форма для входа"""
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/")
async def root():
    return RedirectResponse(url="/login-page")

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