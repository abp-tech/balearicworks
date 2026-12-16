"""Development step: encode the approved Figma source images, without cropping.

Requires Pillow. The generated WebP files are committed; the site build itself
uses only Python's standard library. Original crops are applied responsively in CSS.
"""
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    'b7bb0b7925a70d01.png': 'obra-mallorca',
    '74c8b5d75241cf4b.png': 'reformas-viviendas',
    'ecfb28b92930b086.png': 'mantenimiento-propiedades',
    '5afff9f8584c941c.png': 'mantenimiento-mobile',
    'bded0cb547afef57.png': 'renovacion-hoteles',
    'f953c33a3a4ae8d9.png': 'local-antes',
    '989e8c3151cb1b29.png': 'revision-planos',
    'a40dc2a929bc9403.png': 'fachada-andamios',
    'e70d94a35e9b10e9.png': 'grua-arana',
    'a0e9217931aebe32.png': 'planificacion',
    'd4856a00ee5612a8.png': 'local-terminado',
    '83c348979ce898c5.png': 'replanteo-robotizado',
}
SVGS = {'854ca3354691b859.svg': 'simbolo.svg',
        'c7008bbbc2547e7c.svg': 'simbolo-inverso.svg',
        '03f930a7ef26281a.svg': 'credito-digital.svg',
        '75f749a84fd8650d.svg': 'flecha.svg',
        '8c0cdbd8e8388806.svg': 'desplegable.svg'}


def main():
    output = ROOT / 'assets' / 'web'
    output.mkdir(parents=True, exist_ok=True)
    catalog = {}
    for file, name in NAMES.items():
        with Image.open(ROOT / 'assets' / 'figma-originals' / file) as source:
            source = source.convert('RGB')
            variants = []
            for width in sorted(set(min(source.width, w) for w in (320, 480, 768, 1280, 1600))):
                height = round(source.height * width / source.width)
                target = output / f'{name}-{width}.webp'
                source.resize((width, height), Image.Resampling.LANCZOS).save(target, 'WEBP', quality=80, method=6)
                variants.append({'src': '/assets/web/' + target.name, 'width': width,
                                 'height': height, 'bytes': target.stat().st_size})
            catalog[file] = {'name': name, 'width': source.width, 'height': source.height, 'variants': variants}
    for file, name in SVGS.items():
        shutil.copyfile(ROOT / 'assets' / 'figma-originals' / file, output / name)
    (ROOT / 'src' / 'images.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    total = sum(v['bytes'] for image in catalog.values() for v in image['variants'])
    print(f'{len(catalog)} approved sources; {total:,} bytes in responsive variants')


if __name__ == '__main__':
    main()
