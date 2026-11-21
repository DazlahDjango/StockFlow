
"""
Redis cache configuration.
"""

from ..base import env

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": env(
            "REDIS_CACHE_URL",
            default="redis://127.0.0.1:6379/1",
        ),
        "TIMEOUT": 300,
    }
}
