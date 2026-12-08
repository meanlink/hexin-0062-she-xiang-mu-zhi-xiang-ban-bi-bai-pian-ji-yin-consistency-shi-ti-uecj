import os

# core.config reads these at import time; tests never open the real services.
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("PROJECT_ID", "hexin-test")
os.environ.setdefault("JWT_SECRET", "test-secret-test-secret-test-secret-0123456789")

import sys
from pathlib import Path

# Make `import core` / `import domain` work without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
