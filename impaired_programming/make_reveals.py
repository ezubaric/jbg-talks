"""Make full-width teaser reveals and individual result panels."""

from pathlib import Path
from shutil import which
import subprocess
import tempfile

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
PDFTOPPM = which("pdftoppm")
if PDFTOPPM is None:
    raise RuntimeError("Install Poppler or add pdftoppm to PATH to rebuild reveals")


def render(name):
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / name
        subprocess.run(
            [str(PDFTOPPM), "-f", "1", "-singlefile", "-png", "-scale-to", "2400",
             str(ROOT / f"{name}.pdf"), str(target)],
            check=True,
        )
        return Image.open(target.with_suffix(".png")).convert("RGB")


def teaser_reveals():
    original = render("teaser")
    width, height = original.size
    # Preserve the common y-axis and legend; show exactly one intact panel.
    hidden_ranges = (
        ((.32, 1),),
        ((.10, .32), (.54, 1)),
        ((.10, .54), (.76, 1)),
        ((.10, .76),),
    )
    for index, ranges in enumerate(hidden_ranges, start=1):
        image = original.copy()
        draw = ImageDraw.Draw(image)
        for left, right in ranges:
            draw.rectangle((round(width * left), round(height * .15),
                            round(width * right), height), fill="white")
        image.save(ROOT / f"teaser_reveal_{index}.png", optimize=True)


def crop_panels(name, x_ranges, bottom=1.0):
    original = render(name)
    width, height = original.size
    for index, (left, right) in enumerate(x_ranges, start=1):
        panel = original.crop((
            round(width * left), 0, round(width * right), round(height * bottom)
        ))
        if name == "regression_plot":
            draw = ImageDraw.Draw(panel)
            panel_width, panel_height = panel.size
            if index > 1:
                # Remove the tail of the preceding subplot's heading and border.
                draw.rectangle((0, 0, round(panel_width * .08),
                                round(panel_height * .20)), fill="white")
                draw.rectangle((0, round(panel_height * .20),
                                round(panel_width * .025),
                                round(panel_height * .72)), fill="white")
            if index < 3:
                # Remove the first letters of the following subplot's labels.
                draw.rectangle((round(panel_width * .94),
                                round(panel_height * .20), panel_width,
                                round(panel_height * .72)), fill="white")
        panel.save(ROOT / f"{name}_reveal_{index}.png", optimize=True)


if __name__ == "__main__":
    teaser_reveals()
    # Show one result at a time. The box-plot legend is displayed separately.
    crop_panels("box_plot", [(0, 0.17), (0.17, 0.45),
                             (0.45, 0.745), (0.745, 1)], bottom=0.865)
    box_plot = render("box_plot")
    width, height = box_plot.size
    box_plot.crop((
        round(width * 0.32), round(height * 0.865),
        round(width * 0.68), height,
    )).save(ROOT / "box_plot_legend.png", optimize=True)
    # Reuse (b)'s y-axis for an isolated extension result, without slicing a box.
    accuracy_panel = Image.open(ROOT / "box_plot_reveal_2.png").convert("RGB")
    accuracy_width, accuracy_height = accuracy_panel.size
    chart_top = round(accuracy_height * .105)
    axis_end = round(accuracy_width * .19)
    extension_start = round(accuracy_width * .52)
    extension_focus = Image.new(
        "RGB", (axis_end + accuracy_width - extension_start,
                accuracy_height - chart_top), "white"
    )
    extension_focus.paste(
        accuracy_panel.crop((0, chart_top, axis_end, accuracy_height)), (0, 0)
    )
    extension_focus.paste(
        accuracy_panel.crop((extension_start, chart_top,
                             accuracy_width, accuracy_height)), (axis_end, 0)
    )
    extension_focus.save(ROOT / "box_plot_extension_accuracy_focus.png", optimize=True)
    # Regression labels sit to the left of their axes, so crops overlap slightly.
    crop_panels("regression_plot", [(0, 0.34), (0.315, 0.655), (0.635, 1)])
