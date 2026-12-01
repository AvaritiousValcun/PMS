FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
# Apply migrations, seed demo data once (no-op if already seeded), then serve.
CMD ["sh", "-c", "flask --app run db upgrade && flask --app run seed && gunicorn -b 0.0.0.0:5000 -w 2 run:app"]
