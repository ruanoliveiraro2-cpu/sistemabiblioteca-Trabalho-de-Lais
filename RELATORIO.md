# Relatório: Resgate do Sistema de Biblioteca

**Disciplina:** Teste e Manutenção de Software  
**Repositório:** https://github.com/ruanoliveiraro2-cpu/sistemabiblioteca-Trabalho-de-Lais  
**Versão entregue:** tag `v1.0`

| Integrante | GitHub | Papel |
|---|---|---|
| Ruan | ruanoliveiraro2-cpu | Refatoração + DevOps (CI), plano de testes e suíte PyTest |
| Jean Pierre | jpierreribeiro | Manutenção corretiva (empréstimos) e preventiva |
| Guilherme | santosguilhermegssantos-create | Manutenção adaptativa |
| Deivid | deivieu55-creator | Registro de defeitos (issues) e teste no Postman |

---

## 1. O sistema e o estado inicial

Sistema de biblioteca em Python: cadastro de livros e usuários, empréstimos com prazo de 14 dias, limite de 3 por usuário, multa de R$ 0,50 por dia de atraso e um resumo com atrasados, ranking e taxa de ocupação. Funciona pelo terminal (`main.py`) e por uma interface web com API JSON (`web.py`).

Estado em que recebemos (fork de `lais-cardoso/sistemabiblioteca`):

- nenhum teste automatizado e cobertura de 0%;
- nenhum CI;
- 7 defeitos de regra de negócio e 1 de compatibilidade (seção 2);
- um arquivo `dados\biblioteca.json` com nome inválido no repositório, já sinal do bug de caminho.

Pelo uso normal o sistema parecia funcionar. Os problemas só apareceram quando testamos situações de limite, como um quarto empréstimo, um livro sem cópia, uma devolução com atraso de um dia ou um acervo vazio.

---

## 2. Plano de testes e registro de defeitos

O plano está em [`PLANO_DE_TESTES.md`](PLANO_DE_TESTES.md), com 10 casos de teste (CT-01 a CT-10). Ele tem escopo, estratégia e, para cada caso, entrada, resultado esperado e resultado obtido antes das correções.

**Estratégia, em resumo:**

- **Caixa-preta:** casos tirados do que o sistema promete, sem olhar o código. Exemplos: a busca deveria ignorar maiúsculas (CT-02); com acervo vazio a ocupação deveria ser 0% (CT-08).
- **Caixa-branca:** casos desenhados lendo o código. Exemplos: o `>` no limite de empréstimos (CT-05) e o `+ 1` no cálculo da multa (CT-07). São erros de valor-limite que dificilmente aparecem usando o sistema normalmente.
- **Unitário:** cada regra isolada (`emprestar`, `devolver`, `calcular_multa`...).
- **Integração:** a API web de ponta a ponta (CT-10 e a coleção do Postman).

**Defeitos registrados como issues:**

| Issue | Defeito | Gravidade | Tipo | Caso | Corrigido em |
|---|---|---|---|---|---|
| #8 | Usuário passa do limite de 3 empréstimos | alta | corretiva | CT-05 | PR #3 |
| #9 | Empresta livro sem cópia (estoque negativo) | alta | corretiva | CT-04 | PR #3 |
| #11 | Devolução não repõe a cópia | alta | corretiva | CT-06 | PR #3 |
| #12 | Multa cobra um dia a mais | média | corretiva | CT-07 | PR #3 |
| #13 | Busca diferencia maiúsculas | média | corretiva | CT-02 | PR #5 |
| #15 | Ocupação quebra com acervo vazio | média | corretiva | CT-08 | PR #5 |
| #16 | Ranking em ordem crescente | baixa | corretiva | (teste do ranking) | PR #5 |
| #17 | Caminho de dados só funciona no Windows, sem UTF-8 e com `utcnow` obsoleto | média | adaptativa | CT-09 | PR #6 |
| #4 | Filtrar livros disponíveis | — | evolutiva | — | PR #5 |
| #\_\_ | Refatorar `imprimir_resumo` e documentar | — | preventiva | — | PR #10 |

---

## 3. Automação e regressão

**PyTest:** os casos do plano viraram testes em `tests/test_biblioteca.py`. Depois foi criado `tests/test_resumo.py` para proteger a refatoração preventiva. São 14 testes, todos passando.

Quando a suíte entrou, **7 testes falharam**: eram exatamente os bugs do plano. Cada correção fez o seu teste passar, e a partir daí ele funciona como **teste de regressão**: se alguém reintroduzir o bug, o CI acusa.

**Postman:** a coleção `biblioteca.postman_collection.json` tem 10 pedidos encadeados contra a API (cadastrar, buscar, emprestar, devolver, filtrar, resumo). Os pedidos 02, 06 e 09 conferem pela API os bugs de busca, estoque e devolução. Para rodar: `python web.py`, importar a coleção no Postman e usar *Run collection*.

[inserir print do Run collection]

**CI (GitHub Actions):** o workflow `.github/workflows/tests.yml` roda `pytest --cov` a cada push e pull request. Ele entrou antes da suíte de testes e por isso ficou vermelho no começo: sem nenhum teste, o pytest termina com erro (código 5). Depois, ficou vermelho enquanto ainda havia bugs abertos, e verde a partir do merge das correções.

