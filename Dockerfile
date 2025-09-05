# Dockerfile
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app
COPY . .

# create a non-root user (good practice)
RUN addgroup --system app && adduser --system --ingroup app app
RUN mkdir -p /app/data && chmod 777 /app/data
USER app

EXPOSE 5000

# production: use gunicorn to serve the Flask app
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app", "--workers", "2"]
