import pytest


def test_listar_produtos_banco_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []


def test_criar_produto_retorna_201(client):
    payload = {"nome": "Notebook", "preco": 3500.00, "estoque": 5, "ativo": True}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["nome"] == "Notebook"
    assert data["preco"] == 3500.00


def test_criar_produto_aparece_na_listagem(client):
    payload = {"nome": "Mouse", "preco": 89.90, "estoque": 20, "ativo": True}
    client.post("/produtos", json=payload)
    response = client.get("/produtos")
    assert response.status_code == 200
    nomes = [p["nome"] for p in response.json()]
    assert "Mouse" in nomes


def test_buscar_produto_por_id_sucesso(produto_existente, client):
    produto_id = produto_existente["id"]
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 200
    assert response.json()["id"] == produto_id


def test_buscar_produto_id_inexistente_retorna_404(client):
    response = client.get("/produtos/99999")
    assert response.status_code == 404


def test_deletar_produto_retorna_204(produto_existente, client):
    produto_id = produto_existente["id"]
    response = client.delete(f"/produtos/{produto_id}")
    assert response.status_code == 204


def test_deletar_produto_confirmado_com_get(produto_existente, client):
    produto_id = produto_existente["id"]
    client.delete(f"/produtos/{produto_id}")
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 404


def test_deletar_produto_inexistente_retorna_404(client):
    response = client.delete("/produtos/99999")
    assert response.status_code == 404


@pytest.mark.parametrize("payload", [
    {"nome": "", "preco": 10.0},
    {"nome": "Produto", "preco": 0},
    {"nome": "Produto", "preco": -5.0},
    {"preco": 10.0},
    {"nome": "Produto"},
])
def test_criar_produto_payload_invalido_retorna_422(client, payload):
    response = client.post("/produtos", json=payload)
    assert response.status_code == 422


def test_banco_isolado_entre_execucoes(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert len(response.json()) == 0
    payload = {"nome": "Produto Isolamento", "preco": 19.90}
    client.post("/produtos", json=payload)
    response = client.get("/produtos")
    assert len(response.json()) == 1


def test_criar_produto_valores_padrao(client):
    payload = {"nome": "Produto Simples", "preco": 9.90}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["estoque"] == 0
    assert data["ativo"] is True


def test_persistencia_no_banco(client):
    payload = {"nome": "Teclado", "preco": 199.90, "estoque": 3}
    post_response = client.post("/produtos", json=payload)
    produto_id = post_response.json()["id"]
    get_response = client.get(f"/produtos/{produto_id}")
    assert get_response.status_code == 200
    assert get_response.json()["nome"] == "Teclado"
    assert get_response.json()["preco"] == 199.90
