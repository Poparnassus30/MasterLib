"""Autorisation de session HTTP locale ; aucun compte distant ni identité humaine vérifiée."""

import hmac


class LocalWebAuthorization:
    """Le lien privé master web donne les droits explicites de l'opérateur local."""

    PERMISSIONS = frozenset({"supervision.read", "uml.refresh", "trace.set"})

    def __init__(self, token: str):
        self._token = ("Bearer " + token).encode()

    def permits(self, authorization: str, permission: str) -> bool:
        return (permission in self.PERMISSIONS
                and hmac.compare_digest(authorization.encode(), self._token))
