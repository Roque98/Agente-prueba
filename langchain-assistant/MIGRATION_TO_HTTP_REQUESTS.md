# Migración a HTTP Requests Directo (curl equivalente)

## 📋 Resumen Final

El archivo `app/chains/qa_chain.py` ha sido **completamente refactorizado** para usar **llamadas HTTP directas** (equivalentes a curl) en lugar de cualquier librería de OpenAI o LangChain.

## 🔄 Evolución Completa del Código

### 1️⃣ **Original (LangChain)**
```python
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

self.llm = ChatOpenAI(...)
response = self.qa_chain.invoke({...})
```

### 2️⃣ **Versión Intermedia (OpenAI Client)**  
```python
import openai

self.client = openai.OpenAI(...)
response = self.client.chat.completions.create(...)
```

### 3️⃣ **Versión Final (HTTP Requests - curl equivalente)** ✅
```python
import requests

response = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json=payload,
    timeout=30
)
```

## 🌐 Implementación HTTP Directa

### **Configuración**
```python
class QAChain:
    def __init__(self):
        self.api_key = settings.openai_api_key
        self.api_url = "https://api.openai.com/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
```

### **Método Principal de Request**
```python
def _make_openai_request(self, messages, temperature=None, max_tokens=1000):
    payload = {
        "model": self.model,
        "messages": messages,
        "temperature": temperature or self.temperature,
        "max_tokens": max_tokens
    }
    
    response = requests.post(
        self.api_url,
        headers=self.headers,
        json=payload,
        timeout=30
    )
    
    if response.status_code != 200:
        raise Exception(f"HTTP Error {response.status_code}: {response.text}")
    
    return response.json()
```

### **Manejo de Respuestas**
```python
def answer_question(self, question, context=""):
    messages = self._create_messages(QA_CHAIN_TEMPLATE, question=question, context=context)
    response_data = self._make_openai_request(messages)
    
    answer = response_data["choices"][0]["message"]["content"].strip()
    usage = response_data.get("usage", {})
    
    return {
        "response": answer,
        "success": True,
        "tokens_used": usage.get("total_tokens", 0),
        "prompt_tokens": usage.get("prompt_tokens", 0),
        "completion_tokens": usage.get("completion_tokens", 0)
    }
```

## 🔧 Equivalentes curl

### **Para Responder Preguntas**
```bash
curl -X POST https://api.openai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-YOUR_API_KEY" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "system", "content": "You are a helpful AI assistant."},
      {"role": "user", "content": "What is the capital of France?"}
    ],
    "temperature": 0.7,
    "max_tokens": 1000
  }'
```

### **Para Routing**
```bash
curl -X POST https://api.openai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-YOUR_API_KEY" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "system", "content": "You are a helpful AI assistant."},
      {"role": "user", "content": "How many customers do we have?"}
    ],
    "temperature": 0.1,
    "max_tokens": 50
  }'
```

## 🚀 Ventajas de HTTP Directo

### **1. Control Total**
- ✅ Control completo sobre headers HTTP
- ✅ Configuración personalizada de timeouts
- ✅ Manejo directo de códigos de estado
- ✅ Parámetros de request personalizables

### **2. Debugging Superior**
- ✅ Herramientas estándar: curl, Postman, Wireshark
- ✅ Logs HTTP detallados
- ✅ Stack traces claros
- ✅ Request/response completo visible

### **3. Minimal Dependencies**
- ✅ Solo requiere `requests` (estándar Python)
- ✅ No dependencias de OpenAI específicas
- ✅ No dependencias de LangChain para QA
- ✅ Menor superficie de ataque de seguridad

### **4. Transparencia Total**
- ✅ Cada llamada HTTP es visible
- ✅ Payload JSON completamente controlado
- ✅ Respuesta JSON accesible directamente
- ✅ Métricas HTTP nativas

### **5. Monitoreo Avanzado**
- ✅ Métricas HTTP estándar
- ✅ Timing preciso de requests
- ✅ Análisis de performance HTTP
- ✅ Monitoring de red tradicional

## 📊 Comparación de Enfoques

| Característica | LangChain | OpenAI Client | HTTP Requests |
|----------------|-----------|---------------|---------------|
| **Control** | Bajo | Medio | **Alto** |
| **Debugging** | Complejo | Medio | **Fácil** |
| **Dependencies** | Muchas | Una | **Mínima** |
| **Transparencia** | Baja | Media | **Total** |
| **Flexibilidad** | Limitada | Media | **Máxima** |
| **Monitoring** | Limitado | Medio | **Completo** |
| **Performance** | Overhead | Medio | **Directo** |
| **Herramientas** | Específicas | OpenAI | **Estándar HTTP** |

## 🔍 Características Técnicas

### **Error Handling Robusto**
```python
try:
    response = requests.post(...)
    
    if response.status_code != 200:
        raise Exception(f"HTTP Error {response.status_code}")
    
    data = response.json()
    
    if "error" in data:
        raise Exception(f"API Error: {data['error']['message']}")

except requests.exceptions.Timeout:
    raise Exception("Request timeout")
except requests.exceptions.ConnectionError:
    raise Exception("Connection error")
except json.JSONDecodeError:
    raise Exception("Invalid JSON response")
```

### **Logging Detallado**
```python
logger.debug(f"HTTP Request: {json.dumps(payload, indent=2)}")
logger.debug(f"HTTP Status: {response.status_code}")
logger.info(f"Tokens used: {tokens_used}")
```

### **Configuración Flexible**
```python
# Diferentes configuraciones para diferentes usos
qa_config = {"temperature": 0.7, "max_tokens": 1000}
routing_config = {"temperature": 0.1, "max_tokens": 50}
```

## 🧪 Testing y Verificación

### **Script de Pruebas**
```bash
python test_http_simple.py
```

### **Verificación Manual con curl**
```bash
# Copiar comandos del script de pruebas
curl -X POST https://api.openai.com/v1/chat/completions ...
```

### **Herramientas de Debug**
- **Postman**: Para testing interactivo
- **curl**: Para testing de línea de comandos  
- **Wireshark**: Para análisis de red
- **HTTP debuggers**: Cualquier herramienta estándar

## 📦 Dependencias Finales

### **Agregadas**
```
requests>=2.25.0
```

### **Removidas** 
```
openai>=1.0.0  # Ya no necesaria
```

### **Mantenidas**
```
# Solo para SQL chain y otras funcionalidades
langchain>=0.3.7,<0.4.0
langchain-community>=0.3.7,<0.4.0
```

## ✅ Compatibilidad

### **Interfaz Externa Mantenida**
- ✅ `answer_question(question, context)` - Sin cambios
- ✅ `route_question(question, context)` - Sin cambios  
- ✅ Formato de respuesta idéntico
- ✅ **100% backward compatible**

### **Mejoras Añadidas**
- ✅ `prompt_tokens` y `completion_tokens` separados
- ✅ Mejor logging de debugging
- ✅ Timeout configurables
- ✅ Error messages más específicos

## 🎯 Resultado Final

El **QAChain** ahora es:

1. **🌐 HTTP Nativo**: Llamadas directas equivalentes a curl
2. **🔧 Altamente Configurable**: Control total sobre requests
3. **🐛 Fácil de Debuggear**: Herramientas HTTP estándar
4. **⚡ Performante**: Sin overhead de librerías
5. **📊 Observable**: Métricas HTTP completas
6. **🛡️ Seguro**: Menos dependencias externas
7. **🔄 Compatible**: Interfaz externa idéntica

### **Migración Exitosa Completa**
```
LangChain → OpenAI Client → HTTP Requests (curl equivalent)
```

**La implementación es equivalente a usar curl directamente pero desde Python con manejo robusto de errores y logging avanzado.**