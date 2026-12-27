"""Gera expressoes.json (biblioteca única do E se?): 10 presets base da especificação do Bruno (26/12/2026) + adicionais.
Ordem dos campos curtos em ADD: olho, pupila, sobr_alt, sobr_ang, boca_ab, boca_larg, boca_curva, incl, giro, squash,
extras (dict: olhar_x, olhar_y, bochecha, lagrima, suor, ciclo)."""
import json
from pathlib import Path

NEUTRO = {"olho_abertura": 0.5, "pupila_tamanho": 0.5, "olhar_x": 0, "olhar_y": 0, "sobrancelha_altura": 0,
          "sobrancelha_angulo": 0, "boca_abertura": 0.05, "boca_largura": 0.5, "boca_curva": 0.1,
          "cabeca_inclinacao": 0, "cabeca_giro": 0, "corpo_squash": 1.0, "bochecha": 0.35, "lagrima": 0, "suor": 0, "boca_assimetria": 0, "boca_ondulada": 0, "sobrancelha_assimetria": 0, "pele_verde": 0, "olheira": 0, "iris": 0, "dentes": 0, "simbolo": 0}

BASE = {
  "neutro":      {"olho_abertura":0.5,"pupila_tamanho":0.5,"sobrancelha_altura":0,"sobrancelha_angulo":0,"boca_abertura":0.05,"boca_largura":0.5,"boca_curva":0.1,"cabeca_inclinacao":0,"corpo_squash":1.0},
  "surpreso":    {"olho_abertura":1.0,"pupila_tamanho":0.35,"sobrancelha_altura":1.0,"sobrancelha_angulo":8,"boca_abertura":0.8,"boca_largura":0.3,"boca_curva":0,"cabeca_inclinacao":-4,"corpo_squash":1.06},
  "medo":        {"olho_abertura":0.95,"pupila_tamanho":0.3,"sobrancelha_altura":0.8,"sobrancelha_angulo":18,"boca_abertura":0.5,"boca_largura":0.7,"boca_curva":-0.6,"cabeca_inclinacao":5,"corpo_squash":0.94},
  "raiva":       {"olho_abertura":0.35,"pupila_tamanho":0.45,"sobrancelha_altura":-1.0,"sobrancelha_angulo":-22,"boca_abertura":0.35,"boca_largura":0.8,"boca_curva":-0.8,"cabeca_inclinacao":6,"corpo_squash":1.03},
  "deboche":     {"olho_abertura":0.4,"pupila_tamanho":0.5,"sobrancelha_altura":0.4,"sobrancelha_angulo":-6,"boca_abertura":0.15,"boca_largura":0.65,"boca_curva":0.7,"cabeca_inclinacao":-8,"corpo_squash":1.0},
  "desconfiado": {"olho_abertura":0.3,"pupila_tamanho":0.45,"sobrancelha_altura":-0.5,"sobrancelha_angulo":-10,"boca_abertura":0.05,"boca_largura":0.45,"boca_curva":-0.2,"cabeca_inclinacao":7,"corpo_squash":1.0},
  "triste":      {"olho_abertura":0.4,"pupila_tamanho":0.55,"sobrancelha_altura":0.5,"sobrancelha_angulo":20,"boca_abertura":0.1,"boca_largura":0.5,"boca_curva":-1.0,"cabeca_inclinacao":9,"corpo_squash":0.95},
  "feliz":       {"olho_abertura":0.55,"pupila_tamanho":0.6,"sobrancelha_altura":0.5,"sobrancelha_angulo":4,"boca_abertura":0.45,"boca_largura":0.85,"boca_curva":1.0,"cabeca_inclinacao":-5,"corpo_squash":1.04,"bochecha":0.8},
  "dor":         {"olho_abertura":0.1,"pupila_tamanho":0.4,"sobrancelha_altura":-0.8,"sobrancelha_angulo":16,"boca_abertura":0.7,"boca_largura":0.75,"boca_curva":-0.7,"cabeca_inclinacao":10,"corpo_squash":0.92},
  "pensando":    {"olho_abertura":0.45,"pupila_tamanho":0.5,"sobrancelha_altura":0.2,"sobrancelha_angulo":-8,"boca_abertura":0.05,"boca_largura":0.4,"boca_curva":0,"cabeca_inclinacao":11,"corpo_squash":1.0},
}
FALA = {"param": "boca_abertura", "amp": 0.22, "hz": 4.5}
# nome: (olho, pupila, s_alt, s_ang, b_ab, b_larg, b_curva, incl, giro, squash, extras)
ADD = {
  # ---- positivas
  "alegria contida":    (0.45,0.55, 0.3,  4, 0.05,0.6, 0.6, -3,  0, 1.01, {"bochecha":0.6}),
  "gargalhada":         (0.08,0.5,  0.6,  6, 0.9, 0.9, 1.0, -10, 0, 1.06, {"bochecha":0.9,"ciclo":[{"param":"boca_abertura","amp":0.15,"hz":7},{"param":"cabeca_inclinacao","amp":3,"hz":3.5}]}),
  "orgulho":            (0.4, 0.5,  0.3, -4, 0.05,0.6, 0.6, -8,  0, 1.05, {"olhar_y":0.2}),
  "alívio":             (0.35,0.55, 0.4, 14, 0.25,0.6, 0.5,  6,  0, 0.96, {"suor":0.3}),
  "empolgação":         (0.95,0.65, 0.9,  6, 0.7, 0.85,1.0, -6,  0, 1.08, {"bochecha":0.8,"ciclo":[{"param":"corpo_squash","amp":0.02,"hz":4}]}),
  "apaixonado":         (0.5, 0.8,  0.5, 12, 0.1, 0.5, 0.7,  8,  0, 1.02, {"bochecha":1.0}),
  "confiante":          (0.45,0.5,  0.2, -4, 0.05,0.6, 0.5, -4,  0, 1.03, {}),
  "vitória":            (0.9, 0.6,  0.9,  4, 0.85,0.9, 1.0, -10, 0, 1.1,  {"bochecha":0.8}),
  "gratidão":           (0.4, 0.6,  0.5, 14, 0.1, 0.6, 0.7,  6,  0, 1.0,  {"bochecha":0.6,"lagrima":0.2}),
  "curioso animado":    (0.85,0.6,  0.8,  6, 0.3, 0.45,0.4,  9,  0, 1.03, {}),
  # ---- negativas
  "nojo":               (0.3, 0.45,-0.6,-10, 0.25,0.7,-0.8,  -8,-12, 0.98, {}),
  "vergonha":           (0.35,0.5,  0.3, 14, 0.05,0.4,-0.3, 10, -8, 0.95, {"bochecha":1.0,"olhar_y":-0.6}),
  "culpa":              (0.4, 0.5,  0.4, 16, 0.05,0.4,-0.5,  8,  0, 0.95, {"olhar_y":-0.7,"olhar_x":-0.3}),
  "arrependimento":     (0.35,0.55, 0.5, 18, 0.15,0.5,-0.8,  9,  0, 0.94, {"lagrima":0.3,"olhar_y":-0.5}),
  "frustração":         (0.4, 0.45,-0.6,-14, 0.3, 0.75,-0.7,  4,  0, 0.97, {"suor":0.2}),
  "irritação leve":     (0.4, 0.45,-0.4,-12, 0.05,0.45,-0.4,  3,  0, 1.0,  {}),
  "fúria contida":      (0.45,0.4, -0.9,-24, 0.15,0.75,-0.8,  4,  0, 1.04, {"ciclo":[{"param":"cabeca_inclinacao","amp":1.2,"hz":11}]}),
  "pânico":             (1.0, 0.25, 1.0, 22, 0.95,0.8,-0.8,  0,  0, 0.92, {"suor":0.8,"ciclo":[{"param":"cabeca_giro","amp":4,"hz":6}]}),
  "desespero":          (0.85,0.3,  0.9, 24, 0.85,0.75,-1.0, 8,  0, 0.9,  {"lagrima":0.7,"suor":0.5}),
  "tédio":              (0.25,0.5,  0.0,  4, 0.05,0.45,-0.2, 10, 0, 0.96, {"olhar_x":0.5}),
  "cansaço":            (0.25,0.5,  0.2, 10, 0.2, 0.5,-0.3,  9,  0, 0.93, {"suor":0.3}),
  "sonolento":          (0.12,0.5,  0.1,  6, 0.1, 0.4, 0.0, 13,  0, 0.94, {}),
  "doente/enjoado":     (0.3, 0.45, 0.3, 14, 0.15,0.6,-0.7,  8,  0, 0.93, {"suor":0.6,"bochecha":0.0}),
  "chorando":           (0.15,0.5,  0.6, 24, 0.75,0.8,-1.0,  6,  0, 0.93, {"lagrima":1.0,"ciclo":[{"param":"corpo_squash","amp":0.015,"hz":3}]}),
  "segurando o choro":  (0.45,0.55, 0.6, 22, 0.05,0.35,-0.9,  6, 0, 0.96, {"lagrima":0.5,"ciclo":[{"param":"boca_curva","amp":0.15,"hz":6}]}),
  # ---- reação / virada
  "choque":             (1.0, 0.25, 1.0, 10, 1.0, 0.35,-0.1,-8,  0, 1.1,  {}),
  "incredulidade":      (0.9, 0.4,  0.9, -4, 0.45,0.4, -0.2, 12, 0, 1.03, {}),
  "realização":         (1.0, 0.45, 1.0,  4, 0.55,0.45, 0.3,-6,  0, 1.07, {}),
  "ideia":              (0.95,0.6,  1.0,  0, 0.4, 0.75, 0.9,-4,  0, 1.08, {"olhar_y":0.5}),
  "suspeito farejando": (0.25,0.45,-0.6,-12, 0.05,0.4, -0.2,  8, 14, 1.0, {"olhar_x":0.6}),
  "mentindo":           (0.45,0.45, 0.2, -4, 0.05,0.6,  0.5,  4,  0, 1.0, {"olhar_x":-0.8,"olhar_y":0.3,"suor":0.4}),
  "pego no flagra":     (1.0, 0.3,  1.0, 14, 0.4, 0.75,-0.4, -4,  0, 0.94, {"suor":0.7}),
  "fingindo inocência": (0.6, 0.6,  0.7, 10, 0.05,0.35, 0.3,  8,  0, 1.0, {"olhar_y":0.7,"olhar_x":0.4}),
  "plano maligno":      (0.35,0.4, -0.5,-20, 0.15,0.9,  0.9,  -6, 0, 1.02, {}),
  "inveja":             (0.35,0.45,-0.4,-10, 0.05,0.45,-0.5,  6, 10, 0.98, {"olhar_x":0.7}),
  "ciúme":              (0.45,0.4, -0.6,-14, 0.1, 0.4, -0.6,  4, 12, 1.0, {"olhar_x":0.8,"bochecha":0.6}),
  "desprezo":           (0.35,0.45, 0.2,-14, 0.05,0.55,-0.3, -10,-10, 1.03,{"olhar_x":-0.4}),
  "superioridade":      (0.3, 0.5,  0.5, -8, 0.05,0.6,  0.55,-12, 0, 1.06, {"olhar_y":-0.2}),
  "humilhação":         (0.5, 0.4,  0.6, 20, 0.2, 0.6, -0.8,  12, -6, 0.9, {"bochecha":1.0,"olhar_y":-0.7,"suor":0.4}),
  "implorando":         (0.85,0.7,  0.9, 24, 0.4, 0.5, -0.6,  10, 0, 0.94, {"lagrima":0.4,"olhar_y":0.5}),
  "negociando":         (0.6, 0.5,  0.6, 10, 0.25,0.65, 0.4,  6,  0, 1.0, {"ciclo":[FALA]}),
  "ameaçando":          (0.45,0.35,-0.9,-22, 0.3, 0.8, -0.5, -4,  0, 1.06, {}),
  "assustado com som":  (1.0, 0.3,  1.0, 16, 0.55,0.45,-0.3,  0, 18, 0.95, {"olhar_x":0.9}),
  "dor aguda":          (0.05,0.4, -0.9, 18, 0.9, 0.85,-0.8, 12,  0, 0.9,  {"suor":0.5}),
  "alívio pós-perigo":  (0.3, 0.55, 0.5, 16, 0.35,0.6,  0.5,  8,  0, 0.94, {"suor":0.6}),
  "exausto mas vivo":   (0.3, 0.5,  0.3, 12, 0.3, 0.65, 0.5,  10, 0, 0.92, {"suor":0.7}),
  # ---- neutras de cena
  "ouvindo atento":     (0.6, 0.5,  0.3,  6, 0.05,0.45, 0.1,  12, 0, 1.0, {"olhar_x":-0.3}),
  "explicando":         (0.55,0.5,  0.4,  4, 0.25,0.6,  0.4,  -3, 0, 1.0, {"ciclo":[FALA]}),
  "esperando":          (0.45,0.5,  0.1,  0, 0.05,0.45, 0.0,  4,  0, 1.0, {"olhar_x":0.4}),
  "observando de longe":(0.5, 0.45,-0.2, -6, 0.05,0.45, 0.0,  -3, 6, 1.0, {"olhar_x":0.5}),
  "concentrado":        (0.35,0.45,-0.5,-12, 0.05,0.4,  -0.1, 6,  0, 1.0, {"olhar_y":-0.2}),
  "distraído":          (0.45,0.5,  0.2,  4, 0.1, 0.45, 0.1, -6, 10, 1.0, {"olhar_x":0.7,"olhar_y":0.5}),
  "bocejando":          (0.1, 0.5,  0.6, 10, 1.0, 0.5,  0.0, -10,0, 1.06, {"lagrima":0.2}),
  "comendo":            (0.45,0.5,  0.1,  0, 0.2, 0.55, 0.3,  0,  0, 1.0, {"ciclo":[{"param":"boca_abertura","amp":0.18,"hz":3}]}),
  "bebendo":            (0.3, 0.5,  0.3,  0, 0.15,0.3,  0.0, -12, 0, 1.0, {}),
  "gritando chamando":  (0.8, 0.4,  0.9,  4, 1.0, 0.75, 0.2,  -6, 0, 1.08, {}),
  "sussurrando segredo":(0.4, 0.5,  0.3,  8, 0.12,0.35, 0.1,  10, 14, 0.98,{"olhar_x":0.6,"ciclo":[{"param":"boca_abertura","amp":0.06,"hz":5}]}),
}
KEYS = ["olho_abertura","pupila_tamanho","sobrancelha_altura","sobrancelha_angulo","boca_abertura","boca_largura",
        "boca_curva","cabeca_inclinacao","cabeca_giro","corpo_squash"]
