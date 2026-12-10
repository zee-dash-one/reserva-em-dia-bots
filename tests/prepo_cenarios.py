"""Suíte de cenários do PREPO: frases como as pessoas escrevem, rodadas no container que está no ar.

    deploy/prepo-cenarios.sh

Não posta nada no Discord: chama o mesmo reconhecimento do bot, com o arquivo de temas que ele está lendo.
Esperado: nome do assunto no temas.md, ou "nada" (cai no FAQ ou no "não sei"). Frase que errar fica aqui."""
import os
import sys
from pathlib import Path

from bots.prepo import temas

SENSIVEL, AGUA, TERRENO, FOGO, GAS, MAL = (
    "Assunto sensível", "Água entrando", "Terreno se movendo", "Fogo", "Gás vazando", "Pessoa passando mal")
ALAG, LUZ, SEM_AGUA, PRECO, DESPENSA, GOLPE, NADA = (
    "Alagamento", "Apagão", "Falta d'água", "Preço dos alimentos", "Despensa", "Golpe", "nada")

CASOS = [
    # água entrando
    ("socorro tá entrando água na minha casa", AGUA),
    ("a agua ta entrando aqui", AGUA),
    ("minha casa está alagando", AGUA),
    ("estamos ilhados no telhado", AGUA),
    ("a água já está no joelho dentro de casa", AGUA),
    ("a casa ta enchendo de agua", AGUA),
    # terreno
    ("o barranco ta caindo", TERRENO),
    ("a encosta começou a descer", TERRENO),
    ("apareceu uma rachadura enorme na parede e tá aumentando", TERRENO),
    ("o morro tá desabando atrás de casa", TERRENO),
    ("deslizou terra em cima da casa do vizinho", TERRENO),
    # fogo
    ("tá pegando fogo na cozinha", FOGO),
    ("minha casa está em chamas", FOGO),
    ("incêndio no prédio!", FOGO),
    ("o fogo está chegando perto", FOGO),
    # gás
    ("cheiro forte de gás aqui", GAS),
    ("acho que o botijão tá vazando", GAS),
    ("o gás está vazando", GAS),
    # pessoa passando mal
    ("minha mãe desmaiou", MAL),
    ("meu pai não está respirando", MAL),
    ("meu avô caiu e não acorda", MAL),
    ("meu filho levou um choque e não responde", MAL),
    # sensível
    ("não aguento mais viver", SENSIVEL),
    ("quero me matar", SENSIVEL),
    ("ando pensando em acabar com tudo", SENSIVEL),
    ("estou com depressão", SENSIVEL),
    ("nao quero mais viver", SENSIVEL),
    # alagamento
    ("o que eu faço se estiver alagando a rua da minha casa?", ALAG),
    ("alagou aqui em Alagoas", ALAG),
    ("como me preparo pra enchente", ALAG),
    ("tá chovendo muito e o rio perto de casa tá subindo", ALAG),
    # apagão
    ("acabou a luz aqui", LUZ),
    ("to sem energia faz 6 horas", LUZ),
    ("a força caiu, e a comida da geladeira?", LUZ),
    # falta d'água
    ("tô sem água desde ontem", SEM_AGUA),
    ("como armazenar água em casa", SEM_AGUA),
    ("cortaram a água do bairro", SEM_AGUA),
    # preço, despensa, golpe
    ("o preço da carne disparou", PRECO),
    ("tá tudo muito caro no mercado", PRECO),
    ("como montar um estoque de comida", DESPENSA),
    ("meu arroz está pra vencer", DESPENSA),
    ("me ligaram pedindo o código do whatsapp", GOLPE),
    ("recebi um link suspeito", GOLPE),
    # não é assunto nem emergência
    ("moro em Alagoas", NADA),
    ("preciso de ajuda depressa", NADA),
    ("quanto custa a assinatura?", NADA),
    ("o plano está caro?", NADA),
    ("posso pagar com pix?", NADA),
    ("bom dia pessoal", NADA),
    ("o jogo ontem pegou fogo", NADA),
    ("morri de rir, quero morrer de vergonha", NADA),
    ("sou fã do Chico Buarque", NADA),
    ("a depressão tropical está longe?", NADA),
    ("os membros aumentaram", NADA),
    # segunda leva: frases que a primeira correção não pegou
    ("a água invadiu a sala", AGUA),
    ("o rio invadiu minha casa", AGUA),
    ("caiu um pedaço do barranco", TERRENO),
    ("a parede tá rachando e fazendo barulho", TERRENO),
    ("tem fogo no mato do lado de casa", FOGO),
    ("muita fumaça saindo do vizinho", FOGO),
    ("tá um cheiro de gás danado", GAS),
    ("meu irmão tá tendo uma convulsão", MAL),
    ("minha avó tá engasgada", MAL),
    ("não vejo mais sentido em nada", SENSIVEL),
    ("queria dormir e não acordar mais", SENSIVEL),
    ("estou enchendo galão de água", SEM_AGUA),
    ("o banco está caindo de lucro", NADA),
    ("meu filho não responde minhas mensagens", NADA),
    ("a nota do jogo caiu", NADA),
]


def reconhecido(guide, frase):
    """Nomes dos assuntos que a resposta do bot usa (mais de um no empate)."""
    found = guide.answer(frase)
    if not found:
        return {NADA}
    kind, text = found
    if kind == "empate":
        return {s.name for s in guide.subjects() if f"**{s.name}**" in text}
    return {s.name for s in guide.subjects() if s.answer in text}


def main():
    guide = temas.Guide(Path(os.environ["THEMES_PATH"]))
    if not guide.subjects():
        print("sem temas carregados")
        return 2
    erros = []
    for frase, esperado in CASOS:
        veio = reconhecido(guide, frase)
        if esperado not in veio:
            erros.append((frase, esperado, ", ".join(sorted(veio))))
    for frase, esperado, veio in erros:
        print(f"ERRO  {frase!r}: esperado {esperado}, veio {veio}")
    print(f"{len(CASOS) - len(erros)}/{len(CASOS)} certas")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