![Aba Actions com as execuções verdes](docs/ci-actions.png)

---

## 4. Manutenções

Toda mudança entrou por pull request, e nada foi commitado direto na `main`.

| Tipo | Issue | Branch | PR | O que mudou | Regressão |
|---|---|---|---|---|---|
| Corretiva | #8, #9, #11, #12 | `corretiva/emprestimos-jp` | #3 | `>` → `>=` no limite; checagem de estoque; devolução repõe a cópia; tira o `+ 1` da multa | CT-04 a CT-07 |
| Corretiva | #13, #15, #16 | `feat/filtro-disponiveis` | #5 | busca com `.lower()`; ocupação 0 com acervo vazio; ranking decrescente | CT-02, CT-08, ranking |
| Evolutiva | #4 | `feat/filtro-disponiveis` | #5 | `GET /api/livros?disponivel=true` e `livros.listar_disponiveis()` | testes do filtro |
| Adaptativa | #17 | `adaptativa/compatibilidade` | #6 | caminho com `os.path.join`, UTF-8, cria a pasta `dados`, `date.today()` no lugar de `utcnow()`, remove o arquivo com nome inválido | CT-09 e a suíte inteira |
| Preventiva | #\_\_ | `preventiva/refatora-resumo` | #10 | `imprimir_resumo()` passou a usar funções de contagem (`total_exemplares`, `total_disponiveis`, `contar_emprestimos`) em vez de repetir os laços; `taxa_ocupacao()` reaproveita as mesmas funções; docstrings | `test_resumo.py`: saída do resumo idêntica |

**Corretiva (empréstimos, PR #3).** Os testes CT-04 a CT-07 falhavam. Lendo `emprestimos.py`: o limite usava `>` (com 3 empréstimos ativos, `3 > 3` é falso e o 4º passava), `emprestar()` não conferia o estoque, `devolver()` não devolvia a cópia ao livro e a multa somava `+ 1` aos dias de atraso. Cada bug foi corrigido num commit separado e o teste correspondente passou a passar sem quebrar os outros.

**Corretiva (relatórios e busca) e evolutiva (PR #5).** A busca passou a comparar em minúsculas, a taxa de ocupação retorna 0 com acervo vazio e o ranking ficou em ordem decrescente. No mesmo PR entrou o filtro de livros disponíveis na API, com testes próprios.

**Adaptativa (PR #6).** No Linux, salvar os dados criava um arquivo chamado `dados\biblioteca.json` na raiz, porque o caminho estava escrito com a barra do Windows. O caminho passou a ser montado com `os.path.join`, a pasta `dados` é criada se não existir e o arquivo é lido e gravado em UTF-8. Em `relatorios.py`, `datetime.utcnow()`, obsoleto no Python 3.12, virou `date.today()`. Testamos salvando e carregando um livro com acento.

**Preventiva (PR #10).** `imprimir_resumo()` recalculava na mão, com quatro laços, valores que outras funções já calculavam. Antes de mexer, criamos um teste que grava a saída exata do resumo; ele passou no código antigo. Depois da refatoração o mesmo teste continuou passando, o que prova que o comportamento não mudou. `relatorios.py` foi a 100% de cobertura.

---

## 5. Métricas de antes e depois

| Métrica | Antes | Depois |
|---|---|---|
| Testes automatizados (PyTest) | 0 | 14 |
| Testes passando | 0 | 14 |
| Testes de API (Postman) | 0 | 10 pedidos |
| Cobertura do código | 0% | 49% (*) |
| Bugs conhecidos em aberto | 8 | 0 |
| CI | não tinha | verde na `main` |
| Pull requests aceitos | 0 | 8 |

(*) Medido com `pytest --cov` na `main`, sem contar os arquivos de teste. Por módulo: `relatorios.py` 100%, `emprestimos.py` 87%, `usuarios.py` 82%, `livros.py` 78%, `web.py` 42%, `storage.py` 29% e `main.py` 0% (o menu interativo com `input()`, fora do escopo do plano).

---

## 6. Lições aprendidas

**O que deu errado:**

- O CI entrou antes dos testes e ficou vermelho no começo. A ordem certa era a suíte primeiro.
- As issues dos defeitos foram abertas depois das correções. O certo seria registrar o defeito antes e o PR fechar a issue com `Closes #N`, como fizemos na preventiva.
- Alguns PRs foram mergeados pelo próprio autor, sem revisão de outra pessoa.
- O PR #5 juntou correções e uma funcionalidade nova. Um PR por tipo de manutenção seria mais fácil de revisar e rastrear.

**O que aprendemos:**

- Os bugs de valor-limite (`>` vs `>=`, `+ 1`) só apareceram lendo o código (caixa-branca); usando o sistema normalmente ninguém percebia.
- Com os testes prontos, mudar o código ficou seguro: cada correção mostrava na hora se tinha quebrado outra coisa.
- Na refatoração, gravar a saída antes de mexer foi o que nos deu confiança de que nada mudou.

**O que faríamos diferente:** abrir as issues logo depois do plano de testes, colocar os testes antes do CI e exigir revisão de outra pessoa em todo PR.
