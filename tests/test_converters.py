"""Tests for the converters module."""

import numpy as np
import pytest
import xarray as xr

from gradio_ome_zarr_demo.converters import (
    combine_labels,
    get_axis_names,
    get_axis_units,
    get_name,
    get_scales,
    get_translations,
    pos_to_spatial_image,
)


def test_get_translations(sample_position):
    """Test spatial translation extraction from Position."""
    translations = get_translations(sample_position)

    assert translations is not None
    assert isinstance(translations, dict)
    assert len(translations) == 5  # T, C, Z, Y, X
    assert all(isinstance(v, (int, float)) for v in translations.values())


def test_get_scales_from_position(sample_position):
    """Test pixel/voxel scale extraction from Position."""
    scales = get_scales(sample_position)

    assert scales is not None
    assert isinstance(scales, dict)
    assert len(scales) == 5  # T, C, Z, Y, X
    # All scales should be positive
    assert all(s > 0 for s in scales.values())
    # Check expected scale values from infection.zarr
    assert scales["t"] == 1.0
    assert scales["c"] == 1.0
    assert abs(scales["z"] - 0.0348) < 0.001
    assert abs(scales["y"] - 0.1494) < 0.001
    assert abs(scales["x"] - 0.1494) < 0.001


def test_get_axis_names(sample_position):
    """Test axis name extraction from Position."""
    names = get_axis_names(sample_position)

    assert names is not None
    assert isinstance(names, dict)
    # Should be identity mapping
    for k, v in names.items():
        assert k == v
    # Should have all 5 dimensions
    assert len(names) == 5
    expected_axes = {"t", "c", "z", "y", "x"}
    assert set(names.keys()) == expected_axes


def test_get_axis_units(sample_position):
    """Test axis unit extraction from Position."""
    units = get_axis_units(sample_position)

    assert units is not None
    assert isinstance(units, dict)
    # Should exclude channel axis
    assert "c" not in units
    # Should have T, Z, Y, X
    assert len(units) == 4


def test_get_name(sample_position):
    """Test position name extraction."""
    name = get_name(sample_position)

    # May be None or a string
    assert name is None or isinstance(name, str)


def test_pos_to_spatial_image_basic(sample_position):
    """Test full Position → spatial_image conversion."""
    spatial_img = pos_to_spatial_image(sample_position)

    # Verify it's an xarray DataArray
    assert isinstance(spatial_img, xr.DataArray)
    assert hasattr(spatial_img, "dims")
    assert hasattr(spatial_img, "coords")

    # Verify expected dimensions (t, c, z, y, x from infection.zarr)
    expected_dims = ("t", "c", "z", "y", "x")
    assert spatial_img.dims == expected_dims

    # Verify data shape matches original (14, 3, 10, 800, 1100)
    assert spatial_img.shape == (14, 3, 10, 800, 1100)
    assert spatial_img.shape == sample_position.data.shape


def test_pos_to_spatial_image_has_coords(sample_position):
    """Test that converted spatial_image has proper coordinates."""
    spatial_img = pos_to_spatial_image(sample_position)

    # Should have coordinates for each dimension
    assert "t" in spatial_img.coords
    assert "c" in spatial_img.coords
    assert "z" in spatial_img.coords
    assert "y" in spatial_img.coords
    assert "x" in spatial_img.coords


def test_pos_to_spatial_image_channel_names(sample_position):
    """Test that channel names are preserved in conversion."""
    spatial_img = pos_to_spatial_image(sample_position)

    # Check channel coordinate has correct names
    channel_coords = spatial_img.coords["c"].values
    expected_channels = ["Phase3D", "nuclei_DAPI", "virus_mCherry"]
    assert list(channel_coords) == expected_channels


def test_pos_to_spatial_image_with_custom_name(sample_position):
    """Test conversion with custom position name."""
    custom_name = "test_position"
    spatial_img = pos_to_spatial_image(sample_position, pos_name=custom_name)

    assert spatial_img.name == custom_name


def test_pos_to_spatial_image_data_type(sample_position):
    """Test that data type is preserved."""
    spatial_img = pos_to_spatial_image(sample_position)

    # Should be float32 for infection.zarr
    assert spatial_img.dtype == np.float32


def test_combine_labels_basic():
    """Test basic label combination."""
    # Create simple test arrays
    nuclei = xr.DataArray(
        np.array([[[1, 1], [0, 0]]]),
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="test_nuclei",
    )

    cytoplasm = xr.DataArray(
        np.array([[[0, 0], [2, 2]]]),
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="test_cytoplasm",
    )

    # Note: combine_labels expects z dimension, so add it
    nuclei = nuclei.expand_dims({"z": [0]})
    cytoplasm = cytoplasm.expand_dims({"z": [0]})

    combined = combine_labels(nuclei, cytoplasm)

    # Verify structure
    assert isinstance(combined, xr.DataArray)
    assert combined.dims == ("t", "c", "z", "y", "x")
    assert combined.shape[1] == 2  # 2 channels

    # Verify channel names
    assert list(combined.coords["c"].values) == ["nuclei_labels", "non_nuclei_labels"]


def test_combine_labels_preserves_data():
    """Test that combine_labels preserves the label values."""
    # Create test data with specific values
    nuclei_data = np.array([[[1, 2], [3, 4]]])
    cytoplasm_data = np.array([[[5, 6], [7, 8]]])

    nuclei = xr.DataArray(
        nuclei_data,
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="test_labels",
    ).expand_dims({"z": [0]})

    cytoplasm = xr.DataArray(
        cytoplasm_data,
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="other_labels",
    ).expand_dims({"z": [0]})

    combined = combine_labels(nuclei, cytoplasm)

    # Check that original data is preserved
    np.testing.assert_array_equal(combined.isel(c=0).values, nuclei.transpose("t", "z", "y", "x").values)
    np.testing.assert_array_equal(combined.isel(c=1).values, cytoplasm.transpose("t", "z", "y", "x").values)


def test_combine_labels_name():
    """Test that combined labels get correct name."""
    nuclei = xr.DataArray(
        np.array([[[1]]]),
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="pos1_nuclei_labels",
    ).expand_dims({"z": [0]})

    cytoplasm = xr.DataArray(
        np.array([[[2]]]),
        dims=("t", "y", "x"),
        coords={"t": [0]},
        name="pos1_cytoplasm_labels",
    ).expand_dims({"z": [0]})

    combined = combine_labels(nuclei, cytoplasm)

    # Name should be derived from first part of nuclei name
    assert "pos1" in combined.name
    assert "combined_labels" in combined.name
