import json
import os
import sys
from .diagnose import diagnose, azure_client_from_env

incident = json.load(sys.stdin)
client = azure_client_from_env() if os.getenv("AZURE_OPENAI_ENDPOINT") else None
print(json.dumps(diagnose(incident, client), indent=2))
