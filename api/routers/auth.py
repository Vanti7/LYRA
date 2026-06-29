"""Routes d'authentification (inscription, connexion, session).

Session côté serveur via cookie httpOnly `lyra_session` (token opaque). Le
front n'a jamais accès au token en JavaScript (protection XSS).
"""

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status

from api.deps import SESSION_COOKIE, get_auth_service, get_current_user
from api.schemas import LoginIn, RegisterIn, UserOut
from backend.services.auth_service import SESSION_TTL, AuthService, EmailAlreadyUsed

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=int(SESSION_TTL.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=False,  # TODO prod : True (HTTPS) + samesite="none" si cross-site
        path="/",
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterIn,
    response: Response,
    auth: AuthService = Depends(get_auth_service),
):
    try:
        user = auth.register(payload.email, payload.password, payload.display_name)
    except EmailAlreadyUsed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cet email est déjà utilisé",
        )
    # Connexion immédiate après inscription.
    token = auth.create_session(user["id"])
    _set_session_cookie(response, token)
    return user


@router.post("/login", response_model=UserOut)
def login(
    payload: LoginIn,
    response: Response,
    auth: AuthService = Depends(get_auth_service),
):
    user = auth.authenticate(payload.email, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )
    token = auth.create_session(user["id"])
    _set_session_cookie(response, token)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    lyra_session: str | None = Cookie(default=None),
    auth: AuthService = Depends(get_auth_service),
):
    auth.revoke_session(lyra_session)
    response.delete_cookie(SESSION_COOKIE, path="/")


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
    return user
