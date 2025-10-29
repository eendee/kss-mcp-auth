from jwt import PyJWKClient, decode
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import json
import os
from config import settings

# === CONFIGURATION ===
TENANT_ID =  os.getenv("TENANT_ID")
CLIENT_ID= os.getenv("CLIENT_ID")
AUDIENCE = f"api://{CLIENT_ID}"
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}/v2.0"
JWKS_URL = f"https://login.microsoftonline.com/{TENANT_ID}/discovery/v2.0/keys"


_jwk_client = PyJWKClient(JWKS_URL)

def verify_jwt(token: str):
    """
    Verify a JWT using the JWKs endpoint. Returns the decoded payload or raises HTTPException.
    Supports both 'api://{CLIENT_ID}' and '{CLIENT_ID}' audience formats.
    """
    try:
        signing_key = _jwk_client.get_signing_key_from_jwt(token)
        print(f"Signing key found: {signing_key}")
        public_key = signing_key.key

        # First, decode without verification to check the actual audience in the token
        unverified_payload = decode(token, options={"verify_signature": False})
        token_audience = unverified_payload.get("aud")

        # Determine which audience format to use for verification
        # Azure AD can issue tokens with either 'api://{CLIENT_ID}' or '{CLIENT_ID}' as audience
        if token_audience == CLIENT_ID:
            # Token uses CLIENT_ID format
            verify_audience = CLIENT_ID
        elif token_audience == AUDIENCE:
            # Token uses api://CLIENT_ID format
            verify_audience = AUDIENCE
        else:
            # Try with the format in the token itself
            verify_audience = token_audience

        # Now verify with the correct audience
        payload = decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=verify_audience,
            issuer=f"https://sts.windows.net/{TENANT_ID}/",
            options={"verify_exp": True},
        )
        return payload
    except Exception as exc:
        print(f"JWT verification error: {exc}")
        raise HTTPException(status_code=401, detail="Invalid token") from exc

# Authentication middleware
class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/.well-known/"):
            return await call_next(request)

        try:
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                raise HTTPException(
                    status_code=401, detail="Missing or invalid authorization header"
                )

            token = auth_header.split(" ")[1]

            request_body = await request.body()

            try:
                request_data = json.loads(request_body.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                request_data = {}

            # scope validation can be added here if needed
            # is_tool_call = request_data.get("method") == "tools/call"
            # required_scopes = []
            # if is_tool_call:
            #     required_scopes = ["search:read"]

            try:
                verify_jwt(token)

            except Exception as e:
                print(f"Token validation error: {e}")
                raise HTTPException(status_code=401, detail="Token validation failed")

        except HTTPException as e:
            error_type = "unauthorized" if e.status_code == 401 else "forbidden"
            return JSONResponse(
                status_code=e.status_code,
                content={"error": error_type, "error_description": e.detail},
                headers={
                    "WWW-Authenticate": (
                        f'Bearer realm="OAuth", resource_metadata='
                        f'"{settings.RESOURCE_METADATA_URL}"'
                    )
                }
            )

        return await call_next(request)
