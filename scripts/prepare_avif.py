"""Optional development step: AVIF alternatives from the approved originals.

No cropping or WebP replacement. Keep a complete AVIF family only when its
combined size is at least 5% smaller. The static build needs no image library.
"""
import argparse
import json
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--originals',type=Path,default=ROOT/'assets/figma-originals')
args=parser.parse_args()
catalog=json.loads((ROOT/'src/images.json').read_text())
count=0; before=0; after=0
for source,info in catalog.items():
    candidates=[]
    with Image.open(args.originals/source) as original:
        original=original.convert('RGB')
        for webp in info['variants']:
            target=(ROOT/webp['src'].lstrip('/')).with_suffix('.avif')
            original.resize((webp['width'],webp['height']),Image.Resampling.LANCZOS).save(target,'AVIF',quality=60,speed=4,max_threads=2)
            candidates.append({**webp,'src':webp['src'].replace('.webp','.avif'),'bytes':target.stat().st_size})
    webp_bytes=sum(v['bytes'] for v in info['variants'])
    avif_bytes=sum(v['bytes'] for v in candidates)
    if avif_bytes<webp_bytes*.95:
        info['avif_variants']=candidates;count+=len(candidates);before+=webp_bytes;after+=avif_bytes
    else:
        info.pop('avif_variants',None)
        for variant in candidates:(ROOT/variant['src'].lstrip('/')).unlink()
(ROOT/'src/images.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print(f'{count} AVIF alternatives, {before:,} -> {after:,} bytes in those responsive families. Original WebP retained.')
