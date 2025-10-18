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
    """
    try:
        signing_key = _jwk_client.get_signing_key_from_jwt(token)
        print(f"Signing key found: {signing_key}")
        public_key = signing_key.key
        payload = decode(
            token,
            public_key,
            algorithms=["RS256"],
            audience=AUDIENCE,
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
                raise HTTPException(status_code=401, detail="Missing or invalid authorization header")

            token = auth_header.split(" ")[1]

            request_body = await request.body()
            
     
            try:
                request_data = json.loads(request_body.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                request_data = {}
            
            is_tool_call = request_data.get("method") == "tools/call"
            
            # scope validation can be added here if needed
            # required_scopes = []
            # if is_tool_call:
            #     required_scopes = ["search:read"] 
            
            try:
                verify_jwt(token)
                
            except Exception as e:
                print(f"Token validation error: {e}")
                raise HTTPException(status_code=401, detail="Token validation failed")

        except HTTPException as e:
            return JSONResponse(
                status_code=e.status_code,
                content={"error": "unauthorized" if e.status_code == 401 else "forbidden", "error_description": e.detail},
                headers={
                    "WWW-Authenticate": f'Bearer realm="OAuth", resource_metadata="{settings.RESOURCE_METADATA_URL}"'
                }
            )

        return await call_next(request)
