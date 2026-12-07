"""Settings for the whole test run, set before the app is imported by any test file."""
import base64
import os
import tempfile

os.environ.update(
    DATA_DIR=tempfile.mkdtemp(),
    ADMIN_PASSWORD="a-long-test-password",
    SITE_URL="https://example.test",
    DODO_PAYMENTS_API_KEY="test-key",
    DODO_PRODUCT_INR="pdt_inr",
    DODO_PRODUCT_USD="pdt_usd",
    DODO_PAYMENTS_WEBHOOK_KEY="whsec_" + base64.b64encode(b"0123456789abcdef0123456789abcdef").decode(),
    DODO_PAYMENTS_BASE_URL="https://evil.example.com",
    LIVE_READINGS_OPEN="true",
)
