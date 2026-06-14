# API de Gerenciamento de Produtos

**Aluno:** Leone Moreira  
**Matrícula:** 202021923  
**Curso:** Engenharia de Software — Universidade de Vassouras  
**Disciplina:** Desenvolvimento de APIs com FastAPI  
**Professor:** Fabricio  

---

## Pré-requisitos

- Docker e Docker Compose instalados
- Python 3.11+
- pip

---

## Como subir o banco de dados com Docker

Suba **apenas o banco de testes** (necessário para rodar os testes):

```bash
docker-compose up -d db_test
```

Para subir o banco de desenvolvimento também:

```bash
docker-compose up -d
```

Aguarde os containers ficarem `healthy` antes de prosseguir:

```bash
docker-compose ps
```

---

## Instalação das dependências

```bash
pip install -r requirements.txt
```

---

## Como executar os testes

```bash
docker-compose up -d db_test
pytest --cov=main -v
```

Comando completo de verificação final:

```bash
docker-compose up -d db_test && pytest --cov=main -v
```

---

## Saída esperada do pytest

```
================================================= test session starts ==================================================
platform linux -- Python 3.11.x, pytest-8.2.2, pluggy-1.x.x
rootdir: /seu_repositorio
configfile: pytest.ini
collected 16 items

tests/test_produtos.py::test_listar_produtos_banco_vazio PASSED                                                  [  6%]
tests/test_produtos.py::test_criar_produto_retorna_201 PASSED                                                    [ 12%]
tests/test_produtos.py::test_criar_produto_aparece_na_listagem PASSED                                            [ 18%]
tests/test_produtos.py::test_buscar_produto_por_id_sucesso PASSED                                                [ 25%]
tests/test_produtos.py::test_buscar_produto_id_inexistente_retorna_404 PASSED                                    [ 31%]
tests/test_produtos.py::test_deletar_produto_retorna_204 PASSED                                                  [ 37%]
tests/test_produtos.py::test_deletar_produto_confirmado_com_get PASSED                                           [ 43%]
tests/test_produtos.py::test_deletar_produto_inexistente_retorna_404 PASSED                                      [ 50%]
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload0] PASSED                         [ 56%]
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload1] PASSED                         [ 62%]
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload2] PASSED                         [ 68%]
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload3] PASSED                         [ 75%]
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload4] PASSED                         [ 81%]
tests/test_produtos.py::test_banco_isolado_entre_execucoes PASSED                                                [ 87%]
tests/test_produtos.py::test_criar_produto_valores_padrao PASSED                                                 [ 93%]
tests/test_produtos.py::test_persistencia_no_banco PASSED                                                        [100%]

---------- coverage: platform linux, python 3.11 ----------
Name      Stmts   Miss  Cover
-----------------------------
main.py      47      0   100%
-----------------------------
TOTAL        47      0   100%

================================================== 16 passed in 3.xx s ================================================
```

---

## Como o isolamento entre testes funciona

O isolamento é garantido pela fixture `client` definida no `conftest.py`. Ela opera em três fases:

**Setup (antes de cada teste):**  
`Base.metadata.create_all(bind=engine_test)` cria todas as tabelas no banco de testes (porta 5433) do zero.

**Substituição via Dependency Injection:**  
`app.dependency_overrides[get_db]` substitui a função `get_db` original pela versão que aponta para o banco de testes. Isso garante que nenhum teste toque no banco de desenvolvimento.

**Teardown (após cada teste):**  
O `yield` no meio da fixture separa o setup do teardown. Após o teste finalizar, `Base.metadata.drop_all(bind=engine_test)` destrói todas as tabelas e `app.dependency_overrides.clear()` remove a substituição.

Isso significa que cada função de teste começa com um banco completamente limpo e vazio, sem nenhum estado residual de testes anteriores. A ordem de execução dos testes não importa.

---

## Como rodar a API localmente (desenvolvimento)

```bash
docker-compose up -d db
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/produtos_db uvicorn main:app --reload
```

Acesse a documentação interativa em: `http://localhost:8000/docs`
