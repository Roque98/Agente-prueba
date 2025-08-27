# LangChain SQL Assistant

A production-ready chat assistant built with FastAPI and LangChain that can intelligently query SQL Server databases and maintain conversation context using Redis.

## Features

- 🤖 **Intelligent Chat Assistant** - Uses OpenAI GPT-4 for natural language understanding
- 🗄️ **SQL Server Integration** - Safely queries SQL Server databases using LangChain SQL agents
- 💾 **Conversation Memory** - Maintains chat history and context using Redis
- 🔒 **Security First** - Input validation, SQL injection prevention, and query sanitization
- 🚀 **FastAPI Backend** - High-performance async API with automatic documentation
- 📊 **Health Monitoring** - Built-in health checks for database and Redis connections
- 🔄 **Context-Aware** - Remembers previous conversations and provides relevant responses

## Architecture

```
langchain-assistant/
├── app/
│   ├── api/                    # FastAPI endpoints
│   ├── core/                   # Configuration, database, Redis
│   ├── services/               # Business logic
│   ├── models/                 # Pydantic schemas
│   ├── chains/                 # LangChain components
│   └── utils/                  # Utilities and validators
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.10+
- SQL Server (Express/Developer/Standard)
- Redis Server
- OpenAI API Key

## Installation

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd langchain-assistant

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install and Configure Redis

#### Windows (WSL2 Recommended)
```bash
# Using WSL2
sudo apt update
sudo apt install redis-server
redis-server

# Or download Redis for Windows from:
# https://github.com/tporadowski/redis/releases
```

#### Linux/Mac
```bash
# Ubuntu/Debian
sudo apt install redis-server

# macOS
brew install redis
brew services start redis
```

### 3. Configure SQL Server

Ensure you have SQL Server running with:
- Mixed mode authentication enabled
- A database created for testing
- Proper ODBC driver installed

#### Install ODBC Driver (if needed)
```bash
# Windows: Download from Microsoft
# Linux:
curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
curl https://packages.microsoft.com/config/ubuntu/20.04/prod.list > /etc/apt/sources.list.d/mssql-release.list
sudo apt update
sudo ACCEPT_EULA=Y apt install msodbcsql17
```

### 4. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

Required environment variables:
```env
OPENAI_API_KEY=sk-your-openai-api-key
SQL_SERVER_HOST=localhost
SQL_SERVER_PORT=1433
SQL_SERVER_DATABASE=YourDatabase
SQL_SERVER_USERNAME=sa
SQL_SERVER_PASSWORD=YourPassword123!
SQL_SERVER_DRIVER=ODBC Driver 17 for SQL Server
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
LOG_LEVEL=INFO
MAX_CONTEXT_MESSAGES=10
```

### 5. Run the Application

```bash
# Development mode
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## API Usage

### Chat Endpoint

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "user123",
    "message": "How many customers do we have?"
  }'
```

Response:
```json
{
  "response": "Based on the database query, you have 1,247 customers in total.",
  "query_executed": "SELECT COUNT(*) as total_customers FROM Customers",
  "success": true,
  "error": null,
  "timestamp": "2024-01-15T10:30:00"
}
```

### Chat History

```bash
# Get chat history
curl "http://localhost:8000/api/chat/user123/history"

# Clear chat history
curl -X DELETE "http://localhost:8000/api/chat/user123/history"
```

### Health Check

```bash
curl "http://localhost:8000/api/health"
```

## Example Use Cases

### 1. Database Queries
```json
{
  "chat_id": "user123",
  "message": "Show me the top 5 customers by total orders"
}
```

### 2. Contextual Follow-ups
```json
{
  "chat_id": "user123", 
  "message": "What about their total revenue?"
}
```

### 3. General Questions
```json
{
  "chat_id": "user123",
  "message": "What is SQL Server?"
}
```

## Security Features

- **SQL Injection Prevention**: Validates and sanitizes all queries
- **Read-Only Operations**: Only SELECT queries are allowed
- **Input Validation**: Comprehensive validation using Pydantic
- **Query Filtering**: Blocks dangerous SQL keywords and patterns
- **Error Handling**: Secure error messages without exposing internals

## Configuration

### Logging
Set `LOG_LEVEL` in `.env`:
- `DEBUG`: Detailed logging including SQL queries
- `INFO`: Standard operational logging
- `WARNING`: Only warnings and errors
- `ERROR`: Only errors

### Context Management
- `MAX_CONTEXT_MESSAGES`: Number of previous messages to maintain (default: 10)
- Chat history TTL: 24 hours in Redis

### Database Connection
- Connection pooling with 5 connections
- 30-second timeout
- Auto-reconnection on failure

## Development

### Project Structure
```
app/
├── api/endpoints.py           # FastAPI routes
├── core/
│   ├── config.py             # Settings and configuration
│   ├── database.py           # SQL Server connection
│   └── redis_client.py       # Redis client
├── services/
│   ├── chat_service.py       # Main orchestration
│   ├── context_manager.py    # Chat history management
│   └── sql_agent.py          # SQL query processing
├── chains/
│   ├── sql_chain.py          # LangChain SQL agent
│   └── qa_chain.py           # Question-answering chain
├── models/schemas.py         # Pydantic models
└── utils/
    ├── prompts.py            # LLM prompts
    └── validators.py         # Input validation
```

### Adding New Features

1. **New Endpoints**: Add to `app/api/endpoints.py`
2. **Business Logic**: Implement in `app/services/`
3. **Data Models**: Define in `app/models/schemas.py`
4. **LangChain Components**: Add to `app/chains/`

### Testing

Create a test database and run:
```bash
# Test database connection
python -c "from app.core.database import db_manager; print(db_manager.test_connection())"

# Test Redis connection  
python -c "from app.core.redis_client import redis_client; print(redis_client.is_connected())"

# Test full chat flow
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"chat_id": "test", "message": "SELECT 1 as test"}'
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   ```bash
   # Check SQL Server is running
   sqlcmd -S localhost -U sa -P YourPassword

   # Verify ODBC driver
   odbcinst -q -d
   ```

2. **Redis Connection Failed**
   ```bash
   # Check Redis is running
   redis-cli ping

   # Start Redis if needed
   redis-server
   ```

3. **OpenAI API Errors**
   ```bash
   # Verify API key
   curl -H "Authorization: Bearer $OPENAI_API_KEY" \
        https://api.openai.com/v1/models
   ```

4. **Import Errors**
   ```bash
   # Ensure virtual environment is activated
   which python

   # Reinstall dependencies
   pip install -r requirements.txt --force-reinstall
   ```

### Logs

Check application logs for detailed error information:
```bash
# Run with debug logging
LOG_LEVEL=DEBUG python -m app.main
```

## Performance Tuning

- **Database**: Adjust connection pool size in `database.py`
- **Redis**: Configure memory limits and persistence
- **LangChain**: Tune model parameters in `chains/`
- **FastAPI**: Use uvicorn workers for production

## Production Deployment

For production deployment:

1. Use environment-specific `.env` files
2. Configure proper logging aggregation
3. Set up monitoring for health endpoints
4. Use reverse proxy (nginx/Apache)
5. Configure SSL/TLS certificates
6. Implement rate limiting
7. Set up backup strategies for Redis

## License

This project is licensed under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review application logs
3. Create an issue with detailed information