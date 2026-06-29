"""Service d'authentification (multi-utilisateur, Python pur).

Gère les comptes utilisateurs et les sessions serveur :
- inscription / vérification de mot de passe (bcrypt via passlib) ;
- création / résolution / révocation de sessions (token opaque, stocké haché).

Le cookie de session porte un token aléatoire ; seul son SHA-256 est conservé
en base (table `sessions`). Connexion injectable comme les autres services,
pour les tests.
"""

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext

from backend.db import get_connection

# Durée de vie d'une session (30 jours — usage perso/proches, on privilégie le
# confort « rester connecté »).
SESSION_TTL = timedelta(days=30)

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


class EmailAlreadyUsed(Exception):
    """Inscription avec un email déjà pris."""


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class AuthService:
    def __init__(self, connection_factory=get_connection):
        self._connect = connection_factory

    # --- utilisateurs -----------------------------------------------------

    def register(self, email: str, password: str, display_name: str | None = None):
        """Crée un compte (ou pose le mot de passe d'un compte propriétaire
        pré-créé sans mot de passe). Renvoie le user créé/activé.

        Lève EmailAlreadyUsed si l'email a déjà un mot de passe défini.
        """
        email = email.strip().lower()
        pwd_hash = _pwd.hash(password)
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT id, password_hash FROM users WHERE email = ?", (email,)
            )
            row = c.fetchone()
            if row is not None:
                # Compte existant : on n'autorise que la « réclamation » d'un
                # compte sans mot de passe (ex. le propriétaire issu de la
                # migration). Sinon l'email est déjà pris.
                if row["password_hash"]:
                    raise EmailAlreadyUsed(email)
                c.execute(
                    "UPDATE users SET password_hash = ?, display_name = COALESCE(?, display_name) WHERE id = ?",
                    (pwd_hash, display_name, row["id"]),
                )
                user_id = row["id"]
            else:
                c.execute(
                    "INSERT INTO users (email, password_hash, display_name) VALUES (?, ?, ?)",
                    (email, pwd_hash, display_name),
                )
                user_id = c.lastrowid
            # Dote le nouvel utilisateur des catégories par défaut (idempotent).
            from backend.categories import seed_default_categories

            seed_default_categories(conn, user_id)
            conn.commit()
            return self._user_dict(c, user_id)
        finally:
            conn.close()

    def authenticate(self, email: str, password: str):
        """Renvoie le user si email + mot de passe correspondent, sinon None."""
        email = email.strip().lower()
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT id, password_hash FROM users WHERE email = ?", (email,)
            )
            row = c.fetchone()
            if row is None or not row["password_hash"]:
                # Toujours hacher pour ne pas révéler l'existence du compte par
                # le timing (mitigation de l'énumération d'emails).
                _pwd.dummy_verify()
                return None
            if not _pwd.verify(password, row["password_hash"]):
                return None
            return self._user_dict(c, row["id"])
        finally:
            conn.close()

    # --- sessions ---------------------------------------------------------

    def create_session(self, user_id: int) -> str:
        """Crée une session et renvoie le token en clair (à mettre en cookie)."""
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + SESSION_TTL
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                (_hash_token(token), user_id, expires_at.isoformat()),
            )
            conn.commit()
        finally:
            conn.close()
        return token

    def get_user_by_token(self, token: str):
        """Renvoie le user d'une session valide (non expirée), sinon None.

        Purge au passage une session expirée rencontrée.
        """
        if not token:
            return None
        token_hash = _hash_token(token)
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute(
                "SELECT user_id, expires_at FROM sessions WHERE token_hash = ?",
                (token_hash,),
            )
            row = c.fetchone()
            if row is None:
                return None
            if _parse_dt(row["expires_at"]) < datetime.now(timezone.utc):
                c.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
                conn.commit()
                return None
            return self._user_dict(c, row["user_id"])
        finally:
            conn.close()

    def revoke_session(self, token: str) -> None:
        """Supprime la session (logout). No-op si le token est inconnu."""
        if not token:
            return
        conn = self._connect()
        try:
            c = conn.cursor()
            c.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash_token(token),))
            conn.commit()
        finally:
            conn.close()

    # --- helpers ----------------------------------------------------------

    @staticmethod
    def _user_dict(cursor, user_id: int):
        cursor.execute(
            "SELECT id, email, display_name FROM users WHERE id = ?", (user_id,)
        )
        r = cursor.fetchone()
        return {"id": r["id"], "email": r["email"], "display_name": r["display_name"]}


def _parse_dt(value: str) -> datetime:
    """Parse un ISO timestamp, en garantissant un datetime timezone-aware (UTC)."""
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt
