"""Gradio OME-Zarr viewer for CZI AI Learning Week 2025."""

from gradio_ome_zarr_demo.converters import (
    combine_labels,
    get_axis_names,
    get_axis_units,
    get_name,
    get_scales,
    get_translations,
    pos_to_spatial_image,
)

__all__ = [
    "pos_to_spatial_image",
    "get_translations",
    "get_scales",
    "get_axis_names",
    "get_axis_units",
    "get_name",
    "combine_labels",
]


def main() -> None:
    """Launch the Gradio OME-Zarr viewer.

    Future implementation will launch the Gradio app.
    For now, use 'download-zarr-data' to get workshop data.
    """
    print("Gradio app not yet implemented.")
    print("Use 'download-zarr-data' to download the workshop dataset.")
    print("\nAvailable utilities:")
    print("  - pos_to_spatial_image: Convert iohub Position to spatial_image xarray")
    print("  - get_translations, get_scales, get_axis_names, get_axis_units")
    print("  - combine_labels: Combine multiple label arrays")
