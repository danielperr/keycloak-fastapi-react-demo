"""Main application module for the Keycloak demo backend."""

import logging
from collections.abc import Awaitable, Callable
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from jwt import PyJWKClient
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, Response

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# I'm using "keycloak" instead of "localhost", because this URL is being visited
# from the backend container to the keycloak container. Because we use a bridge
# network in docker-compose, we can use the container name as the host.
KEYCLOAK_URL = "http://keycloak:8080/realms/demo"
JWKS_URL = f"{KEYCLOAK_URL}/protocol/openid-connect/certs"

jwks_client = PyJWKClient(JWKS_URL)

class UserMiddleware(BaseHTTPMiddleware):
    """Middleware to extract and verify user from JWT token."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Process the request to extract user data from Authorization header."""
        auth_header = request.headers.get("Authorization")
        request.state.user = None
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                signing_key = jwks_client.get_signing_key_from_jwt(token)
                payload = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=["RS256"],
                    options={"verify_exp": True, "verify_aud": False},
                )
                request.state.user = payload
            except Exception:
                logger.exception("Token validation failed")
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid authentication token"},
                )

        return await call_next(request)


app.add_middleware(UserMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_headers=["*"],
    allow_methods=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(request: Request) -> dict:
    """Dependency to get the current user from the request state."""
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@app.get("/public")
async def public_route() -> dict:
    """Public endpoint accessible without authentication."""
    return {"message": "Hello from a public endpoint!"}


@app.get("/secure")
async def secure_route(user: Annotated[dict, Depends(get_current_user)]) -> dict:
    """Secure endpoint accessible only with a valid JWT token."""
    return {
        "message": "This is secret data!",
        "user_email": user.get("email"),
        "user_roles": user.get("realm_access", {}).get("roles", []),
    }
