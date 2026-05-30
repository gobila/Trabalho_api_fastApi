def test_listar_atletas_vazio(client):
    response = client.get("/atletas/")
    assert response.status_code == 200
    assert response.json() == []

def test_cadastrar_atleta_sucesso(client):
    atleta_data = {
        "nome": "Amanda Oliveira",
        "idade": 28,
        "peso": 62.0,
        "altura": 1.68,
        "objetivo": "Perda de peso"
    }
    response = client.post("/atletas/", json=atleta_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["nome"] == atleta_data["nome"]
    assert data["idade"] == atleta_data["idade"]
    assert data["peso"] == atleta_data["peso"]
    assert data["altura"] == atleta_data["altura"]
    assert data["objetivo"] == atleta_data["objetivo"]
    assert "id" in data

def test_cadastrar_atleta_validacao_idade(client):
    # Idade negativa
    atleta_data = {
        "nome": "Amanda Oliveira",
        "idade": -5,
        "peso": 62.0,
        "altura": 1.68,
        "objetivo": "Perda de peso"
    }
    response = client.post("/atletas/", json=atleta_data)
    assert response.status_code == 422

def test_cadastrar_atleta_validacao_objetivo_curto(client):
    # Objetivo muito curto (min_length=2)
    atleta_data = {
        "nome": "Amanda Oliveira",
        "idade": 28,
        "peso": 62.0,
        "altura": 1.68,
        "objetivo": "A"
    }
    response = client.post("/atletas/", json=atleta_data)
    assert response.status_code == 422

def test_listar_atletas_com_dados(client, test_atleta):
    response = client.get("/atletas/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == test_atleta.id
    assert data[0]["nome"] == test_atleta.nome

def test_listar_treinos_atleta_inexistente(client):
    response = client.get("/atletas/999/treinos")
    assert response.status_code == 404
    assert response.json()["detail"] == "Atleta com ID 999 não encontrado."

def test_listar_treinos_atleta_existente_vazio(client, test_atleta):
    response = client.get(f"/atletas/{test_atleta.id}/treinos")
    assert response.status_code == 200
    assert response.json() == []
