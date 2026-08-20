class APIError(Exception):
    """Erreur métier levée par les services, convertie en JSON par le gestionnaire global."""

    def __init__(self, message, status_code=400, payload=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload or {}

    def to_dict(self):
        body = {"error": {"message": self.message, "status": self.status_code}}
        body["error"].update(self.payload)
        return body


class NotFoundError(APIError):
    def __init__(self, message="Ressource introuvable"):
        super().__init__(message, status_code=404)


class ConflictError(APIError):
    def __init__(self, message="Conflit"):
        super().__init__(message, status_code=409)


class ForbiddenError(APIError):
    def __init__(self, message="Accès refusé"):
        super().__init__(message, status_code=403)


class UnauthorizedError(APIError):
    def __init__(self, message="Authentification requise"):
        super().__init__(message, status_code=401)
