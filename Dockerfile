FROM python:3.14-slim

RUN apt-get update && apt-get install -y \
    ca-certificates \
    libpq-dev \
    libpq-dev \
    && update-ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

CMD ["python", "-m", "bot.main"]
