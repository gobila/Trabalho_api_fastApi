import os  # <-- 1. Adicionado o import do OS
import logging
import google.generativeai as genai
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("app.services.ia")

# As funções auxiliares continuam recebendo api_key como argumento para manter o código limpo e testável
def gerar_treino_gemini(prompt: str, api_key: str) -> str:
    logger.debug("IaService.gerar_treino_gemini - Configurando e chamando a API do Gemini (gemini-1.5-flash)")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    logger.debug("IaService.gerar_treino_gemini - Gemini respondeu com sucesso.")
    return response.text

def gerar_treino_via_openai_compativel(prompt: str, api_key: str, base_url: str, model_name: str) -> str:
    logger.debug("IaService.gerar_treino_via_openai_compativel - start - Model: %s, Base URL: %s", model_name, base_url or "Padrão (OpenAI)")
    client = OpenAI(api_key=api_key, base_url=base_url)
    response = client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}]
    )
    logger.debug("IaService.gerar_treino_via_openai_compativel - success -  response: %s", response.choices[0].message.content)
    return response.choices[0].message.content

# 2. A função centralizadora NÃO recebe mais a "api_key" por parâmetro
def gerar_treino_com_ia(provider: str, prompt: str) -> str:
    provider = provider.lower()
    logger.info("IaService.gerar_treino_com_ia - start - Model '%s'", provider)
    
    if provider == "gemini":
        # 3. Busca a chave do arquivo .env e valida se ela existe
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            logger.error("IaService.gerar_treino_com_ia - error - Chave GEMINI_API_KEY não configurada")
            raise ValueError("Chave GEMINI_API_KEY não configurada no arquivo .env")
        return gerar_treino_gemini(prompt, api_key)
        
    elif provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.error("IaService.gerar_treino_com_ia - error - Chave OPENAI_API_KEY não configurada")
            raise ValueError("Chave OPENAI_API_KEY não configurada no arquivo .env")
        return gerar_treino_via_openai_compativel(
            prompt=prompt, api_key=api_key, 
            base_url=None, model_name="gpt-4o-mini"
        )
        
    elif provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            logger.error("IaService.gerar_treino_com_ia - error - Chave GROQ_API_KEY não configurada")
            raise ValueError("Chave GROQ_API_KEY não configurada no arquivo .env")
        return gerar_treino_via_openai_compativel(
            prompt=prompt, api_key=api_key, 
            base_url="https://api.groq.com/openai/v1", 
            model_name="llama-3.1-8b-instant"
        )
        
    elif provider == "qwen":
        api_key = os.getenv("QWEN_API_KEY")
        if not api_key:
            logger.error("IaService.gerar_treino_com_ia - error - Chave QWEN_API_KEY não configurada")
            raise ValueError("Chave QWEN_API_KEY não configurada no arquivo .env")
        return gerar_treino_via_openai_compativel(
            prompt=prompt, api_key=api_key, 
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", 
            model_name="qwen-plus"
        )
    else:
        logger.error("IaService.gerar_treino_com_ia - error - Provedor não suportado solicitado: %s", provider)
        raise ValueError(f"Provedor '{provider}' não é suportado.")
