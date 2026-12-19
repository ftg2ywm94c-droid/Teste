# E se? · A vila do silêncio: rascunho 540x960 (NÃO POSTAR, calibração privada)

## ffprobe
540x960 · 30 fps · 58,60 s · 1758 quadros · h264 + AAC 48 kHz estéreo · -14,5 LUFS (`ffprobe.txt`)

## Checks da engine (`engine check`, `engine-check.txt` / `checks.json`): PASS
- head: 7/7 PASS (1,04, alvo 1,01–1,09)
- rim: 7/7 PASS (≥ +480%)
- camera: 23/23 planos PASS. Mais perto do limite de tranco isolado (<5%): estrela 4,90% (49,0–29,6 s), projetil 4,54% (1,05–6,38 s), avalanche 4,22% (47,0–54,6 s); rotação isolada máx 0,050° (avalanche, limite 0,1°)
- feet: PASS, 2347 amostras, 2280 apoios, máx 0,0014 px (a 1ª passada falhou com 6,06 px em 57,2–58,5 s: o prefeito girava com os pés plantados; agora só a cabeça gira)

## Testes EXTRA (do Claude, não da engine)
- Atravessar geometria (`clipping.json`): PASS, 586 quadros. Câmera 0 falhas, cabeças 0, pés 0
- Âncoras (`ancoras-legendas.json`): 12/12 OK: dispara 0,83 torre · desce 3,83 projetil · ponte 9,28 / mala 9,73 abertura · Bruno 12,13 · estrondo 14,50 · silêncio 20,00 · frear 28,76 · fracas 32,22 · freou 48,40 / avalanche 49,65 · pijama 57,27 maquete. Carro mantido: carro 34,60 · punhado 36,76 · freada 39,74 · para-brisa 41,28
- Legenda sobre corpo/rosto: nenhuma. O teste projeta o corpo inteiro (pés até a cabeça) de todo personagem, inclusive o esquiador e os hóspedes do hotel, contra a caixa da palavra a cada 2 quadros