lib = {}
for k, v in BASE.items():
    lib[k] = {**NEUTRO, **v, "grupo": "base"}
grupos = {"positivas": list(ADD)[:10], "negativas": list(ADD)[10:25], "reacao": list(ADD)[25:46], "neutras_de_cena": list(ADD)[46:]}
for g, names in grupos.items():
    for n in names:
        t = ADD[n]
        e = {**NEUTRO, **dict(zip(KEYS, t[:10])), **t[10], "grupo": g}
        lib[n] = e
# Teste a 120 px de rosto e 50 % de brilho (26/12/2026): estas leram fracas e ganharam +20 % em olho/sobrancelha/boca
FRACAS = ["confiante", "ouvindo atento", "superioridade", "concentrado", "desconfiado", "irritação leve", "tédio", "alegria contida"]
for n in FRACAS:
    lib[n]["leitura"] = 1.2
# Desenho da boca (refino 26/12/2026): canto único erguido e linha ondulada, campos opcionais que só mudam o desenho
for n, v in {"deboche": 0.8, "desprezo": 0.6, "plano maligno": 0.5, "mentindo": 0.35}.items():
    lib[n]["boca_assimetria"] = v
lib["segurando o choro"]["boca_ondulada"] = 1.0
lib["fúria contida"]["boca_ondulada"] = 0.5
# Desenho pelas folhas de referência do Bruno (26/12/2026). Campos só de desenho: os números dos presets não mudam.
# iris: 0 normal, 1 coração, 2 brilho úmido, 3 só ponto | dentes: 0 auto, 1 cerrados, 2 sorriso com dentes
# simbolo: 0 nenhum, 1 veia de raiva, 2 lâmpada, 3 linhas de susto, 4 bolha de sono
DES = {
  "iris": {"apaixonado": 1, "gratidão": 2, "curioso animado": 2, "implorando": 2, "empolgação": 2, "segurando o choro": 2,
           "arrependimento": 2, "humilhação": 2, "assustado com som": 3},
  "dentes": {"frustração": 1, "fúria contida": 1, "ciúme": 1, "dor": 1, "concentrado": 1, "exausto mas vivo": 1,
             "plano maligno": 2, "deboche": 2, "negociando": 2, "comendo": 2},
  "simbolo": {"frustração": 1, "fúria contida": 1, "ideia": 2, "assustado com som": 3, "choque": 3, "sonolento": 4},
  "pele_verde": {"doente/enjoado": 0.7, "nojo": 0.3},
  "olheira": {"cansaço": 0.8, "exausto mas vivo": 0.7, "sonolento": 0.4, "tédio": 0.3, "irritação leve": 0.3, "inveja": 0.3},
  "sobrancelha_assimetria": {"deboche": 0.8, "superioridade": 0.6, "desconfiado": 0.7, "pensando": 0.7, "confiante": 0.5,
             "desprezo": 0.4, "incredulidade": 0.8, "suspeito farejando": 0.7, "inveja": 0.5, "mentindo": 0.4,
             "negociando": 0.6, "explicando": 0.4, "sussurrando segredo": 0.6, "distraído": 0.5, "orgulho": 0.3,
             "observando de longe": 0.3},
}
for campo, m in DES.items():
    for n, v in m.items():
        assert n in lib, n
        lib[n][campo] = v
