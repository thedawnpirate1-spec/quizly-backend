"""Isolated test configuration and API clients."""

import os

import pytest

os.environ.setdefault("DJANGO_SECRET_KEY", "test-only-secret-never-use-outside-tests-0123456789")


@pytest.fixture
def client():
    """Use a real cookie client with the approved frontend origin."""
    from rest_framework.test import APIClient

    return APIClient(HTTP_ORIGIN="http://127.0.0.1:5500")
