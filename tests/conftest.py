"""Shared pytest fixtures."""

import pytest
import pandas as pd

from config.settings import RAW_DATA_DIR


@pytest.fixture(scope="session")
def datasets():
    return {
        path.stem: pd.read_csv(path)
        for path in RAW_DATA_DIR.glob("*.csv")
    }