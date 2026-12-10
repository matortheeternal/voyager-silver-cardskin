"""Copy one MSE color's assets into a cardskin, in Card Magician's layout.

Card Magician's colored assets were copied from MSE styles and renamed, so
each white asset (w.png, wl.jpg, ...) is matched to the MSE file it came from,
exactly or by appearance. That file's sibling for the requested color key
(wcard.jpg -> icard.jpg) is copied to the matching cardskin path. Files MSE names
by color word (white.jpg -> silver.jpg) are matched with --color-name.

Usage: python3 tools/import_mse_assets.py <cardparts> <MSE data> <cardskin> <key>
       [--color-name <word>] [--skip <cardskin path>]...
"""
import argparse
import hashlib
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

WHITE_ASSET = re.compile(r'^w(l?)\.(png|jpg)$')
WHITE_SOURCE = re.compile(r'^w.*\.(png|jpg)$', re.IGNORECASE)
LAND_SOURCE = re.compile(r'^wl', re.IGNORECASE)
WHITE_WORD = 'white'
SIGNATURE_SIZE = (32, 32)
MAX_SIGNATURE_DISTANCE = 6.0
VISIBLE_ALPHA = 16
IMAGE_EXTENSIONS = ('.png', '.jpg')


def file_hash(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def signature(path):
    with Image.open(path) as image:
        rgba = image.convert('RGBA')
        size = rgba.size
        pixels = rgba.resize(SIGNATURE_SIZE).tobytes()
    return size, pixels


def visible_pixels(first, second):
    for i in range(0, len(first), 4):
        if first[i + 3] > VISIBLE_ALPHA or second[i + 3] > VISIBLE_ALPHA:
            yield first[i:i + 4], second[i:i + 4]


def distance(first, second):
    total = 0
    count = 0
    for a, b in visible_pixels(first, second):
        total += sum(abs(x - y) for x, y in zip(a, b))
        count += 4
    return total / count if count else float('inf')


class MseSource:
    def __init__(self, path):
        self.path = path
        self.hash = file_hash(path)
        self.size, self.pixels = signature(path)

    @property
    def is_land(self):
        return bool(LAND_SOURCE.match(self.path.name))

    def sibling_stems(self, key, color_name):
        stem = self.path.stem
        yield key + stem[1:]
        if color_name and stem.lower().startswith(WHITE_WORD):
            yield color_name + stem[len(WHITE_WORD):]

    def sibling(self, key, color_name=None):
        for stem in self.sibling_stems(key, color_name):
            for extension in IMAGE_EXTENSIONS:
                path = self.path.with_name(stem + extension)
                if path.exists():
                    return path
        return None


class WhiteAsset:
    def __init__(self, path, cardparts, match):
        self.path = path
        self.cardparts = cardparts
        self.is_land = bool(match.group(1))
        self.ext = match.group(2)
        self.hash = file_hash(path)
        self.size, self.pixels = signature(path)

    def target(self, key):
        cardpart, asset_folder = str(self.path.parent.relative_to(self.cardparts)) \
            .split('/assets', 1)
        name = f'{key}{"l" if self.is_land else ""}.{self.ext}'
        return Path(cardpart) / asset_folder.lstrip('/') / name

    def exact_sources(self, sources):
        return [source for source in sources if source.hash == self.hash]

    def similar_sources(self, sources):
        scored = []
        for source in sources:
            if source.size != self.size:
                continue
            score = distance(source.pixels, self.pixels)
            if score <= MAX_SIGNATURE_DISTANCE:
                scored.append((score, source))
        return [source for _, source in sorted(scored, key=lambda item: item[0])]

    def ranked_sources(self, sources):
        exact = self.exact_sources(sources)
        if not exact:
            return self.similar_sources(sources)
        return sorted(exact, key=lambda source: source.is_land != self.is_land)


def white_assets(cardparts):
    assets = []
    for path in sorted(cardparts.rglob('*')):
        match = WHITE_ASSET.match(path.name)
        if not match or '/assets/' not in str(path):
            continue
        assets.append(WhiteAsset(path, cardparts, match))
    return assets


def mse_sources(data):
    sources = []
    for path in sorted(data.rglob('*')):
        if not path.is_file() or not WHITE_SOURCE.match(path.name):
            continue
        try:
            sources.append(MseSource(path))
        except OSError:
            continue
    return sources


def copy_image(source, destination):
    if source.suffix.lower() == destination.suffix.lower():
        shutil.copyfile(source, destination)
        return
    with Image.open(source) as image:
        mode = 'RGB' if destination.suffix == '.jpg' else 'RGBA'
        image.convert(mode).save(destination, quality=95)


def import_asset(asset, sources, cardskin, key, color_name):
    candidates = asset.ranked_sources(sources)
    for source in candidates:
        sibling = source.sibling(key, color_name)
        if not sibling:
            continue
        destination = cardskin / asset.target(key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        copy_image(sibling, destination)
        return 'imported', sibling
    reason = f'no sibling of {candidates[0].path}' if candidates else 'no MSE match'
    return 'missing', reason


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument('cardparts', type=Path)
    parser.add_argument('data', type=Path)
    parser.add_argument('cardskin', type=Path)
    parser.add_argument('key')
    parser.add_argument('--color-name',
                        help='MSE word for the color, for files named like white.jpg')
    parser.add_argument('--skip', action='append', default=[],
                        help='cardskin path whose MSE source is known to be wrong')
    return parser.parse_args()


def main():
    args = parse_arguments()
    sources = mse_sources(args.data.resolve())
    for asset in white_assets(args.cardparts.resolve()):
        target = str(asset.target(args.key))
        if target in args.skip:
            print(f'skipped  {target}')
            continue
        status, detail = import_asset(
            asset, sources, args.cardskin.resolve(), args.key, args.color_name)
        print(f'{status:8} {target} <- {detail}')


main()
