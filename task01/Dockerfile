FROM python:3.11-slim

# Встановим рабочу директорию
WORKDIR /app

# Копіюємо файл залежностей та встановлюємо їх
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь код додатку в контейнер
COPY . .

# Відкриваємо порт 8000
EXPOSE 8000

# Команда для запуску додатку
CMD ["python", "seed.py"]