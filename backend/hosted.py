
from pathlib import Path
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from main import app

app.router.routes[:] = [
    r for r in app.router.routes
    if not (isinstance(r, APIRoute) and r.path == "/")
]

frontend = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/",
    StaticFiles(directory=str(frontend), html=True),
    name="frontend"
)