# Folha do Rafael em 8 expressões (fidelidade total, 26/12/2026): onde a célula do Rafael diverge do preset, vale a célula
# raiva: grito de boca aberta retangular com dentes de cima | deboche: sorriso de canto fechado, um olho semicerrado
# confiante: olhos abertos, sorriso fechado | pensando: olhar para cima e para o lado, boquinha
FOLHA_RAFAEL = {
  "raiva":     {"boca_abertura": 0.72, "boca_largura": 0.78, "boca_curva": -0.45, "olho_abertura": 0.62},
  "deboche":   {"boca_abertura": 0.04, "dentes": 0, "olho_abertura": 0.46, "sobrancelha_angulo": 3, "sobrancelha_altura": 0.25, "sobrancelha_assimetria": 1.0, "boca_curva": 0.75, "boca_assimetria": 0.9},
  "confiante": {"olho_abertura": 0.62, "leitura": 1.0},
  "pensando":  {"olho_abertura": 0.92, "olhar_x": 0.6, "olhar_y": 0.7, "boca_largura": 0.32, "boca_curva": -0.15, "boca_assimetria": 0.5, "sobrancelha_angulo": 6, "sobrancelha_altura": 0.45, "sobrancelha_assimetria": 0.9},
  "desconfiado": {"olho_abertura": 0.38, "sobrancelha_angulo": 0, "sobrancelha_altura": -0.25, "sobrancelha_assimetria": 0.25, "boca_curva": 0.12, "boca_largura": 0.5, "boca_assimetria": 0.35, "leitura": 1.0},
  "desprezo":  {"olho_abertura": 0.46, "sobrancelha_angulo": 4, "sobrancelha_altura": 0.3, "sobrancelha_assimetria": 0.9, "boca_curva": -0.3, "boca_assimetria": 0.6, "olhar_x": -0.35},
  "surpreso":  {"boca_abertura": 0.7, "boca_largura": 0.28},
}
for n, m in FOLHA_RAFAEL.items():
    lib[n].update(m)
