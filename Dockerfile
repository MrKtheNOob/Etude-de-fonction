FROM python:3.13-slim

WORKDIR /app

# Install dependencies first: this layer is cached until uv.lock changes
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
ENV PATH="/app/.venv/bin:$PATH"

# Copy the rest of the code (.dockerignore keeps .venv, .git, etc. out)
COPY . .

# While still root: create the user, then give it the data folder
RUN useradd --create-home appuser
RUN mkdir -p /data && chown appuser /data
# From here on, everything (including the app) runs as appuser
USER appuser

# SQLite file lives in /data; mount a volume there to keep it
ENV DB_PATH=/data/feedback.db

# EXPOSE is documentation only; publish the port with -p when running
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
