# Medição de legibilidade com o celular em brilho 50%: luminância (Rec. 709) de cada pixel x 0,5.
# Média deve ficar acima de 30 (de 255) e os pixels quase pretos (< 20 depois do 50%) abaixo de 40%.
import sys
from PIL import Image
import numpy as np
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    y = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) * 0.5
    print('%s  media_50=%.1f  quase_preto_50=%.2f%%  quase_preto_100=%.2f%%' % (f.split('/')[-1], y.mean(), (y < 20).mean() * 100, (y * 2 < 20).mean() * 100))
