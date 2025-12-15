# CoCounsel Legal Research Agent

An AI-powered legal research system built with LangChain, LangSmith, and Claude that performs comprehensive legal analysis with quality control, retry logic, and generates client-ready memoranda.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-latest-green.svg)](https://python.langchain.com/)
[![Anthropic](https://img.shields.io/badge/Anthropic-Claude-orange.svg)](https://www.anthropic.com/)

## 🎯 Overview

CoCounsel automates legal research workflows by:
- Identifying legal issues from natural language queries
- Performing semantic and traditional case law searches
- Analyzing case relevance and extracting key holdings
- Synthesizing comprehensive legal analysis
- Quality control with automatic retry logic
- Generating formal legal memoranda

Inspired by Thomson Reuters' CoCounsel (featured in [Anthropic's 2026 State of AI Agents Report](https://www.anthropic.com/research/state-of-ai-agents-2026)).

## ✨ Features

- **🧠 Three-Tier Memory Architecture**
  - Session memory (current research state)
  - Working memory (agent-to-agent coordination)
  - Long-term memory (user history, patterns, expert lessons)

- **♻️ Quality Control with Retry**
  - Automatic quality scoring (0-100)
  - Up to 2 retries with targeted feedback
  - Expert review queue for low-quality results
  - Complete audit trail for compliance

- **🔍 Hybrid Search**
  - Semantic search with pgvector embeddings
  - Traditional keyword search (Westlaw/LexisNexis)
  - Intelligent ranking and deduplication

- **📝 Client-Ready Output**
  - Formal legal memoranda (IRAC format)
  - Multiple output formats (memo, brief, opinion letter)
  - Bluebook/ALWD citation styles
  - Quality metrics and confidence scores

- **📊 LangSmith Integration**
  - Full observability and tracing
  - Performance monitoring
  - Cost tracking
  - A/B testing support

## 🏗️ Architecture

```
┌─────────────────┐
│  User Query     │
└────────┬────────┘
         │
    ┌────▼────────────────────────┐
    │  Issue Spotter Agent        │
    │  (Identify legal issues)    │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Case Search (Parallel)     │
    │  • Vector Search (pgvector) │
    │  • Traditional Search       │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Case Analysis Agent        │
    │  (Score & extract holdings) │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Synthesis Agent            │
    │  (Comprehensive analysis)   │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Quality Control Agent      │
    │  (Score: 0-100)             │
    └────┬───────────────────┬────┘
         │ Fail (retry<2)    │ Pass
         │                   │
    ┌────▼────────────┐      │
    │  Prepare Retry  │      │
    │  + Feedback     │──────┘
    └─────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Memorandum Agent           │
    │  (Draft formal memo)        │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │  Save & Return Results      │
    └─────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 13+ with pgvector extension
- Anthropic API key
- LangSmith API key (optional, for monitoring)

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/cocounsel-langsmith.git
cd cocounsel-langsmith

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys and database credentials
```

### Database Setup

```bash
# Create database
createdb cocounsel_db

# Install pgvector extension
psql -d cocounsel_db -c "CREATE EXTENSION vector;"

# Run migrations
python scripts/setup_database.py
```

### Run Example

```python
from cocounsel import CoCounselAgent

# Initialize agent
agent = CoCounselAgent()

# Run research
result = agent.research(
    query="What are the remedies for material breach of contract?",
    jurisdiction="federal",
    practice_area="contract",
    user_id="user_123"
)

print(result.memorandum)
```

## 📁 Project Structure

```
cocounsel-langsmith/
├── cocounsel/
│   ├── __init__.py
│   ├── agents/
│   │   ├── issue_spotter.py      # Issue identification
│   │   ├── case_analysis.py      # Case relevance scoring
│   │   ├── synthesis.py          # Legal analysis synthesis
│   │   ├── quality_control.py    # Quality scoring
│   │   └── memorandum.py         # Memo generation
│   ├── memory/
│   │   ├── session.py            # Session memory
│   │   ├── working.py            # Working memory
│   │   └── longterm.py           # Long-term memory (DB)
│   ├── search/
│   │   ├── vector_search.py      # Semantic search
│   │   └── traditional_search.py # Keyword search
│   ├── models/
│   │   ├── schemas.py            # Pydantic models
│   │   └── database.py           # SQLAlchemy models
│   ├── utils/
│   │   ├── prompts.py            # Prompt templates
│   │   ├── parsers.py            # Output parsers
│   │   └── quality.py            # Quality metrics
│   └── orchestrator.py           # Main workflow orchestrator
├── scripts/
│   ├── setup_database.py         # Database initialization
│   ├── seed_mock_data.py         # Insert test data
│   └── generate_embeddings.py    # Create case embeddings
├── tests/
│   ├── test_agents.py
│   ├── test_memory.py
│   └── test_integration.py
├── config/
│   ├── model_config.yaml         # Model selection rules
│   └── quality_thresholds.yaml   # QC parameters
├── docs/
│   ├── SETUP.md                  # Detailed setup guide
│   ├── MODEL_SELECTION.md        # Cost optimization guide
│   ├── API.md                    # API documentation
│   └── ARCHITECTURE.md           # Architecture deep-dive
├── .env.example
├── requirements.txt
├── setup.py
├── README.md
└── LICENSE
```

## 🔧 Configuration

### Model Selection

Configure models per agent in `config/model_config.yaml`:

```yaml
models:
  issue_spotter:
    default: claude-sonnet-4-20250514
    temperature: 0.3
    max_tokens: 3000
  
  case_analysis:
    simple: claude-haiku-4-20251022      # Cost optimized
    complex: claude-sonnet-4-20250514
    temperature: 0.2
    max_tokens: 4000
  
  synthesis:
    simple: claude-sonnet-4-20250514
    complex: claude-opus-4-20250514      # High quality
    temperature: 0.3
    max_tokens: 8000
```

### Quality Thresholds

Configure in `config/quality_thresholds.yaml`:

```yaml
thresholds:
  minimum_score: 75
  citation_quality: 70
  minimum_precedents: 3
  max_retries: 2

expert_review:
  trigger_score: 60
  priority_high_threshold: 60
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=cocounsel --cov-report=html

# Run specific test
pytest tests/test_agents.py::test_issue_spotter

# Integration tests (requires DB)
pytest tests/test_integration.py
```

## 📊 Monitoring with LangSmith

```python
import os
from langsmith import Client

# Set up LangSmith
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "cocounsel-production"

# Run agent with tracing
agent = CoCounselAgent()
result = agent.research(query="...")

# View traces at: https://smith.langchain.com
```

## 💰 Cost Optimization

**Cost per query** (based on model strategy):

| Strategy | Cost/Query | Quality Score | Best For |
|----------|-----------|---------------|----------|
| Cost Optimized | $0.38 | 88-92 | High volume, standard cases |
| Balanced Hybrid | $0.76 | 90-95 | Mixed complexity |
| Premium Quality | $1.67 | 93-97 | Complex, high-stakes |

See [MODEL_SELECTION.md](docs/MODEL_SELECTION.md) for detailed cost analysis.

## 🚀 Deployment

### Docker

```bash
# Build image
docker build -t cocounsel:latest .

# Run container
docker run -d \
  --name cocounsel \
  -p 8000:8000 \
  --env-file .env \
  cocounsel:latest
```

### Docker Compose

```bash
# Start all services (API + PostgreSQL + Redis)
docker-compose up -d
```

### Kubernetes

```bash
# Apply manifests
kubectl apply -f k8s/
```

## 📖 API Documentation

### REST API

```bash
# Start API server
python -m cocounsel.api

# Health check
curl http://localhost:8000/health

# Research endpoint
curl -X POST http://localhost:8000/api/v1/research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "breach of contract remedies",
    "jurisdiction": "federal",
    "practice_area": "contract",
    "user_id": "user_123"
  }'
```

Full API documentation available at: `http://localhost:8000/docs` (FastAPI Swagger UI)

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by [Thomson Reuters CoCounsel](https://legal.thomsonreuters.com/en/products/casetext)
- Built with [LangChain](https://python.langchain.com/) and [LangSmith](https://smith.langchain.com/)
- Powered by [Anthropic Claude](https://www.anthropic.com/)
- Based on insights from [Anthropic's 2026 State of AI Agents Report](https://www.anthropic.com/research)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/cocounsel-langsmith/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/cocounsel-langsmith/discussions)
- **Email**: support@example.com

## 🗺️ Roadmap

- [ ] Multi-language support (Spanish, French)
- [ ] Integration with additional legal databases (Fastcase, Caselaw Access Project)
- [ ] Real-time collaboration features
- [ ] Advanced citation graph analysis
- [ ] Mobile application
- [ ] Voice input support

---

**Built with ❤️ for the legal community**
