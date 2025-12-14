## Docker run
```bash
docker-compose up --build
```
## Manual run
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```
# Set up environment
uv sync

# Activate virtual environment
source .venv/bin/activate

# Run the server
uvicorn main:app --host 0.0.0.0 --port 8000