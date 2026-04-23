"""Telegram Mini App initData HMAC-SHA256 validation."""

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qs, unquote


def validate_init_data(init_data: str, bot_token: str, max_age_seconds: int = 86400) -> dict | None:
    """Validate Telegram WebApp initData.

    Returns the parsed data dict if valid, None if invalid.
    See: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
    """
    parsed = parse_qs(init_data, keep_blank_values=True)

    if "hash" not in parsed:
        return None

    received_hash = parsed.pop("hash")[0]

    # Check auth_date freshness
    if "auth_date" in parsed:
        auth_date = int(parsed["auth_date"][0])
        if time.time() - auth_date > max_age_seconds:
            return None

    # Build the data-check-string: sorted key=value pairs joined by \n
    data_check_parts = []
    for key in sorted(parsed.keys()):
        data_check_parts.append(f"{key}={parsed[key][0]}")
    data_check_string = "\n".join(data_check_parts)

    # Compute HMAC
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    computed_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(computed_hash, received_hash):
        return None

    # Parse user field if present
    result = {k: v[0] for k, v in parsed.items()}
    if "user" in result:
        result["user"] = json.loads(unquote(result["user"]))

    return result
