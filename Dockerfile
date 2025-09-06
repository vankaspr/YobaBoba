FROM python:3.12.2-bookworm

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app
ENV PYTHONPATH=/app/src

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip wheel "poetry==2.1.3"
RUN poetry config virtualenvs.create false
COPY pyproject.toml poetry.lock ./
RUN poetry install --no-root

COPY . .

RUN mkdir -p /app/data/logs && chmod 777 /app/data/logs

RUN useradd -m -u 1000 user && chown -R user:user /app
USER user

CMD ["python", "-m", "src.main"]