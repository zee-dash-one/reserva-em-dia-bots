"""A skill de Discord da MALICE só pode citar ferramentas que existem e deve dizer quais pedem o botão."""
import re
import unittest
from pathlib import Path

from malice.reserva_discord import admin, gate

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "malice/skills/discord-reserva-em-dia/SKILL.md").read_text(encoding="utf-8")


class SkillDiscord(unittest.TestCase):
    def test_cabecalho_do_hermes(self):
        self.assertTrue(SKILL.startswith("---\nname: discord-reserva-em-dia\ndescription: '"))

    def test_cita_toda_ferramenta_propria(self):
        for name in admin.SPECS:
            self.assertIn(f"discord_{name}", SKILL, f"a skill não ensina discord_{name}")

    def test_nao_cita_ferramenta_que_nao_existe(self):
        citadas = set(re.findall(r"`discord_([a-z_]+)`", SKILL)) - {"admin"}
        self.assertLessEqual(citadas, set(admin.SPECS))

    def test_acoes_nativas_citadas_existem_na_trava(self):
        nativas = set().union(*gate.DIRECT_ACTIONS.values()) | {"add_role", "remove_role", "delete_message"}
        for action in ("fetch_messages", "search_members", "create_thread", "list_channels", "member_info",
                       "pin_message", "add_role", "remove_role", "delete_message"):
            self.assertIn(action, nativas)
            self.assertIn(action, SKILL)

    def test_o_que_pede_botao_esta_na_tabela_certa(self):
        com_botao = SKILL.split("**Com botão de aprovar")[1]
        for name in admin.SPECS:
            if f"discord_{name}" in gate.DIRECT:
                self.assertIsNone(re.search(rf"`discord_{name}`", com_botao.split("## O servidor")[0]),
                                 f"discord_{name} roda direto, mas a skill diz que pede botão")
            else:
                self.assertIsNotNone(re.search(rf"`discord_{name}`", com_botao), f"discord_{name} pede botão e a skill não avisa")

    def test_canal_que_nao_aparece_nao_e_canal_que_nao_existe(self):
        self.assertIn("Nunca** diga que não existe", SKILL)

    def test_canal_publico_nao_recebe_detalhe_interno(self):
        self.assertIn("Trate **todo canal como público**", SKILL)

    def test_regras_de_resposta(self):
        for frase in ("raciocínio", "áudio", "discord_estrutura", "administrador"):
            self.assertIn(frase, SKILL)


if __name__ == "__main__":
    unittest.main()
