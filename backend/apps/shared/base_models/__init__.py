from .uuid_model import UUIDModel
from .timestamped import TimeStampedModel
from .soft_delete_model import SoftDeleteModel

# Create an alias so both TimestampedModel and TimeStampedModel work seamlessly
TimestampedModel = TimeStampedModel

__all__ = [
    "UUIDModel",
    "TimeStampedModel",
    "TimestampedModel",
    "SoftDeleteModel",
]