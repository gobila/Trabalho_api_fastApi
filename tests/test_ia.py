import pytest
import os
from unittest.mock import patch, MagicMock
from app.services.ia import (
    gerar_treino_com_ia,
    gerar_treino_gemini,
    gerar_treino_via_openai_compativel
)

def test_gerar_treino_provedor_invalido():
    with pytest.raises(ValueError) as exc:
        gerar_treino_com_ia("unknown_provider", "Prompt de teste")
    assert "não é suportado" in str(exc.value)

@patch.dict(os.environ, {}, clear=True)
def test_gerar_treino_gemini_sem_chave():
    with pytest.raises(ValueError) as exc:
        gerar_treino_com_ia("gemini", "Prompt de teste")
    assert "GEMINI_API_KEY não configurada" in str(exc.value)

@patch.dict(os.environ, {}, clear=True)
def test_gerar_treino_openai_sem_chave():
    with pytest.raises(ValueError) as exc:
        gerar_treino_com_ia("openai", "Prompt de teste")
    assert "OPENAI_API_KEY não configurada" in str(exc.value)

@patch.dict(os.environ, {}, clear=True)
def test_gerar_treino_groq_sem_chave():
    with pytest.raises(ValueError) as exc:
        gerar_treino_com_ia("groq", "Prompt de teste")
    assert "GROQ_API_KEY não configurada" in str(exc.value)

@patch.dict(os.environ, {}, clear=True)
def test_gerar_treino_qwen_sem_chave():
    with pytest.raises(ValueError) as exc:
        gerar_treino_com_ia("qwen", "Prompt de teste")
    assert "QWEN_API_KEY não configurada" in str(exc.value)

@patch("app.services.ia.gerar_treino_gemini")
@patch.dict(os.environ, {"GEMINI_API_KEY": "fake_gemini_key"})
def test_gerar_treino_com_ia_gemini_sucesso(mock_gemini):
    mock_gemini.return_value = "Treino Gemini OK"
    result = gerar_treino_com_ia("gemini", "Foco: pernas")
    assert result == "Treino Gemini OK"
    mock_gemini.assert_called_once_with("Foco: pernas", "fake_gemini_key")

@patch("app.services.ia.gerar_treino_via_openai_compativel")
@patch.dict(os.environ, {"OPENAI_API_KEY": "fake_openai_key"})
def test_gerar_treino_com_ia_openai_sucesso(mock_openai):
    mock_openai.return_value = "Treino OpenAI OK"
    result = gerar_treino_com_ia("openai", "Foco: peito")
    assert result == "Treino OpenAI OK"
    mock_openai.assert_called_once_with(
        prompt="Foco: peito",
        api_key="fake_openai_key",
        base_url=None,
        model_name="gpt-4o-mini"
    )

@patch("app.services.ia.gerar_treino_via_openai_compativel")
@patch.dict(os.environ, {"GROQ_API_KEY": "fake_groq_key"})
def test_gerar_treino_com_ia_groq_sucesso(mock_groq):
    mock_groq.return_value = "Treino Groq OK"
    result = gerar_treino_com_ia("groq", "Foco: costas")
    assert result == "Treino Groq OK"
    mock_groq.assert_called_once_with(
        prompt="Foco: costas",
        api_key="fake_groq_key",
        base_url="https://api.groq.com/openai/v1",
        model_name="llama-3.1-8b-instant"
    )

@patch("app.services.ia.gerar_treino_via_openai_compativel")
@patch.dict(os.environ, {"QWEN_API_KEY": "fake_qwen_key"})
def test_gerar_treino_com_ia_qwen_sucesso(mock_qwen):
    mock_qwen.return_value = "Treino Qwen OK"
    result = gerar_treino_com_ia("qwen", "Foco: pernas")
    assert result == "Treino Qwen OK"
    mock_qwen.assert_called_once_with(
        prompt="Foco: pernas",
        api_key="fake_qwen_key",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        model_name="qwen-plus"
    )

@patch("google.generativeai.GenerativeModel")
@patch("google.generativeai.configure")
def test_gerar_treino_gemini_auxiliar(mock_configure, mock_model_class):
    mock_model = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Conteúdo Gemini"
    mock_model.generate_content.return_value = mock_response
    mock_model_class.return_value = mock_model
    
    result = gerar_treino_gemini("Prompt", "Chave")
    
    mock_configure.assert_called_once_with(api_key="Chave")
    mock_model_class.assert_called_once_with("gemini-1.5-flash")
    mock_model.generate_content.assert_called_once_with("Prompt")
    assert result == "Conteúdo Gemini"

@patch("app.services.ia.OpenAI")
def test_gerar_treino_openai_auxiliar(mock_openai_class):
    mock_client = MagicMock()
    mock_response = MagicMock()
    
    # Mock choices[0].message.content
    mock_choice = MagicMock()
    mock_choice.message.content = "Conteúdo OpenAI"
    mock_response.choices = [mock_choice]
    
    mock_client.chat.completions.create.return_value = mock_response
    mock_openai_class.return_value = mock_client
    
    result = gerar_treino_via_openai_compativel("Prompt", "Chave", "http://base", "model-name")
    
    mock_openai_class.assert_called_once_with(api_key="Chave", base_url="http://base")
    mock_client.chat.completions.create.assert_called_once_with(
        model="model-name",
        messages=[{"role": "user", "content": "Prompt"}]
    )
    assert result == "Conteúdo OpenAI"
