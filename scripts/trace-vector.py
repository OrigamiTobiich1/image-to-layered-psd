"""Trace a dark-on-light raster mask into editable SVG pixel-run paths.
Coordinates stay in source pixels. This is a tracing aid, not semantic reconstruction.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageOps


def trace(source, output, threshold=128):
    with Image.open(source) as image:
        gray = ImageOps.exif_transpose(image).convert('L')
        width, height = gray.size
        pixels = gray.load()
        paths = []
        for y in range(height):
            x = 0
            while x < width:
                if pixels[x, y] >= threshold:
                    x += 1
                    continue
                start = x
                while x < width and pixels[x, y] < threshold:
                    x += 1
                paths.append(f'M{start} {y}h{x-start}v1H{start}z')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}"><path fill="black" d="{" ".join(paths)}"/></svg>\n'
    output.write_text(svg, encoding='utf-8')
    return len(paths)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--threshold', type=int, default=128, choices=range(1, 256), metavar='1..255')
    a = p.parse_args()
    print(f'{trace(a.source, a.output, a.threshold)} runs traced; review and reconstruct semantic objects')
