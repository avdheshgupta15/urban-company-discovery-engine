import os
import requests

from decimal import Decimal
from urllib.parse import urlparse


class CloudBudget:

    VERSION = "8.0"

    LIMITS = {
        "development": 500000,
        "public": 4500000
    }

    PREFIX = "uc:discovery:v8:budget:"

    RESERVE_SCRIPT = """
    local current = redis.call('GET', KEYS[1])

    if not current then
        return {-2, 0}
    end

    local used = tonumber(current)
    local amount = tonumber(ARGV[1])
    local limit = tonumber(ARGV[2])

    if not used or used < 0 then
        return {-3, 0}
    end

    if amount <= 0 then
        return {-3, used}
    end

    if used + amount > limit then
        return {0, used}
    end

    local updated = redis.call(
        'INCRBY', KEYS[1], amount
    )

    return {1, updated}
    """

    def __init__(self, pool="development"):

        if pool not in self.LIMITS:
            raise ValueError("Invalid budget pool")

        self.pool = pool
        self.limit = self.LIMITS[pool]
        self.key = self.PREFIX + pool

        self.url = os.environ.get(
            "UPSTASH_REDIS_REST_URL", ""
        ).strip().rstrip("/")

        self.token = os.environ.get(
            "UPSTASH_REDIS_REST_TOKEN", ""
        ).strip()

        parsed = urlparse(self.url)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or not parsed.hostname.endswith(".upstash.io")
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
            or parsed.path not in {"", "/"}
            or not self.token
        ):

            raise RuntimeError(
                "Redis configuration unavailable or invalid"
            )

    def command(self, *args):

        try:

            response = requests.post(
                self.url,
                headers={
                    "Authorization":
                        "Bearer " + self.token
                },
                json=list(args),
                timeout=10,
                allow_redirects=False
            )

            response.raise_for_status()

            data = response.json()

            if "error" in data or "result" not in data:

                raise RuntimeError(
                    "Budget storage command failed"
                )

            return data["result"]

        except Exception:

            raise RuntimeError(
                "Budget storage unavailable; "
                "external AI calls must be disabled"
            ) from None

    def initialize(self):

        # Administrative initialization only.
        # NX prevents overwriting an existing balance.

        return self.command(
            "SET", self.key, "0", "NX"
        )

    def used_micro_usd(self):

        result = self.command("GET", self.key)

        if result is None:

            raise RuntimeError(
                "Budget ledger not initialized"
            )

        used = int(result)

        if used < 0:

            raise RuntimeError(
                "Invalid budget ledger"
            )

        return used

    def remaining(self):

        return (
            Decimal(
                max(0, self.limit - self.used_micro_usd())
            )
            / Decimal(1000000)
        )

    def reserve(self, micro_usd):

        if (
            not isinstance(micro_usd, int)
            or isinstance(micro_usd, bool)
            or micro_usd <= 0
        ):

            raise ValueError(
                "Invalid reservation amount"
            )

        result = self.command(
            "EVAL",
            self.RESERVE_SCRIPT,
            "1",
            self.key,
            str(micro_usd),
            str(self.limit)
        )

        if (
            not isinstance(result, list)
            or len(result) != 2
        ):

            raise RuntimeError(
                "Invalid reservation response"
            )

        status, used = map(int, result)

        if status == 0:

            raise PermissionError(
                "Authorized API allocation exhausted"
            )

        if status != 1:

            raise RuntimeError(
                "Budget reservation rejected"
            )

        return {
            "reserved_micro_usd": micro_usd,
            "used_micro_usd": used,
            "remaining_micro_usd":
                self.limit - used
        }
