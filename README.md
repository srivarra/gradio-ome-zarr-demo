# Gradio OME-Zarr Demo

Interactive OME-Zarr viewer built with Gradio for the **CZI AI Learning Week 2025 Build and Share** session.

## Workshop Overview

This repository serves as scaffolding for learning how to use **Claude Code** to iteratively develop interactive dashboards and visualizations. Participants will build a viewer for microscopy imaging data using modern Python tools.

## Tech Stack

- **[Gradio](https://gradio.app/)** - Interactive web UI framework for creating dashboards with minimal code
- **[iohub](https://github.com/czbiohub-sf/iohub)** - Microscopy I/O library for reading/writing OME-Zarr format
- **[Xarray](https://xarray.dev/)** - Multi-dimensional array library for data selection and manipulation (channel selection, timepoint slicing, etc.)
- **[spatial_image](https://github.com/spatial-image/spatial-image)** - Format for xarray DataArrays with standardized spatial metadata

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

- **download_data.py**: Downloads infection.zarr dataset from CZI public bucket
- **converters.py**: Converts iohub Position objects to xarray DataArrays with spatial metadata for visualization

Future modules (workshop goals):

- **app.py**: Interactive Gradio dashboard for exploring OME-Zarr data
- **visualization.py**: Image display, colormap, and contrast adjustment utilities

## Getting Started

### Prerequisites

- Python 3.13
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
# Install dependencies
uv sync --prerelease=allow

# Download the workshop dataset (~XX MB)
download-zarr-data

# Or specify a custom location
download-zarr-data --output-dir /path/to/data
```

### Run the Application

```bash
gradio-ome-zarr-demo
```

## About OME-Zarr

OME-Zarr is an open standard for storing large, multi-dimensional microscopy images in a cloud-optimized format. The data is organized hierarchically.

This format enables:

- Multi-resolution pyramids for efficient visualization
- Chunked storage for partial loading
- Rich metadata with the OME (Open Microscopy Environment) standard

Learn more about iohub at: <https://github.com/czbiohub-sf/iohub>

## Workshop Dataset

The `infection.zarr` dataset contains multi-channel microscopy images from infection experiments, organized in a plate/well structure with multiple acquisitions per well.

## Workshop Goals

**Learning Objective:**

Learn to build production-ready interactive dashboards through iterative development with Claude Code - conversing with AI to incrementally create a fully functional Gradio interface for exploring multi-dimensional microscopy data

**By the end of this session, you'll have built an interactive dashboard that can:**

- Load and display OME-Zarr microscopy data
- Navigate through plate/well hierarchies
- Select specific channels, timepoints, and z-slices
- Provide interactive controls for data exploration

**Skills Developed:**

- Working with hierarchical scientific data formats (OME-Zarr)
- Converting between data formats (iohub → xarray → spatial_image)
- Building reactive UIs with Gradio
- Lazy loading strategies for large datasets
- Iterative development and debugging with AI assistance

## Development

```bash
# Install dependencies (allow pre-release for iohub)
uv sync --prerelease=allow

# Run the app
gradio-ome-zarr-demo

# Download fresh data
download-zarr-data --output-dir ./data/
```

## Usage Example

```python
from iohub import open_ome_zarr
from gradio_ome_zarr_demo.converters import pos_to_spatial_image

# Load dataset
store = open_ome_zarr("data/infection.zarr")
positions = list(store.positions())
_, position = positions[0]

# Convert to spatial_image for visualization
spatial_img = pos_to_spatial_image(position)
print(f"Shape: {spatial_img.shape}")  # (14, 3, 10, 800, 1100)
print(f"Channels: {list(spatial_img.coords['c'].values)}")
# ['Phase3D', 'nuclei_DAPI', 'virus_mCherry']
```

## License

[Add appropriate license]
