class EventBus:
    """
    Simple synchronous event bus.

    Later this will publish to
    Celery, Kafka or RabbitMQ.
    """

    @staticmethod
    def publish(event):
        print(
            f"[EVENT] {event.__class__.__name__}"
        )
