# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Context

This is a workshop repository for **CZI AI Learning Week 2025 Build and Share** session. The goal is to teach iterative development using Claude Code to build interactive dashboards with Gradio for visualizing microscopy imaging data.

## Key Technologies

- **Gradio**: Interactive web UI framework for creating dashboards with minimal Python code
- **iohub**: Microscopy I/O library for reading/writing OME-Zarr format - <https://github.com/czbiohub-sf/iohub>
- **xarray**: Multi-dimensional labeled array library for data selection, slicing, and manipulation (select channels, timepoints, spatial regions, etc.)
- **spatial_image**: Format for xarray DataArrays with standardized spatial metadata for visualization

## Development Commands

```bash
# Install dependencies
uv sync --prerelease=allow

# Download workshop dataset to ./data/
download-zarr-data

# Run the main application
gradio-ome-zarr-demo

# Run tests (when implemented)
uv run python -m pytest

# Run a single test file (when implemented)
uv run python -m pytest tests/test_filename.py
```

**Important**: Always use `uv run` for running commands, never use system Python.

## Project Structure

```
src/gradio_ome_zarr_demo/
├── __init__.py          # Package initialization, exposes public API
├── download_data.py     # CLI tool for downloading workshop dataset
└── converters.py        # iohub → xarray spatial_image conversion utilities

tests/
├── conftest.py          # Pytest fixtures (dataset paths, sample data)
└── test_converters.py   # Tests for conversion functions
```

**Module purposes**:

- **__init__.py**: Exposes public API functions from converters module
- **download_data.py**: Downloads infection.zarr dataset from CZI public bucket
- **converters.py**: Converts iohub Position objects to xarray DataArrays with spatial metadata

Future modules (workshop goals):

- **app.py**: Interactive Gradio dashboard for exploring OME-Zarr data
- **visualization.py**: Image display, colormap, and contrast adjustment utilities

## Architecture Overview

### CLI Entry Point Pattern

The codebase follows a consistent pattern for CLI tools:

```python
def core_function(param1: type, param2: type) -> ReturnType:
    """Testable, library-usable core logic."""
    # Implementation
    return result

def main() -> None:
    """CLI wrapper with argparse."""
    parser = argparse.ArgumentParser(...)
    args = parser.parse_args()
    result = core_function(args.param1, args.param2)
    sys.exit(result)
```

This separation makes code both testable and reusable outside CLI context.

### Expected Data Flow

```
iohub loads OME-Zarr → xarray selects/slices data → gradio displays interactive UI
```

1. **iohub** opens and reads the hierarchical OME-Zarr structure
2. **xarray** provides coordinate-based selection (channels, timepoints, spatial regions)
3. **gradio** creates interactive controls and displays processed images

### OME-Zarr Data Structure

The workshop dataset (`infection.zarr`) follows this hierarchy:

```
Plate level (OME-Zarr v0.5):
├── Row: "C"
├── Column: "2"
└── Well: C/2
    ├── Position: C/2/000001
    │   └── Resolution level 0: (14, 3, 10, 800, 1100) float32
    └── Position: C/2/001000
        └── Resolution level 0: (14, 3, 10, 800, 1100) float32

Each Position (5D data):
├── T (time): 14 timepoints
├── C (channel): 3 channels
│   ├── 0: Phase3D (brightfield/phase contrast)
│   ├── 1: nuclei_DAPI (nuclear stain)
│   └── 2: virus_mCherry (viral marker)
├── Z (depth): 10 focal planes
├── Y (height): 800 pixels
└── X (width): 1100 pixels

Physical scale (TCZYX): [1.0, 1.0, 0.0348µm, 0.1494µm, 0.1494µm]
Chunk size: (1, 1, 10, 800, 1100)
Total size: ~2.8 GiB decompressed
```

**Key Points**:

- **Single resolution level**: No multi-scale pyramid in this dataset (only resolution level "0")
- **5D structure**: Time (T), Channel (C), Z-depth, Y, X dimensions
- **Two positions per well**: 000001 and 001000 represent different fields of view
- **Hierarchical navigation**: plate → well → position → select dimensions (T/C/Z)
- **Chunked storage**: Enables partial/lazy loading via xarray and iohub

## Code Patterns

### Type Hints
All functions should use type hints for parameters and return values.

### Docstrings
Public functions require comprehensive docstrings explaining purpose, arguments, and return values.

### Error Handling
- Check for external tool availability (see `download_data.py` wget check)
- Handle subprocess errors and user interrupts gracefully
- Provide clear error messages with actionable guidance
- Use appropriate exit codes for CLI tools

### Function Organization
Separate testable core logic from CLI/UI wrapper code to enable unit testing and code reuse.

## Data Format Notes

### iohub Integration

Expected usage pattern for loading:

