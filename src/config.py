import os
from dotenv import load_dotenv

load_dotenv()

TENANT_ID =  os.getenv("TENANT_ID")
CLIENT_ID = os.getenv("CLIENT_ID")
descovery_info = """
{
  "resource": "mcp://your-company.com/mcp",
  "authorization_servers": [
    "https://login.microsoftonline.com/TENANT_ID/oauth2/v2.0"
  ],
  "scopes_supported": [
    "api://CLIENT_ID/mcp.read",
    "api://CLIENT_ID/mcp.write"
  ],
  "bearer_methods_supported": ["header"],
  "resource_documentation": "https://your-company.com/mcp/docs",
  "mcp_version": "2024-11-05",
  "mcp_capabilities": ["tools", "resources"],
  "mcp_endpoints": {
    "tools": "/mcp/tools",
    "resources": "/mcp/resources"
  },
  "token_endpoint": "https://login.microsoftonline.com/TENANT_ID/oauth2/v2.0/token",
  "authorization_endpoint": "https://login.microsoftonline.com/TENANT_ID/oauth2/v2.0/authorize",
  "jwks_uri": "https://login.microsoftonline.com/TENANT_ID/discovery/v2.0/keys",
  "issuer": "https://sts.windows.net/TENANT_ID/",
  "audience": "api://CLIENT_ID"
}
""".replace("TENANT_ID", TENANT_ID).replace("CLIENT_ID", CLIENT_ID)



class Settings:
    METADATA_JSON_RESPONSE: str = os.environ.get("METADATA_JSON_RESPONSE", descovery_info)
    RESOURCE_METADATA_URL: str = os.environ.get("RESOURCE_METADATA_URL", "http://localhost:10000/mcp")


    # Server Port
    PORT: int = int(os.environ.get("PORT", 10000))

    #def __post_init__(self):


settings = Settings()
