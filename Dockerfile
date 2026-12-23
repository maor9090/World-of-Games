FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY MainScores.py Score.py Utils.py db.py ./

ENV SCORES_HOST=0.0.0.0 \
    SCORES_PORT=5000 \
    MYSQL_HOST=mysql \
    MYSQL_PORT=3306 \
    MYSQL_DATABASE=games \
    PYTHONUNBUFFERED=1

EXPOSE 5000

CMD ["python", "MainScores.py"]
