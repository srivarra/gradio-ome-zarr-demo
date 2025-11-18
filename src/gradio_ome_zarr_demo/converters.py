"""Convert iohub Position objects to spatial_image xarray DataArrays.

This module provides utilities for converting OME-Zarr data loaded via iohub
into xarray DataArrays with proper spatial metadata (spatial_image format).
"""

from collections import OrderedDict
from collections.abc import Hashable

import xarray as xr
from iohub.ngff import Position
from more_itertools import first, one
from spatial_image import to_spatial_image


def get_translations(pos: Position | xr.DataArray) -> dict[Hashable, float]:
    """Get the spatial translations of the position.

    Parameters
    ----------
    pos
        The position to get the translations from.

    Returns
    -------
    dict[Hashable, float]
        A dictionary mapping axis names to their translation values.
    """
    _translations: list[float] = pos.get_effective_translation("0")  # type: ignore
    return dict(zip(pos.axis_names, _translations, strict=True))


def get_scales(pos: Position | xr.DataArray) -> dict[Hashable, float] | list[float]:
    """Get the pixel/voxel scales of the position.

    Parameters
    ----------
    pos
        The position to get the scales from. If a DataArray, the scales are
        computed from the coordinates.

    Returns
    -------
    dict[Hashable, float] | list[float]
        A dictionary of axis names to scales for Position objects.
        A list of scales for DataArray objects.
    """
    match pos:
        case xr.DataArray():
            scales = OrderedDict()
            for coord in pos.coords:
                if coord != "c":
                    scale = pos.coords[coord].to_numpy()[1] - pos.coords[coord].to_numpy()[0]
                else:
                    scale = 1.0
                scales[coord] = float(scale)
            return list(scales.values())
        case Position():
            return dict(zip(pos.axis_names, pos.scale, strict=True))


def get_axis_names(pos: Position) -> dict[Hashable, str]:
    """Get the axis names of the position.

    Parameters
    ----------
    pos
        The position to get the axis names from.

    Returns
    -------
    dict[Hashable, str]
        A dictionary mapping axis names to themselves (identity mapping).
    """
    return dict(zip(pos.axis_names, pos.axis_names, strict=True))


def get_axis_units(pos: Position) -> dict[Hashable, str]:
    """Get the physical units for each axis of the position.

    Parameters
    ----------
    pos
        The position to get the axis units from.

    Returns
    -------
    dict[Hashable, str]
        A dictionary mapping axis names to their physical units.
        Only includes axes that have units defined (excludes channel axis).
    """
    _axis_units: list[str] = [p.unit for p in pos.axes if hasattr(p, "unit")]  # type: ignore
    _no_c_axes_names = [a for a in pos.axis_names if a != "c"]
    return dict(zip(_no_c_axes_names, _axis_units, strict=True))


def get_name(pos: Position) -> str | None:
    """Get the name of the position from its metadata.

    Parameters
    ----------
    pos
        The position to get the name from.

    Returns
    -------
    str | None
        The name of the position, or None if not available.
    """
    return one(pos.metadata.multiscales).name


def pos_to_spatial_image(pos: Position, pos_name: str | None = None) -> xr.DataArray:
    """Convert an iohub Position to a spatial_image xarray DataArray.

    This function extracts spatial metadata (scales, translations, axis names/units)
    from an iohub Position object and creates a properly formatted xarray DataArray
    that follows the spatial_image conventions.

    Parameters
    ----------
    pos
        The iohub Position object to convert.
    pos_name
        Optional name for the position. If not provided, will attempt to extract
        from position metadata.

    Returns
    -------
    xr.DataArray
        An xarray DataArray with spatial metadata including:
        - dims: Dimension names (T, C, Z, Y, X)
        - coords: Coordinate arrays with physical spacing
        - attrs: Spatial metadata (scales, translations, units)

    Examples
    --------
    >>> from iohub import open_ome_zarr
    >>> from gradio_ome_zarr_demo.converters import pos_to_spatial_image
    >>> store = open_ome_zarr("data/infection.zarr")
    >>> positions = list(store.positions())
    >>> _, position = positions[0]
    >>> spatial_img = pos_to_spatial_image(position)
    >>> print(spatial_img.dims)  # ('T', 'C', 'Z', 'Y', 'X')
    >>> print(spatial_img.shape)  # (14, 3, 10, 800, 1100)
    """
    pos_xr: xr.DataArray = to_spatial_image(
        array_like=pos.data.dask_array(),
        dims=pos.axis_names,
        scale=get_scales(pos),
        translation=get_translations(pos),
        axis_names=get_axis_names(pos),
        axis_units=get_axis_units(pos),
        c_coords=pos.channel_names,
        name=pos_name or get_name(pos) or "",
    )
    return pos_xr
