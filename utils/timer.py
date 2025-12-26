from time import time
from functools import wraps

class Timer:
    def __init__(self):
        self.start_time = None
        self.end_time = None

    def __call__(self, func):
        """Allows the Timer instance to be used as a decorator"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            self.start_time = time()
            result = func(*args, **kwargs)
            self.end_time = time()
            elapsed = self.end_time - self.start_time
            # return original result + elapsed seconds
            return (*result, elapsed) if isinstance(result, tuple) else (result, elapsed)
        return wrapper

    def refresh(self):
        self.start_time = None
        self.end_time = None
