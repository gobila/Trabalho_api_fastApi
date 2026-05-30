def test_logging_middleware_injects_request_id(client):
    response = client.get("/atletas/")
    assert response.status_code == 200
    
    # Verifica se o header X-Request-ID está presente na resposta
    assert "X-Request-ID" in response.headers
    request_id = response.headers["X-Request-ID"]
    
    # O request ID deve ser uma string UUID válida (composta por 36 caracteres)
    assert len(request_id) == 36
    
def test_logging_middleware_custom_request_id(client):
    custom_id = "test-custom-request-id-12345"
    response = client.get("/atletas/", headers={"X-Request-ID": custom_id})
    assert response.status_code == 200
    
    # Verifica se o middleware respeitou o X-Request-ID enviado pelo cliente
    assert response.headers["X-Request-ID"] == custom_id
