from unittest.mock import patch

def test_listar_treinos_vazio(client):
    response = client.get("/treinos/")
    assert response.status_code == 200
    assert response.json() == []

def test_cadastrar_treino_manual_atleta_inexistente(client):
    treino_data = {
        "nome": "Treino A",
        "descricao": "Treino focado em peito e tríceps",
        "atleta_id": 999
    }
    response = client.post("/treinos/", json=treino_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Atleta com ID 999 não cadastrado."

def test_cadastrar_treino_manual_sucesso(client, test_atleta):
    treino_data = {
        "nome": "Treino A",
        "descricao": "Treino focado em peito e tríceps",
        "atleta_id": test_atleta.id
    }
    response = client.post("/treinos/", json=treino_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["nome"] == treino_data["nome"]
    assert data["descricao"] == treino_data["descricao"]
    assert data["atleta_id"] == test_atleta.id
    assert "id" in data
    assert "data_criacao" in data

def test_listar_treinos_com_dados(client, test_atleta):
    # Cadastra um treino primeiro
    treino_data = {
        "nome": "Treino B",
        "descricao": "Corrida leve 30 min",
        "atleta_id": test_atleta.id
    }
    client.post("/treinos/", json=treino_data)
    
    response = client.get("/treinos/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Treino B"

def test_criar_treino_com_ia_atleta_inexistente(client):
    payload = {
        "atleta_id": 999,
        "foco_treino": "Costas"
    }
    headers = {"x-ai-provider": "openai"}
    response = client.post("/treinos/gerar-com-ia/", json=payload, headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Atleta com ID 999 não cadastrado."

def test_criar_treino_com_ia_sem_provider_header(client, test_atleta):
    payload = {
        "atleta_id": test_atleta.id,
        "foco_treino": "Costas"
    }
    # Sem passar o header x-ai-provider
    response = client.post("/treinos/gerar-com-ia/", json=payload)
    assert response.status_code == 422  # Cabeçalho obrigatório faltando

@patch("app.routers.treinos.gerar_treino_com_ia")
def test_criar_treino_com_ia_sucesso(mock_gerar, client, test_atleta):
    mock_gerar.return_value = "Treino IA Mock: 4x12 Puxada na Frente"
    
    payload = {
        "atleta_id": test_atleta.id,
        "foco_treino": "Costas"
    }
    headers = {"x-ai-provider": "gemini"}
    response = client.post("/treinos/gerar-com-ia/", json=payload, headers=headers)
    
    assert response.status_code == 201
    data = response.json()
    assert data["atleta_id"] == test_atleta.id
    assert "GEMINI" in data["nome"]
    assert "Costas" in data["nome"]
    assert data["descricao"] == "Treino IA Mock: 4x12 Puxada na Frente"
    mock_gerar.assert_called_once()

@patch("app.routers.treinos.gerar_treino_com_ia")
def test_criar_treino_com_ia_erro_validacao_provedor(mock_gerar, client, test_atleta):
    # Provedor não suportado levanta ValueError
    mock_gerar.side_effect = ValueError("Provedor 'invalid' não é suportado.")
    
    payload = {
        "atleta_id": test_atleta.id,
        "foco_treino": "Bíceps"
    }
    headers = {"x-ai-provider": "invalid"}
    response = client.post("/treinos/gerar-com-ia/", json=payload, headers=headers)
    
    assert response.status_code == 400
    assert "não é suportado" in response.json()["detail"]

@patch("app.routers.treinos.gerar_treino_com_ia")
def test_criar_treino_com_ia_erro_generico(mock_gerar, client, test_atleta):
    # Erro de rede ou indisponibilidade na API de IA
    mock_gerar.side_effect = RuntimeError("API rate limit exceeded.")
    
    payload = {
        "atleta_id": test_atleta.id,
        "foco_treino": "Bíceps"
    }
    headers = {"x-ai-provider": "openai"}
    response = client.post("/treinos/gerar-com-ia/", json=payload, headers=headers)
    
    assert response.status_code == 500
    assert "Falha na comunicação com o serviço de IA" in response.json()["detail"]
