"""Configure downloads before Hugging Face reads its environment settings."""

import os
import sys


if sys.stderr is None:
    # PyInstaller's windowed Windows executable has no console streams.
    # Sikumon reports download progress in the settings dialog.
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"
