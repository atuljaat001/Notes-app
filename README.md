# Docker Notes App

A small notes application created to revise Docker, Docker Compose, networking, frontend/backend communication, and database concepts.

## Services

- **Frontend:** Nginx serves the HTML/CSS/JavaScript app and proxies `/api` requests.
- **Backend:** Flask REST API on port `8080`.
- **Database:** MySQL 8.0 stores notes.

## Project Structure

```text
frontend/   Nginx frontend and Dockerfile
backend/    Flask API and Dockerfile
compose.yaml
.env
```

## Setup

Create a `.env` file in the project root:

```env
MYSQL_ROOT_PASSWORD=your_root_password
MYSQL_DATABASE=appdb
MYSQL_USER=appuser
MYSQL_PASSWORD=your_password
```

Start the existing local Docker images:

```bash
docker compose up -d
```

Open `http://localhost`.

## Build Images

If source files or Dockerfiles change, uncomment the `build` sections in `compose.yaml`, then run:

```bash
docker compose up -d --build
```

Alternatively, build the services explicitly:

```bash
docker build -t frontend:latest ./frontend
docker build -t backend:latest ./backend
docker compose up -d
```

## Useful Commands

```bash
docker compose ps
docker compose logs -f
docker compose down
```