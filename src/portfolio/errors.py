"""One error body for every /api/v1 failure: {code, message, retryable, fields?}."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

_CODES = {401: "unauthenticated", 403: "forbidden", 404: "not_found", 405: "method_not_allowed",
          409: "record_changed", 413: "too_large", 422: "validation", 503: "unavailable",
          504: "timeout"}


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, retryable: bool = False,
                 fields: list | None = None):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message
        self.retryable, self.fields = retryable, fields


def error_response(status: int, code: str, message: str, retryable: bool = False,
                   fields: list | None = None) -> JSONResponse:
    body = {"code": code, "message": message, "retryable": retryable}
    if fields is not None:
        body["fields"] = fields
    return JSONResponse(body, status_code=status)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api(_: Request, exc: ApiError):
        return error_response(exc.status, exc.code, exc.message, exc.retryable, exc.fields)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException):
        code = _CODES.get(exc.status_code, "error")
        return error_response(exc.status_code, code, code.replace("_", " "),
                              retryable=exc.status_code in (503, 504))

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        # field names only: never echo input values (search text must not leak)
        fields = [{"field": ".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]),
                   "reason": e["type"]} for e in exc.errors()]
        return error_response(422, "validation", "invalid request", fields=fields)

    @app.exception_handler(Exception)
    async def _unexpected(_: Request, exc: Exception):
        return error_response(500, "internal", "internal error", retryable=False)
