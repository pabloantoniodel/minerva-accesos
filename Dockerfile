# Minerva Accesos - Control de accesos y fichaje
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
ENV PYTHONUNBUFFERED=1

EXPOSE 5001
# Escuchar en todas las interfaces para que el puerto sea accesible desde el host
CMD ["sh", "-c", "exec gunicorn -b 0.0.0.0:${PORT:-5001} -w 2 run:app"]
