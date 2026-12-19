# Projeto E se? (animation-engine)

## VOZ FIXA DO E SE?
- Nome: Luciano - Animado e Dinâmico (ElevenLabs, voz profissional da biblioteca, pt-BR)
- voice_id: FOhTvAmqIK234DPck9zT
- Velocidade: normal (1.0). Nunca acelerar a voz: se a narração passar do alvo, cortar texto.
- Nunca trocar esta voz. Se ela estiver indisponível, parar e avisar o Bruno.
- Modelo: eleven_multilingual_v2. Ritmo medido: ~2,84 palavras/s.
- A chave do ElevenLabs nunca aparece no repositório nem no chat (é injetada pelo ambiente).

## Regras de produção
- Placa do hotel em português: "SILÊNCIO".
- Gerar voz só depois da aprovação do texto (créditos limitados).
- Render em etapas: rascunho 540x960 completo para pente fino; prévia 1080x1920 só após aprovação; final só com aprovação.
- Legendas palavra a palavra na faixa inferior, nunca sobre rosto/corpo.
- Calibração privada: NÃO POSTAR nada.

## FERRAMENTAS OFICIAIS
- animation-engine (skill) + Blender 5.2.6 LTS são as ferramentas oficiais do projeto (decisão do Bruno, 19/12/2026).
- cartoon-shorts-kit está fora do projeto: não procurar, não instalar, não usar.
- Personagem 2D chapado (vídeo "Ele pagou caro pra perder"): plano 2D com rig simples dentro do cenário 3D, recebendo luz e
  projetando sombra real; proporções cabeça 45 % / corpo 25 % / pernas palito 30 %. Construído à parte da engine.

## BLENDER OFICIAL: 5.2.6 LTS
- Versão oficial do projeto: Blender 5.2.6 LTS (aprovada pelo Bruno em 19/12/2026). Não usar a 4.2 (fora de suporte desde jul/2026) nem a 5.3 (não é LTS).
- Nunca voltar para a 4.2 sem ok do Bruno. Se um script quebrar numa troca de versão, avisar antes de reescrever.
- Sessão nova: o contêiner não guarda o Blender. Reinstalar de blender.org e conferir o SHA-256 oficial:
  `https://download.blender.org/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz` (checksum em `blender-5.2.6.sha256`),
  extrair em /opt e ligar `blender` em /usr/local/bin. Confirmar com `blender --version` → `Blender 5.2.6 LTS`.
- Modelos-herói (carroceria, placa de neve, carreta do canhão): `cd stories/e-se-silencio/blender && blender -b --factory-startup --python models.py`
  grava `../assets/*.npz`. Os .npz atuais foram gerados no 5.2.6.
