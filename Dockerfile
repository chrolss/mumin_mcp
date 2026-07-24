FROM python:3.12-slim

WORKDIR /app

# Install project dependencies
COPY pyproject.toml .
RUN pip install --no-cache-dir -e "."

COPY . .

EXPOSE 8765

CMD ["python", "run.py", "--port", "8765", "--host", "0.0.0.0"]