# Divergências entre folha e nome (vale o nome): comendo (célula lê como grito), concentrado (célula lê como raiva),
# bebendo (célula mostra lábios em bico, sem copo)
out = {"versao": 3.1, "referencia_desenho": "folhas 1-4 do Bruno, 26/12/2026 (ordem da lista de 67)", "data": "2026-12-26", "origem": "especificação EXPRESSÕES, CÂMERA E COR do Bruno",
       "parametros": {"olho_abertura": "0 fechado, 0.5 normal, 1 arregalado", "pupila_tamanho": "0.3 pequena .. 0.8 grande",
                      "olhar_x": "-1..1", "olhar_y": "-1..1", "sobrancelha_altura": "-1 franzida .. 1 erguida",
                      "sobrancelha_angulo": "graus; negativo = ponta interna para baixo (raiva), positivo = para cima (medo/tristeza)",
                      "boca_abertura": "0..1", "boca_largura": "0.3 estreita .. 1 larga", "boca_curva": "-1 triste .. 1 sorriso",
                      "cabeca_inclinacao": "graus -15..15", "cabeca_giro": "graus -30..30", "corpo_squash": "0.9..1.1",
                      "bochecha": "0..1", "lagrima": "0..1", "suor": "0..1",
                      "ciclo": "opcional: oscilações [param, amp, hz] (gargalhada, fala, choro)",
                      "boca_assimetria": "0..1, ergue só o canto direito da boca (deboche)", "boca_ondulada": "0..1, linha da boca ondulada (choro segurando)", "sobrancelha_assimetria": "0..1, uma sobrancelha mais alta (deboche, superior)", "pele_verde": "0..1 (enjoo)", "olheira": "0..1", "iris": "0 normal, 1 coração, 2 brilho úmido, 3 só ponto", "dentes": "0 auto, 1 cerrados, 2 sorriso com dentes", "simbolo": "0 nenhum, 1 veia de raiva, 2 lâmpada, 3 linhas de susto, 4 bolha de sono", "leitura": "opcional: fator de exagero de olho/sobrancelha/boca quando não lê a 120 px (1,2 = +20 %)"},
       "tempo": {"troca_ms": [120, 200], "curva": "easeOutCubic", "overshoot_olho_boca": 0.10, "pico_ms": [400, 800],
                 "relaxa_ms": 300, "piscar_s": [2.4, 4.0], "piscar_fecha_ms": 70, "piscar_abre_ms": 110,
                 "pupila_antes_da_cabeca_ms": 80, "cabeca_gira_ms": 250, "idle_corpo": 0.004, "idle_periodo_s": 2.8,
                 "idle_cabeca_graus": 1.0},
       "expressoes": lib}
p = Path(__file__).resolve().parents[1] / "expressoes.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(lib), "expressões:", {g: len(v) for g, v in grupos.items()}, "+ base", len(BASE))
