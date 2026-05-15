# Використовуємо офіційний образ Python як базовий
FROM python:3.9-slim-buster

# Встановлюємо системні залежності для Tkinter
# apt-get update оновлює список пакетів
# apt-get install -y встановлює Tk та інші необхідні бібліотеки
# --no-install-recommends зменшує кількість непотрібних пакетів
RUN apt-get update && apt-get install -y \
    tcl8.6-dev \
    tk8.6-dev \
    python3-tk \
    && rm -rf /var/lib/apt/lists/*

# Встановлюємо робочу директорію всередині контейнера
WORKDIR /app

# Копіюємо файл залежностей та встановлюємо їх
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь код вашого додатка в контейнер
COPY . .

# Якщо ваш додаток має веб-інтерфейс (наприклад, на Flask) і слухає на порту 5000,
# відкрийте цей порт.
EXPOSE 5000

# Команда для запуску вашого Flask-додатку за допомогою Gunicorn
CMD ["gunicorn", "-b", "0.0.0.0:5000", "main:app"]