FROM python:3.12.10

WORKDIR /app

RUN pip install poetry

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false

RUN poetry install --no-interaction --no-root

COPY . .

EXPOSE 8000

CMD ["poetry", "run", "uvicorn", "src.backend.app.main:app", "--port", "8000", "--host", "0.0.0.0"]