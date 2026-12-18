"""Export just the public-facing walkthrough, with no server or run files."""
import argparse
from pathlib import Path

STATIC = Path(__file__).resolve().parents[1] / "src/hordeforge/observer/static"


def export():
    def read(name):
        return (STATIC / name).read_text(encoding="utf-8")

    page = read("story.html")
    page = page.replace('<link rel="icon" href="/forge.svg">', "")
    page = page.replace('<link rel="stylesheet" href="/story.css">',
                        "<style>" + read("story.css") + "</style>")
    page = page.replace('<a href="/control" data-icon="sliders">Technical view</a>', "")
    for filename in ("landscape.js", "story.js"):
        page = page.replace(f'<script defer src="/{filename}"></script>', "")
        page = page.replace("</body>", "<script>" + read(filename) + "</script>\n</body>")
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(export(), encoding="utf-8")
