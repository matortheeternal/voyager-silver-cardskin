"""Turn an MSE mana symbol into a Card Magician glyph: the dark symbol on a
transparent background, without its colored circle.

Usage: python3 tools/extract_mana_glyph.py <MSE mana symbol> <glyph output>
"""
import sys

from PIL import Image

GLYPH_LIGHTNESS = 40
CIRCLE_MIN_LIGHTNESS = 100
OPAQUE = 200
RIM_MARGIN = 30


def lightness(pixel):
    return sum(pixel[:3]) / 3


def circle_color(symbol):
    circle = [pixel for pixel in symbol.getdata()
              if pixel[3] > OPAQUE and lightness(pixel) > CIRCLE_MIN_LIGHTNESS]
    circle.sort(key=lightness)
    return circle[len(circle) // 2]


def glyph_alpha(pixel, background):
    coverage = (background - lightness(pixel)) / (background - GLYPH_LIGHTNESS)
    return round(max(0.0, min(1.0, coverage)) * pixel[3])


def main():
    source, output = sys.argv[1:3]
    symbol = Image.open(source).convert('RGBA')
    pixels = symbol.load()
    circle = circle_color(symbol)
    background = lightness(circle) - RIM_MARGIN
    glyph = Image.new('RGBA', symbol.size)
    for y in range(symbol.size[1]):
        for x in range(symbol.size[0]):
            glyph.putpixel((x, y), (0, 0, 0, glyph_alpha(pixels[x, y], background)))
    glyph.save(output)
    print('circle color #%02x%02x%02x' % circle[:3])


main()
