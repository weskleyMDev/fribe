FROM python:3.13-slim

# Instala uv com versão fixada
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Primeiro instala somente as dependências
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project

# Copia o código
COPY . .

RUN sed -i 's/\r$//' entrypoint.sh \
    && chmod +x entrypoint.sh

# Instala o projeto
RUN uv sync --frozen \
    && chmod +x entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]

CMD ["uv", "run", "--no-sync", "uvicorn", "fribe_api.v1.main:app", "--host", "0.0.0.0", "--port", "8000"]