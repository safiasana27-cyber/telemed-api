from functools import wraps
from flask_jwt_extended import get_jwt, verify_jwt_in_request
from app.errors import ForbiddenError


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in roles:
                raise ForbiddenError(f"rôle requis: {', '.join(roles)}")
            return fn(*args, **kwargs)

        return wrapper

    return decorator
