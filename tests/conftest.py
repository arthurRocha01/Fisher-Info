"""Configuration file for pytest."""

import asyncio
import os
from typing import Generator

import pytest
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def test_settings():
    """Test settings for the application."""
    return {
        "redis_host": os.getenv("REDIS_HOST", "127.0.0.1"),
        "redis_port": int(os.getenv("REDIS_PORT", 6379)),
        "qdrant_host": os.getenv("QDRANT_HOST", "127.0.0.1"),
        "qdrant_port": int(os.getenv("QDRANT_PORT", 6333)),
        "openai_api_key": os.getenv("OPENAI_API_KEY", "test-key"),
        "test_mode": True,
    }


@pytest.fixture(scope="function")
def mock_openai_api_key(monkeypatch):
    """Mock OpenAI API key for tests."""
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")


@pytest.fixture(scope="function")
def temp_test_dir(tmp_path):
    """Create a temporary directory for test files."""
    return tmp_path


@pytest.fixture(scope="function")
def sample_text():
    """Sample text for testing chunking."""
    return """
    Este é um texto de exemplo para testar o algoritmo de chunking.
    O texto contém várias sentenças para garantir que o chunking funcione corretamente.
    Cada chunk deve ter um tamanho apropriado e overlap configurável.
    O sistema deve dividir o texto em partes menores para processamento.
    A estratégia Parent-Child requer dois níveis de chunking.
    Primeiro criamos Parent Chunks maiores para contexto completo.
    Depois dividimos cada Parent Chunk em Child Chunks menores para busca precisa.
    Esta abordagem melhora a precisão da recuperação de informação.
    """


def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "unit: mark test as unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection based on markers."""
    skip_slow = pytest.mark.skip(reason="slow test - run with -m 'not slow'")
    skip_integration = pytest.mark.skip(reason="integration test - run with -m integration")
    
    for item in items:
        if "slow" in item.keywords and config.getoption("--runslow") is False:
            item.add_marker(skip_slow)
        if "integration" in item.keywords and config.getoption("--runintegration") is False:
            item.add_marker(skip_integration)


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--runslow",
        action="store_true",
        default=False,
        help="run slow tests"
    )
    parser.addoption(
        "--runintegration",
        action="store_true",
        default=False,
        help="run integration tests"
    )