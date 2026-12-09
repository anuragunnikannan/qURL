import os
import re
from pathlib import Path
import components


def load_stylesheet(dark_mode=False):
    base_dir = os.path.dirname(os.path.abspath(components.__file__))
    project_dir = os.path.dirname(base_dir)
    print(f"Base directory for components: {base_dir}")
    print(f"Project directory: {project_dir}")

    qss_file = "style_dark.qss" if dark_mode else "style.qss"
    qss_path = os.path.join(base_dir, qss_file)

    public_dir = os.path.abspath(
        os.path.join(project_dir, "public")
    ).replace("\\", "/")

    with open(qss_path, "r", encoding="utf-8") as file:
        stylesheet = file.read()

    # public_uri = public_dir.resolve().as_uri()

    stylesheet = re.sub(
        r'url\(["\']?public/',
        lambda match: f'url("{public_dir}/',
        stylesheet
    )

    return stylesheet