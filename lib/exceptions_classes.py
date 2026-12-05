
class BaseAppException(Exception):
    def __init__(self, status_code: int, message:str):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ResourcesNotFound(BaseAppException):
    def __init__(self, message: str):
        super().__init__(status_code=404, message=message)

class ValidationException(BaseAppException):
    def __init__(self, message:str):
        super().__init__(status_code=400, message=message)

class UnauthorizedException(BaseAppException):
    def __init__(self, message:str):
        super().__init__(message=message, status_code=401)
        