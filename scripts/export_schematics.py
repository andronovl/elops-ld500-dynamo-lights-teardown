import glob
import re
import shutil
import subprocess
import sys
from pathlib import Path

# Pairs of (source .kicad_sch, final cropped .svg)
SCHEMATICS = [
    ("schematics/front_866896_stock.kicad_sch", "assets/front-866896-schematic.svg"),
    ("schematics/rear_866901_stock.kicad_sch", "assets/rear-866901-schematic.svg"),
]
MARGIN_MM = "3"


def find_kicad_cli():
    found = shutil.which("kicad-cli")
    if found:
        return found
    candidates = sorted(
        glob.glob(r"C:\Program Files\KiCad\*\bin\kicad-cli.exe"),
        reverse=True,
    )
    if candidates:
        return candidates[0]
    sys.exit("Error: kicad-cli.exe not found in PATH or C:\\Program Files\\KiCad\\")


def find_inkscape():
    found = shutil.which("inkscape")
    if found:
        return found
    default = Path(r"C:\Program Files\Inkscape\bin\inkscape.exe")
    if default.exists():
        return str(default)
    sys.exit("Error: inkscape not found in PATH or C:\\Program Files\\Inkscape\\bin\\")


def add_white_background(svg_path, target_width_px=900):
    svg = svg_path.read_text(encoding="utf-8")

    m_svg = re.search(r"<svg\b[^>]*>", svg, flags=re.DOTALL)
    if not m_svg:
        raise ValueError(f"Could not find <svg> tag in {svg_path}")

    open_tag = m_svg.group(0)
    m_vb = re.search(r'viewBox="([^"]+)"', open_tag)
    if m_vb:
        x, y, w, h = m_vb.group(1).replace(",", " ").split()[:4]
        target_h = round(target_width_px * float(h) / float(w), 1)
        open_tag = re.sub(r'\bwidth="[^"]+"', f'width="{target_width_px}"', open_tag, count=1)
        open_tag = re.sub(r'\bheight="[^"]+"', f'height="{target_h}"', open_tag, count=1)
        rect = f'\n  <rect id="bg-white" x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>'
    else:
        rect = '\n  <rect id="bg-white" x="0" y="0" width="100%" height="100%" fill="#ffffff"/>'

    body = svg[m_svg.end() :]
    if 'id="bg-white"' not in svg:
        body = rect + body

    svg_path.write_text(svg[: m_svg.start()] + open_tag + body, encoding="utf-8")


def main():
    kicad_cli = find_kicad_cli()
    inkscape = find_inkscape()

    for sch_str, out_str in SCHEMATICS:
        sch = Path(sch_str)
        out = Path(out_str)
        if not sch.exists():
            print(f"Skipping missing schematic: {sch}")
            continue

        out.parent.mkdir(parents=True, exist_ok=True)
        temp_svg = out.parent / f"{sch.stem}.svg"

        print(f"Exporting {sch} -> {out} ...")
        subprocess.run(
            [
                kicad_cli, "sch", "export", "svg",
                "--exclude-drawing-sheet",
                "--no-background-color",
                "-o", str(out.parent),
                str(sch),
            ],
            check=True,
        )

        subprocess.run(
            [
                inkscape, str(temp_svg),
                "--export-area-drawing",
                f"--export-margin={MARGIN_MM}",
                "--export-plain-svg",
                f"--export-filename={out}",
            ],
            check=True,
        )

        if temp_svg.exists() and temp_svg.resolve() != out.resolve():
            temp_svg.unlink()

        add_white_background(out)
        print(f"Done: {out}")


if __name__ == "__main__":
    main()