class Result:
    """The outcome of one operation (success flag, message, optional data)."""

    def __init__(self, success, message, data=None):
        self.success = success
        self.message = message
        self.data = data

    # Allows "if result:" to mean "if the operation succeeded".
    def __bool__(self):
        return self.success

    def __str__(self):
        return self.message
