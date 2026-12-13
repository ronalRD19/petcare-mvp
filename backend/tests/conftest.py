from datetime import datetime

import pytest

LUNES = datetime(2026, 12, 7, 9, 0)


@pytest.fixture
def ahora():
    return LUNES
