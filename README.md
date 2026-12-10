# Sistema de Biblioteca

Sistema simples de biblioteca em Python, usado como base do projeto final de Teste e Manutenção de Software.

## O que o sistema faz

- Cadastra livros (com número de cópias) e busca por título.
- Cadastra usuários.
- Registra empréstimos (prazo de 14 dias, limite por usuário) e devoluções, com multa por atraso.
- Gera um resumo com livros atrasados, mais emprestados e taxa de ocupação do acervo.

## Estrutura

- `livros.py`: cadastro e busca de livros
- `usuarios.py`: cadastro de usuários
- `emprestimos.py`: empréstimos, devoluções e multas
- `relatorios.py`: relatórios
- `storage.py`: salva e carrega os dados em JSON
- `main.py`: menu principal (terminal)
- `web.py`: servidor web com API JSON e interface no navegador
- `static/`: front-end (HTML, CSS e JavaScript puro)

## Como executar

Requer Python 3.10 ou superior. Não há dependências externas.

Pelo terminal:

```bash
python main.py
```

Pelo navegador:

```bash
python web.py          # abre em http://localhost:8000
python web.py 8080     # porta personalizada
```

Na interface web os dados são gravados em `dados/` após cada alteração.

### API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/livros?q=termo` | Lista livros (filtra por título se `q` for informado) |
| GET | `/api/livros?disponivel=true` | Lista só os livros com cópia disponível |
| POST | `/api/livros` | Cadastra livro `{titulo, autor, ano, copias}` |
| DELETE | `/api/livros/<id>` | Remove livro |
| GET | `/api/usuarios` | Lista usuários |
| POST | `/api/usuarios` | Cadastra usuário `{nome, email}` |
| GET | `/api/emprestimos` | Lista empréstimos |
| POST | `/api/emprestimos` | Empresta `{usuario_id, livro_id}` |
| POST | `/api/emprestimos/<id>/devolucao` | Devolve e retorna `{multa}` |
| GET | `/api/resumo` | Totais, atrasados, mais emprestados e ocupação |

## Testes

Instale as dependências de teste (de preferência num ambiente virtual):

```bash
python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install pytest pytest-cov
```

Rode a suíte com cobertura:

```bash
pytest --cov
```

- `tests/test_biblioteca.py`: casos do plano de testes (`PLANO_DE_TESTES.md`), incluindo a API web.
- `tests/test_resumo.py`: garante que a saída do resumo não muda.
- `biblioteca.postman_collection.json`: testes da API no Postman. Rode `python web.py`, importe a coleção e use *Run collection*.

O GitHub Actions (`.github/workflows/tests.yml`) roda os testes a cada push e pull request.

## Documentação do projeto

- `PLANO_DE_TESTES.md`: plano de testes.
- `RELATORIO.md`: relatório do trabalho, com as manutenções e as métricas de antes e depois.
