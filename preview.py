"""Run the static site and the sibling GEO API on loopback only."""
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

import uvicorn
from fastapi import HTTPException
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "bolshoi-geo-engine"))
import api_server
import crawler


def local_scan(url: str, city: str) -> crawler.Audit:
    # Let the engine read the unpublished site without making a public request.
    if urlsplit(url).hostname != "bolshoistore.ru":
        return api_server.isolated_scan(url, city)

    def read(address: str) -> crawler.Page:
        path = urlsplit(address).path
        if path not in ("/", "/llms.txt", "/sitemap.xml", "/robots.txt"):
            return crawler.Page(address, 404, "")
        source = ROOT / ("index.html" if path == "/" else path[1:])
        return crawler.Page(address, 200, source.read_text(encoding="utf-8"))

    return crawler.audit(url, city, read)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        app = api_server.create_app(Path(folder) / "reports.sqlite3", scan=local_scan)

        @app.get("/")
        @app.get("/{name}")
        def public_file(name: str = "index.html"):
            path = ROOT / name
            public = {".html", ".css", ".js", ".svg", ".png", ".txt", ".xml", ".pdf"}
            if (path.resolve().parent != ROOT or (path.suffix not in public and path.name != "services.json")
                    or not path.is_file() or path.name != name or ":" in name):
                raise HTTPException(404)
            return FileResponse(path)

        uvicorn.run(app, host="127.0.0.1", port=8731)
