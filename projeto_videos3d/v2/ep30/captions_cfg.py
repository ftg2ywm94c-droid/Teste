"""Legenda do vídeo 30 (pt), CLAUDE.md §6: 1 a 2 palavras por vez, branco em negrito com contorno preto, no terço inferior,
sem destaque em amarelo, sem texto de rodapé. Some nos cartões A/B (12,6–19,6 s) e CTA (59,5 s em diante), que já mostram o texto."""
SPOKEN = True
ONE_WORD = False
MAX_WORDS = 2
LEG_TAGS = r'\fs96'
KEYPH = []
HLW = ()
LEG_MV = []
LEG_HIDE = [(12.6, 19.6), (59.5, 99.0)]
def HUD(wt): return []
def NOTES(wt): return []      # o selo "HISTÓRIA DE FICÇÃO • FATOS REAIS" está na camada de títulos (mograph.py), uma vez só
LEG_FX = []
# blocos escritos à mão (pente fino das legendas): cada um faz sentido sozinho; 1–2 palavras, 3 só quando as curtas pedem
BLOCKS = '''Ele tropeçou | numa pedra. | E decidiu | construir | um castelo. |
Um carteiro | na França, | na sua rota | de todo dia. |
Por 33 anos, | ele vai | construir | um palácio | sozinho. |
Ele sonhava | com esse palácio | há anos, | em segredo. |
E se | fosse você? | A: | você joga | a pedra fora | e segue | a rota. | B: | você leva | a pedra | pra casa. |
Ele leva. | Todo dia, | ele volta | com pedras | no bolso, | depois | no cesto, | depois | no carrinho | de mão. |
Os vizinhos | riem: | velho louco | enchendo | o jardim | de pedras. |
Ele não para. | Ele anda | o dia todo, | carrega tudo | nas costas | e volta | no escuro. |
À noite, | com a lanterna, | ele empilha | pedra | por pedra. |
Você vê: | ele não tinha | dinheiro | nem faculdade. | Só tinha | a rota, | as pedras | e as imagens | dos cartões | que entregava. |
Igual montar | Lego | sem manual, | só com | o que acha | na rua. |
Anos depois, | o jardim | virou | um palácio. | Hoje, | ele é | monumento | da França. | Milhares | visitam | todo ano. | O louco | tinha razão. |
Ele queria | ser enterrado | lá dentro. | Não deixaram. | Então ele | construiu | o próprio | túmulo. |
E você, | teria levado | a pedra? | Comenta | A ou B.'''
