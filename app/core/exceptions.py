
class SDMSException(Exception):

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        code: str = "SDMS_ERROR"
    ):
        self.message = message
        self.status_code = status_code
        self.code = code

        super().__init__(message)


class NotFoundException(SDMSException):

    def __init__(self, message: str):
        super().__init__(message, 404, "NOT_FOUND")


class ConflictException(SDMSException):

    def __init__(self, message: str):
        super().__init__(message, 409, "CONFLICT")


class ForbiddenException(SDMSException):

    def __init__(self, message: str):
        super().__init__(message, 403, "FORBIDDEN")


class BusinessRuleException(SDMSException):

    def __init__(self, message: str):
        super().__init__(
            message,
            422,
            "BUSINESS_RULE_VIOLATION"
        )
