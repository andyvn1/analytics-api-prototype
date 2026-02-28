"""Consistent JSON error responses."""
from flask import jsonify
from werkzeug.exceptions import HTTPException


def error_response(message: str, status: int):
    return jsonify({"error": message}), status


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http(exc: HTTPException):
        return error_response(exc.description, exc.code)

    @app.errorhandler(413)
    def handle_too_large(_):
        return error_response("File too large (max 50 MB).", 413)
