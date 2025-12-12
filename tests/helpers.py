try:
    from langwatch import trace
except Exception:
    def trace(name: str):
        def decorator(func):
            return func
        return decorator
