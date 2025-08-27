# LangChain 0.3 Basic Example

Un proyecto independiente que demuestra el uso básico de **LangChain 0.3** con **ChatGPT** de OpenAI. Este ejemplo incluye implementaciones simples y avanzadas usando las mejores prácticas de LangChain 0.3.

## 🚀 Características

- ✅ **LangChain 0.3** - Usa la versión más reciente con patrones modernos
- 🤖 **ChatGPT Integration** - Integración completa con OpenAI ChatGPT
- 💬 **Chat Conversacional** - Mantiene historial de conversación
- 📋 **Salidas Estructuradas** - Ejemplos usando Pydantic models  
- 🔗 **Cadenas Multi-paso** - Procesamiento en múltiples etapas
- 🛤️ **Lógica Condicional** - Enrutamiento basado en tipo de entrada
- ⚡ **Procesamiento Paralelo** - Múltiples análisis simultáneos
- 🔧 **Configuración Flexible** - Configuración via variables de entorno

## 📁 Estructura del Proyecto

```
langchain-basic-example/
├── src/
│   ├── basic_chat.py          # Implementación básica de chatbot
│   ├── advanced_examples.py    # Ejemplos avanzados de LangChain
│   ├── interactive_chat.py     # Interfaz de chat interactiva
│   └── config.py              # Configuración del proyecto
├── requirements.txt           # Dependencias
├── .env.example              # Plantilla de variables de entorno
└── README.md                 # Este archivo
```

## ⚙️ Instalación

### 1. Clonar o crear el proyecto

```bash
# Si ya tienes el proyecto, navega al directorio
cd langchain-basic-example

# O crea el directorio
mkdir langchain-basic-example
cd langchain-basic-example
```

### 2. Crear entorno virtual

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar el archivo de ejemplo
copy .env.example .env
# Linux/Mac: cp .env.example .env

# Editar .env con tu API key de OpenAI
notepad .env
# Linux/Mac: nano .env
```

Actualizar `.env`:
```env
OPENAI_API_KEY=sk-tu-api-key-aqui
OPENAI_MODEL=gpt-4o-mini
TEMPERATURE=0.7
```

## 🎯 Uso

### Ejemplo Básico

```bash
cd src
python basic_chat.py
```

Este script ejecutará:
- Un ejemplo de pregunta simple
- Un chatbot conversacional con memoria
- Mostrar resumen de la conversación

### Ejemplos Avanzados

```bash
cd src
python advanced_examples.py
```

Ejecutará ejemplos de:
- Salidas estructuradas con Pydantic
- Cadenas multi-paso 
- Lógica condicional
- Procesamiento paralelo

### Chat Interactivo

```bash
cd src
python interactive_chat.py
```

Iniciará un chat interactivo con comandos:
- `/help` - Mostrar ayuda
- `/reset` - Reiniciar conversación
- `/summary` - Mostrar resumen
- `/examples` - Ejecutar ejemplos
- `/quit` - Salir

## 📚 Ejemplos de Código

### 1. Chat Básico con LangChain 0.3

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

# Inicializar componentes
llm = ChatOpenAI(model="gpt-4o-mini")
parser = StrOutputParser()
prompt = ChatPromptTemplate.from_template("Responde: {question}")

# Crear cadena usando sintaxis moderna
chain = prompt | llm | parser

# Ejecutar
response = chain.invoke({"question": "¿Qué es Python?"})
print(response)
```

### 2. Chat con Historial

```python
from langchain_core.prompts import MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", "Eres un asistente útil"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}")
])

chain = prompt | llm | parser

# Mantener historial de mensajes
history = []
response = chain.invoke({"input": "Hola", "history": history})
```

### 3. Salidas Estructuradas

```python
from pydantic import BaseModel
from langchain_core.output_parsers import PydanticOutputParser

class Respuesta(BaseModel):
    categoria: str
    confianza: float
    respuesta: str

parser = PydanticOutputParser(pydantic_object=Respuesta)
prompt = ChatPromptTemplate.from_template(
    "Analiza: {input}\n{format_instructions}"
)

chain = prompt | llm | parser
result = chain.invoke({
    "input": "Me gusta programar",
    "format_instructions": parser.get_format_instructions()
})
```

## 🔧 Configuración

### Variables de Entorno

| Variable | Descripción | Valor por Defecto |
|----------|-------------|-------------------|
| `OPENAI_API_KEY` | Tu API key de OpenAI | *(requerido)* |
| `OPENAI_MODEL` | Modelo a usar | `gpt-4o-mini` |
| `TEMPERATURE` | Temperatura del modelo | `0.7` |

### Modelos Soportados

- `gpt-4o-mini` (recomendado)
- `gpt-4o`
- `gpt-4-turbo`
- `gpt-3.5-turbo`

## 🛠️ Desarrollo

### Agregar Nuevas Funcionalidades

1. **Nuevos Prompts**: Agregar en `advanced_examples.py`
2. **Nuevas Cadenas**: Crear métodos en las clases existentes
3. **Nuevas Configuraciones**: Agregar en `config.py`

### Estructura de una Cadena LangChain 0.3

```python
# Patrón básico
prompt = ChatPromptTemplate.from_template("template")
chain = prompt | llm | parser
result = chain.invoke({"variable": "value"})

# Patrón con múltiples pasos
chain1 = prompt1 | llm | parser
chain2 = prompt2 | llm | parser
final_result = chain2.invoke({"input": chain1.invoke(data)})
```

## 🔍 Resolución de Problemas

### Errores Comunes

1. **API Key Error**
   ```
   Error: OPENAI_API_KEY environment variable is required
   ```
   **Solución**: Verificar que `.env` contenga tu API key válida

2. **Import Error**
   ```
   ModuleNotFoundError: No module named 'langchain_openai'
   ```
   **Solución**: Instalar dependencias con `pip install -r requirements.txt`

3. **Model Error**
   ```
   'ChatOpenAI' object has no attribute 'model'
   ```
   **Solución**: En LangChain 0.3 usar `model_name` en lugar de `model`

### Verificación de Instalación

```bash
cd src
python -c "from basic_chat import BasicChatBot; print('✅ Instalación correcta')"
```

## 📖 Recursos Adicionales

- [Documentación de LangChain 0.3](https://python.langchain.com/docs/get_started/introduction)
- [API Reference de OpenAI](https://platform.openai.com/docs/api-reference)
- [Guía de Migración a LangChain 0.3](https://python.langchain.com/docs/versions/migrating_chains/)

## 🤝 Contribuir

1. Fork el proyecto
2. Crear una rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit los cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear un Pull Request

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la [Licencia MIT](LICENSE).

## ✨ Características de LangChain 0.3 Demostradas

- ✅ **Sintaxis de Pipeline**: Uso del operador `|` para cadenas
- ✅ **ChatPromptTemplate**: Prompts modernos con mensajes estructurados
- ✅ **StrOutputParser**: Parsers de salida simplificados
- ✅ **MessagesPlaceholder**: Manejo de historial de conversación
- ✅ **PydanticOutputParser**: Salidas estructuradas con validación
- ✅ **RunnablePassthrough**: Composición avanzada de cadenas
- ✅ **Invoke Pattern**: Método `.invoke()` en lugar de `.run()`

---

🎉 **¡Listo!** Ahora tienes una implementación completa de LangChain 0.3 con ChatGPT.