FROM python:3.12-slim

# Show Python logs right away in "docker logs"
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as a normal user, not root
RUN useradd -m appuser
USER appuser

EXPOSE 8080
CMD ["python", "app.py"]