```python
from iohub import open_ome_zarr

# Open the plate
store = open_ome_zarr("data/infection.zarr")

# Get available positions (returns generator of (path, Position) tuples)
positions = list(store.positions())  # [('C/2/000001', Position), ('C/2/001000', Position)]

# Access a specific position
path, position = positions[0]  # path='C/2/000001'

# Get position data (ImageArray with shape TCZYX)
data = position.data  # Shape: (14, 3, 10, 800, 1100)

# Get channel names
channels = position.channel_names  # ['Phase3D', 'nuclei_DAPI', 'virus_mCherry']

# Access underlying dask array (for lazy loading)
dask_arr = position.data.dask_array()  # Returns dask.array.Array
```

### xarray Integration

To use xarray for advanced selection, convert the Position to a spatial_image using the converters module:

```python
from gradio_ome_zarr_demo.converters import pos_to_spatial_image

# Convert to xarray with proper coordinates
spatial_img = pos_to_spatial_image(position)

# Now use xarray selection methods
# Select specific timepoint
frame_5 = spatial_img.sel(t=5)

# Select specific channel by index
dapi_channel = spatial_img.isel(c=1)  # nuclei_DAPI

# Select specific z-slice
mid_z = spatial_img.isel(z=5)

# Slice spatial region
roi = spatial_img.isel(y=slice(100, 300), x=slice(100, 300))

# Combine selections: single timepoint, single channel, max projection
single_frame = spatial_img.sel(t=0).isel(c=0).max(dim='z')
```

**Note**: The spatial_image DataArray uses lowercase dimension names (t, c, z, y, x). Use `.sel()` for label-based indexing or `.isel()` for integer-based indexing.

### spatial_image Conversion

The `converters` module provides utilities to convert iohub Position objects to spatial_image-compatible xarray DataArrays with proper spatial metadata:

```python
from iohub import open_ome_zarr
from gradio_ome_zarr_demo.converters import pos_to_spatial_image

# Open dataset
store = open_ome_zarr("data/infection.zarr")
positions = list(store.positions())
_, position = positions[0]

# Convert to spatial_image with metadata
spatial_img = pos_to_spatial_image(position, pos_name="my_position")

# Now has spatial metadata for visualization
print(spatial_img.coords)  # Includes proper spatial coordinates
print(spatial_img.dims)    # ('t', 'c', 'z', 'y', 'x')
print(spatial_img.shape)   # (14, 3, 10, 800, 1100)
```

**Conversion workflow**:

```
iohub Position → extract metadata → create xarray with spatial coords → spatial_image DataArray
```

**Available conversion utilities in `converters.py`**:

- `get_translations(position)` - Extract spatial translations from Position metadata
- `get_scales(position)` - Extract pixel/voxel scales from Position metadata
- `get_axis_names(position)` - Get axis name metadata
- `get_axis_units(position)` - Get axis unit metadata (micrometers, seconds, etc.)
- `get_name(position)` - Get position name from metadata
- `pos_to_spatial_image(position, pos_name=None)` - Full conversion with optional custom name
- `combine_labels(nuclei_labels, non_nuclei_labels)` - Combine multiple label arrays into multi-channel format

**Why spatial_image?**

The spatial_image format (xarray DataArray with standardized spatial metadata) enables:

- Coordinate-aware visualization libraries to correctly display scale bars
- Spatial transformations that preserve physical coordinates
- Integration with napari, vizarr, and other spatial viewers
- Clear separation between pixel indices and physical coordinates

**Example with actual infection.zarr data**:

```python
from iohub import open_ome_zarr
from gradio_ome_zarr_demo.converters import pos_to_spatial_image, get_scales

store = open_ome_zarr("data/infection.zarr")
_, position = list(store.positions())[0]

# Check scales
scales = get_scales(position)
# {'t': 1.0, 'c': 1.0, 'z': 0.0348, 'y': 0.1494, 'x': 0.1494}
# Z spacing: 0.0348 µm, XY spacing: 0.1494 µm

# Convert to spatial_image
spatial_img = pos_to_spatial_image(position)
# Shape: (14, 3, 10, 800, 1100) for T, C, Z, Y, X
# Channels: ['Phase3D', 'nuclei_DAPI', 'virus_mCherry']
```

## Import Conventions

**Standard imports for workshop code**:

```python
# iohub - OME-Zarr I/O (preferred: explicit function import)
from iohub import open_ome_zarr

# xarray - data manipulation
import xarray as xr

# Internal modules
from gradio_ome_zarr_demo.converters import pos_to_spatial_image

# Gradio - UI framework
import gradio as gr
```

**Rationale**: These conventions match the iohub documentation examples and make code intent clear to workshop participants.

## Workshop Design Principles

- **Iterative Development**: Build incrementally, test frequently
- **Interactive First**: Gradio enables rapid UI iteration
- **Lazy Loading**: Load only what's needed for current view
- **Clear Separation**: Keep I/O, processing, and UI logic distinct
