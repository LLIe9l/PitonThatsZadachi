from pydantic import BaseModel
from typing import List

class Movietop(BaseModel):
    id: int
    name: str
    cost: int
    director: str

movies_data = [
    Movietop(id=1, name="Зеленая миля", cost=60000000, director="Фрэнк Дарабонт"),
    Movietop(id=2, name="Побег из Шоушенка", cost=25000000, director="Фрэнк Дарабонт"),
    Movietop(id=3, name="Форрест Гамп", cost=55000000, director="Роберт Земекис"),
    Movietop(id=4, name="Список Шиндлера", cost=22000000, director="Стивен Спилберг"),
    Movietop(id=5, name="Криминальное чтиво", cost=8000000, director="Квентин Тарантино"),
    Movietop(id=6, name="Начало", cost=160000000, director="Кристофер Нолан"),
    Movietop(id=7, name="Леон", cost=16000000, director="Люк Бессон"),
    Movietop(id=8, name="Король Лев", cost=45000000, director="Роджер Аллерс"),
    Movietop(id=9, name="Темный рыцарь", cost=185000000, director="Кристофер Нолан"),
    Movietop(id=10, name="Бойцовский клуб", cost=63000000, director="Дэвид Финчер")
]