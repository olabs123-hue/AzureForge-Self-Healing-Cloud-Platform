import json
import sys
from .diagnose import diagnose
print(json.dumps(diagnose(json.load(sys.stdin)), indent=2))
