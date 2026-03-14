FROM python:3.13-slim

WORKDIR /opt

COPY requirements.txt ./
COPY app.py models.py forms.py ./
COPY templates/ ./templates/
COPY static/ ./static/

RUN pip install --no-cache-dir -r requirements.txt \
    && useradd app \
    && chown -R app:app .

EXPOSE 8000

USER app

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
