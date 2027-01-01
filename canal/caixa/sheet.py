import sys
from PIL import Image
pre, ts = sys.argv[1], sys.argv[2].split(',')
c = Image.new('RGB', (6 * 180, ((len(ts) + 5) // 6) * 320))
for i, t in enumerate(ts):
    f = f'{pre}_{t}.png'
    try: c.paste(Image.open(f).resize((180, 320)), (180 * (i % 6), 320 * (i // 6)))
    except Exception as e: print(e)
c.save(f'sheet_{pre}.jpg', quality=88)
