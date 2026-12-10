import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import emprestimos
import livros
import relatorios
import usuarios

# Saida esperada do resumo, gravada ANTES da refatoracao de imprimir_resumo().
# Se a refatoracao mudar qualquer linha do que aparece no terminal, este teste falha.
SAIDA_ESPERADA = """\
===== RESUMO DA BIBLIOTECA =====
Total de exemplares: 5
Disponiveis: 3
Emprestimos ativos: 2
Emprestimos encerrados: 1
Atrasados: 1
  - Dom Casmurro (previsto para 15/11/2026)
Mais emprestados:
  - Dom Casmurro 2
  - Iracema 1
Ocupacao: 40.0%
"""


@pytest.fixture(autouse=True)
def limpar_estado():
    livros.LIVROS.clear()
    usuarios.USUARIOS.clear()
    emprestimos.EMPRESTIMOS.clear()


def test_imprimir_resumo_saida_identica(capsys):
    ana = usuarios.cadastrar_usuario("Ana", "ana@email.com")
    beto = usuarios.cadastrar_usuario("Beto", "beto@email.com")
    dom = livros.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, copias=3)
    ira = livros.cadastrar_livro("Iracema", "Jose de Alencar", 1865, copias=2)

    # emprestado e devolvido
    e1 = emprestimos.emprestar(ana["id"], dom["id"], data=date(2026, 10, 1))
    emprestimos.devolver(e1["id"], data=date(2026, 10, 5))
    # ativo e atrasado (prazo venceu em 15/11/2026)
    emprestimos.emprestar(beto["id"], dom["id"], data=date(2026, 11, 1))
    # ativo e no prazo
    emprestimos.emprestar(ana["id"], ira["id"], data=date.today())

    relatorios.imprimir_resumo()

    assert capsys.readouterr().out == SAIDA_ESPERADA


def test_imprimir_resumo_acervo_vazio(capsys):
    relatorios.imprimir_resumo()
    saida = capsys.readouterr().out
    assert "Total de exemplares: 0" in saida
    assert "Ocupacao: 0.0%" in saida
