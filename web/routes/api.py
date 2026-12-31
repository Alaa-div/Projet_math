"""JSON API.

One generic endpoint runs any module of the catalog:
    POST /api/modules/<slug>   body: {field: value, ...}   ->   {"ok": true, "report": {...}}
Routes only parse the request and format the response. Validation and every calculation
live in `utils.validation`, `algorithms` and `education`.
"""

from flask import Blueprint, jsonify, request

from education.catalog import get_module, suggestions
from education.report import report_to_dict
from utils.errors import InputError

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _json_object() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise InputError("The request body must be a JSON object.")
    return data


@api_bp.errorhandler(InputError)
def handle_input_error(error: InputError):
    """Only InputError messages are shown to the user; they are written for that purpose."""
    return jsonify(ok=False, error=str(error)), 400


@api_bp.post("/modules/<slug>")
def run_module(slug: str):
    module = get_module(slug)
    if module is None:
        return jsonify(ok=False, error="Unknown module."), 404
    body = _json_object()
    values = {field.name: body.get(field.name) for field in module.fields}
    return jsonify(ok=True, report=report_to_dict(module.run(values)))


@api_bp.post("/suggest")
def suggest():
    """Random primes for RSA and random parameters for Diffie-Hellman (all numbers as strings)."""
    return jsonify(ok=True, suggestions={
        key: {name: str(value) for name, value in group.items()} for key, group in suggestions().items()})
