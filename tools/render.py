# Renders the original PDF pages that contain tables or figures (annexes + decree tables)
# Usage (from the repository root, with the PDF saved as tu.pdf): python3 tools/render.py
import json, subprocess, os, glob
from PIL import Image
S = json.load(open('stage1.json'))
img = [p['pg'] for p in S if p['sec'] == 'A' and p['images']]
tab = [p['pg'] for p in S if any(i['k'] == 'table' for i in p['items'])]
os.makedirs('pg', exist_ok=True)
for f in glob.glob('pg/*'): os.remove(f)
for pn in sorted(set(img + tab)):
    subprocess.run(['pdftoppm', '-f', str(pn), '-l', str(pn), '-r', '115', '-png', 'tu.pdf', '/tmp/r'], check=True)
    f = [x for x in os.listdir('/tmp') if x.startswith('r-')][0]
    im = Image.open('/tmp/' + f).convert('RGB'); os.remove('/tmp/' + f)
    if pn in img: im.save(f'pg/{pn}.webp', 'WEBP', quality=62)
    else: im.quantize(colors=8, method=Image.Quantize.MEDIANCUT).save(f'pg/{pn}.png', optimize=True)
print('pagine renderizzate:', len(set(img + tab)))
