"""Testes de estrutura do projeto Fisher Info."""

import os
import sys
from pathlib import Path


def test_project_structure_exists():
    """Testa se a estrutura básica do projeto existe."""
    project_root = Path(__file__).parent.parent
    
    # Diretórios obrigatórios
    required_dirs = [
        project_root / "fisher_info",
        project_root / "fisher_info" / "app",
        project_root / "fisher_info" / "app" / "api",
        project_root / "fisher_info" / "app" / "api" / "routers",
        project_root / "fisher_info" / "app" / "core",
        project_root / "fisher_info" / "app" / "db",
        project_root / "fisher_info" / "app" / "models",
        project_root / "fisher_info" / "app" / "services",
        project_root / "fisher_info" / "app" / "utils",
        project_root / "tests",
        project_root / "tests" / "unit",
        project_root / "tests" / "integration",
    ]
    
    for dir_path in required_dirs:
        assert dir_path.exists(), f"Diretório não encontrado: {dir_path}"
        assert dir_path.is_dir(), f"Não é um diretório: {dir_path}"


def test_init_files_exist():
    """Testa se todos os __init__.py existem."""
    project_root = Path(__file__).parent.parent
    
    # Encontra todos os diretórios Python
    python_dirs = []
    for root, dirs, files in os.walk(project_root / "fisher_info"):
        if "__pycache__" not in root:
            python_dirs.append(Path(root))
    
    for dir_path in python_dirs:
        init_file = dir_path / "__init__.py"
        assert init_file.exists(), f"__init__.py não encontrado em: {dir_path}"


def test_required_files_exist():
    """Testa se arquivos de configuração obrigatórios existem."""
    project_root = Path(__file__).parent.parent
    
    required_files = [
        project_root / "pyproject.toml",
        project_root / "README.md",
        project_root / ".env.example",
        project_root / "Makefile",
        project_root / "PLANO_IMPLEMENTACAO_TDD.md",
    ]
    
    for file_path in required_files:
        assert file_path.exists(), f"Arquivo não encontrado: {file_path}"
        assert file_path.is_file(), f"Não é um arquivo: {file_path}"


def test_python_version():
    """Testa se a versão do Python é compatível."""
    version = sys.version_info
    assert version.major == 3, "Python 3 é obrigatório"
    assert version.minor >= 10, "Python 3.10 ou superior é obrigatório"


def test_imports_work():
    """Testa se imports básicos funcionam."""
    # Testa imports de dependências principais
    try:
        import fastapi
        import pydantic
        import redis
        import qdrant_client
        import openai
        import unstructured
        import pytest
    except ImportError as e:
        pytest.fail(f"Falha ao importar dependência: {e}")
    
    # Testa se o módulo do projeto pode ser importado
    try:
        # Adiciona o diretório do projeto ao path
        project_root = Path(__file__).parent.parent
        sys.path.insert(0, str(project_root))
        
        # Tenta importar o módulo principal
        import fisher_info
        import fisher_info.app
    except ImportError as e:
        pytest.fail(f"Falha ao importar módulo do projeto: {e}")
    finally:
        # Remove do path para não afetar outros testes
        if str(project_root) in sys.path:
            sys.path.remove(str(project_root))


if __name__ == "__main__":
    # Execução direta para debugging
    import pytest
    pytest.main([__file__, "-v"])