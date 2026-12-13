from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        fields: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields
        self.headers = headers or {}


def _body(code: str, message: str, fields: dict[str, str] | None = None) -> dict:
    error = {"code": code, "message": message}
    if fields:
        error["fields"] = fields
    return {"error": error}


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(exc: ApiError):
        return jsonify(_body(exc.code, exc.message, exc.fields)), exc.status, exc.headers

    @app.errorhandler(HTTPException)
    def handle_http_error(exc: HTTPException):
        response = exc.get_response()
        response.data = app.json.dumps(_body("http_error", exc.description or exc.name))
        response.content_type = "application/json"
        return response
