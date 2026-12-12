"""Shared test environment for worker-service.

The rate-limit store defaults to MongoDB in production; tests force the
bounded in-memory path so no database is required.
"""
import os

os.environ.setdefault("RATE_LIMIT_STORE", "memory")
os.environ.setdefault("ALLOW_LEGACY_UNSTAMPED", "1")
