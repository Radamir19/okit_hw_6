import secrets

import pytest


@pytest.fixture
def sample_password():
    return secrets.token_urlsafe(20)
