import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock

# Must be set before any app module is imported
os.environ.setdefault("APP_CONFIG__DB__URL", "postgresql+asyncpg://test:test@localhost:5432/testdb")
os.environ.setdefault("APP_CONFIG__SMTP__HOST", "smtp.test.local")
os.environ.setdefault("APP_CONFIG__SMTP__PORT", "587")
os.environ.setdefault("APP_CONFIG__SMTP__USER", "test@test.local")
os.environ.setdefault("APP_CONFIG__SMTP__PASSWORD", "testpass")
os.environ.setdefault("APP_CONFIG__SMTP__SENDER_EMAIL", "noreply@test.local")

_ROOT = Path(__file__).parent
sys.path.insert(0, str(_ROOT))                 # tests_unit/ (fakes imports)
sys.path.insert(0, str(_ROOT.parent / "app"))  # app/

# Mock external modules with side-effects at import time
sys.modules.setdefault("fastapi_mail", MagicMock())
_email_mock = MagicMock()
_email_mock.send_verification_email = AsyncMock()
_email_mock.send_request_accepted_email = AsyncMock()
_email_mock.send_request_rejected_email = AsyncMock()
sys.modules.setdefault("emails", _email_mock)
sys.modules.setdefault("emails.service", MagicMock())
