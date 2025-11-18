"""Pytest configuration and fixtures for testing."""

from pathlib import Path

import pytest
from iohub import open_ome_zarr


@pytest.fixture
def workshop_data_path() -> Path:
    """Path to the workshop dataset.

    Returns
    -------
    Path
        Path to infection.zarr dataset.

    Raises
    ------
    pytest.skip
        If the workshop data hasn't been downloaded yet.
    """
    path = Path("data/infection.zarr")
    if not path.exists():
        pytest.skip("Workshop data not downloaded. Run 'download-zarr-data' first.")
    return path


@pytest.fixture
def sample_position(workshop_data_path):
    """Load the first position from the workshop dataset.

    Parameters
    ----------
    workshop_data_path
        Fixture providing path to the dataset.

    Returns
    -------
    Position
        The first position object from the infection.zarr dataset.

    Raises
    ------
    pytest.fail
        If no positions are found in the dataset.
    """
    store = open_ome_zarr(workshop_data_path)
    positions = list(store.positions())
    if not positions:
        pytest.fail("No positions found in workshop data")
    _, position = positions[0]  # Unpack (path, Position) tuple
    return position
