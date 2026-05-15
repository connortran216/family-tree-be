from ninja import Schema


class ErrorResponse(Schema):
    detail: str


class BadRequestResponse(ErrorResponse):
    pass


class NotFoundResponse(ErrorResponse):
    pass


class ConflictResponse(ErrorResponse):
    pass

