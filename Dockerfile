FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY MainScores.py Score.py Utils.py ./

# test score, removed in Part 3
RUN echo 100 > /Scores.txt

ENV SCORES_FILE_PATH=/Scores.txt \
    SCORES_HOST=0.0.0.0 \
    SCORES_PORT=5000 \
    PYTHONUNBUFFERED=1

EXPOSE 5000

CMD ["python", "MainScores.py"]