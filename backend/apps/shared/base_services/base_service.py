from apps.shared.base_results import Result


class BaseService:
    """
    Base class for application services.
    """

    @staticmethod
    def success(
        payload=None,
        message="",
    ):
        return Result(
            success=True,
            payload=payload,
            message=message,
        )

    @staticmethod
    def failure(
        errors=None,
        message="",
    ):
        return Result(
            success=False,
            message=message,
            errors=errors or [],
        )
