from datetime import date

import livros
import emprestimos


def livros_atrasados(hoje=None):
    """Emprestimos ainda nao devolvidos cuja data prevista ja passou."""
    if hoje is None:
        hoje = date.today()
    lista = []
    for e in emprestimos.EMPRESTIMOS:
        if e["devolvido_em"] is None and e["data_prevista"] < hoje:
            lista.append(e)
    return lista


def livros_mais_emprestados(top=3):
    """Lista de (titulo, quantidade) dos livros mais emprestados, do maior para o menor."""
    contagem = {}
    for e in emprestimos.EMPRESTIMOS:
        contagem[e["livro_id"]] = contagem.get(e["livro_id"], 0) + 1
    ordenado = sorted(contagem.items(), key=lambda x: x[1], reverse=True)
    resultado = []
    for livro_id, qtd in ordenado[:top]:
        l = livros.buscar_por_id(livro_id)
        resultado.append((l["titulo"], qtd))
    return resultado


def total_exemplares():
    """Soma das copias de todos os livros do acervo."""
    return sum(l["copias"] for l in livros.LIVROS)


def total_disponiveis():
    """Soma das copias que estao na biblioteca (nao emprestadas)."""
    return sum(l["disponiveis"] for l in livros.LIVROS)


def contar_emprestimos(ativos):
    """Conta os emprestimos ativos (ativos=True) ou ja devolvidos (ativos=False)."""
    return sum(1 for e in emprestimos.EMPRESTIMOS
               if (e["devolvido_em"] is None) == ativos)


def taxa_ocupacao():
    """Porcentagem de exemplares emprestados. Acervo vazio da 0.0."""
    total = total_exemplares()
    if total == 0:
        return 0.0
    return (total - total_disponiveis()) / total * 100


def imprimir_resumo():
    """Mostra no terminal o resumo da biblioteca (opcao 6 do menu)."""
    print("===== RESUMO DA BIBLIOTECA =====")
    print("Total de exemplares:", total_exemplares())
    print("Disponiveis:", total_disponiveis())
    print("Emprestimos ativos:", contar_emprestimos(ativos=True))
    print("Emprestimos encerrados:", contar_emprestimos(ativos=False))

    atrasados = livros_atrasados()
    print("Atrasados:", len(atrasados))
    for e in atrasados:
        livro = livros.buscar_por_id(e["livro_id"])
        prevista = e["data_prevista"].strftime("%d/%m/%Y")
        print("  -", livro["titulo"], "(previsto para", prevista + ")")

    print("Mais emprestados:")
    for titulo, qtd in livros_mais_emprestados():
        print("  -", titulo, qtd)
    print("Ocupacao: %.1f%%" % taxa_ocupacao())
