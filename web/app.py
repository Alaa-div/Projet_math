"""CryptoLab web application (Flask).

Flask is only the bridge between the browser and the Python laboratories: pages are rendered
with Jinja2, and every calculation is delegated to `algorithms/` and `education/`.

Run from the project root:
    python -m flask --app web.app run --debug
"""

import sys
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:       # make `algorithms`, `education`, `utils` importable
    sys.path.insert(0, str(PROJECT_ROOT))

from education.catalog import get_module, modules_in  # noqa: E402
from web.routes.api import api_bp  # noqa: E402

GROUP_TITLES = {"mathematics": "Mathematics Laboratory", "cryptography": "Cryptography Laboratory"}
CRYPTO_PAGES = {"rsa": ("RSA", "RSA", "rsa.html"), "diffie-hellman": ("Diffie–Hellman", "Diffie–Hellman", "diffie_hellman.html")}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
    app.register_blueprint(api_bp)

    # ---- Pages ----------------------------------------------------------------------
    @app.context_processor
    def navigation():
        return {"math_modules": modules_in("mathematics"), "group_titles": GROUP_TITLES}

    @app.get("/")
    def home():
        return render_template("index.html", active="home")

    @app.get("/mathematics")
    def mathematics():
        return render_template("group.html", active="mathematics", group="mathematics", modules=modules_in("mathematics"))

    @app.get("/mathematics/<slug>")
    def math_module(slug: str):
        module = get_module(slug)
        if module is None or module.group != "mathematics":
            abort(404)
        config = {"slug": module.slug,
                  "fields": [{"name": f.name, "optional": f.optional} for f in module.fields],
                  "examples": [{"label": label, "values": values} for label, values in module.examples]}
        return render_template("module.html", active="mathematics", module=module, config=config)

    @app.get("/cryptography")
    def cryptography():
        return render_template("group.html", active="cryptography", group="cryptography", modules=[])

    @app.get("/cryptography/<page>")
    def crypto_module(page: str):
        if page not in CRYPTO_PAGES:
            abort(404)
        return render_template(CRYPTO_PAGES[page][2], active="cryptography", page=page)

    # ---- Error handling ---------------------------------------------------------------
    def wants_json() -> bool:
        return request.path.startswith("/api/")

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        if wants_json():
            messages = {404: "This API endpoint does not exist.", 405: "This HTTP method is not allowed here.",
                        413: "The request is too large."}
            return jsonify(ok=False, error=messages.get(error.code, error.name)), error.code
        return render_template("error.html", code=error.code, title=error.name, active=""), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled error: %s", error)      # details stay in the server log
        if wants_json():
            return jsonify(ok=False, error="Internal server error."), 500
        return render_template("error.html", code=500, title="Internal Server Error", active=""), 500

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        return response

    return app


app = create_app()
