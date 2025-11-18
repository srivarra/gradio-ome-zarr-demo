"""CLI tool for downloading OME-Zarr data for the workshop."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# Fixed URL for workshop data
WORKSHOP_DATA_URL = "https://public.czbiohub.org/comp.micro/ai-workshop/infection.zarr/"


def download_zarr_data(
    output_dir: str = "./data/",
    show_progress: bool = True,
) -> int:
    """
    Download OME-Zarr data using wget.

    Args:
        output_dir: Directory to save the downloaded data
        show_progress: Whether to show download progress

    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    # Check if wget is available
    if not shutil.which("wget"):
        print("Error: wget is not installed or not in PATH", file=sys.stderr)
        print("Please install wget to use this command", file=sys.stderr)
        return 1

    # Ensure output directory exists
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Build wget command
    wget_cmd = [
        "wget",
        "-m",  # mirror mode
        "-np",  # no parent
        "-nH",  # no host directories
        "-x",  # force directories
        "--cut-dirs=2",  # cut 2 directory levels
        "-R",
        "index.html*",  # reject index.html files
        "-P",
        output_dir,  # output directory
    ]

    if show_progress:
        wget_cmd.append("--show-progress")
        wget_cmd.append("-q")  # quiet mode (only show progress)

    wget_cmd.append(WORKSHOP_DATA_URL)

    print(f"Downloading data from {WORKSHOP_DATA_URL}")
    print(f"Saving to: {output_dir}")
    print(f"Command: {' '.join(wget_cmd)}\n")

    try:
        result = subprocess.run(wget_cmd, check=True)
        print(f"\n Download complete! Data saved to {output_dir}")
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"\n Download failed with exit code {e.returncode}", file=sys.stderr)
        return e.returncode
    except KeyboardInterrupt:
        print("\n\nDownload interrupted by user", file=sys.stderr)
        return 130


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Download OME-Zarr data for the interactive workshop",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download to default location (./data/)
  %(prog)s

  # Download to custom directory
  %(prog)s --output-dir /path/to/data

  # Download without progress display
  %(prog)s --no-progress
        """,
    )

    parser.add_argument(
        "--output-dir",
        "-o",
        default="./data/",
        help="Directory to save the downloaded data (default: ./data/)",
    )

    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable progress display",
    )

    args = parser.parse_args()

    exit_code = download_zarr_data(
        output_dir=args.output_dir,
        show_progress=not args.no_progress,
    )

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
