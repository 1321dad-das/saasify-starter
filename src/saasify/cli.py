"""CLI for Saasify — project scaffolding and management."""

import sys
from pathlib import Path
import click
from rich.console import Console
from rich.panel import Panel

console = Console()
TEMPLATE_DIR = Path(__file__).parent / "templates"


@click.group()
def main():
    """Saasify — Launch your SaaS in days, not months."""
    pass


@main.command()
@click.argument("project_name")
@click.option("--with-payments/--no-payments", default=True, help="Include Stripe payments")
@click.option("--with-ai/--no-ai", default=False, help="Include AI integration")
@click.option("--with-docker/--no-docker", default=True, help="Include Docker setup")
def new(project_name, with_payments, with_ai, with_docker):
    """Scaffold a new SaaS project."""
    target = Path.cwd() / project_name

    if target.exists():
        console.print(f"[red]Directory '{project_name}' already exists[/red]")
        sys.exit(1)

    console.print(Panel.fit(f"[bold green]Creating {project_name}...[/bold green]"))

    target.mkdir(parents=True)
    _write_project(target, project_name, with_payments, with_ai, with_docker)

    console.print(f"\n[green]Project created at {target}[/green]")
    console.print(f"\nTo get started:")
    console.print(f"  cd {project_name}")
    console.print(f"  uv pip install -e '.[dev]'")
    console.print(f"  uvicorn app:app --reload")


def _write_project(target: Path, name: str, payments: bool, ai: bool, docker: bool):
    """Write the project skeleton."""
    pkg_name = name.replace("-", "_")
    src = target / "src" / pkg_name
    src.mkdir(parents=True)

    # __init__.py
    (src / "__init__.py").write_text(f'"""{name} - A SaaS application."""\n__version__ = "0.1.0"\n')

    # app.py
    app_code = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="''' + name + '''", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"app": "''' + name + '''", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
'''
    (src / "app.py").write_text(app_code)

    # config.py
    config_code = '''from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "''' + name + '''"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = "sqlite:///./app.db"
    secret_key: str = "change-me-in-production!"
    model_config = {"env_file": ".env", "case_sensitive": False}

settings = Settings()
'''
    (src / "config.py").write_text(config_code)

    # .env.example
    env_lines = ["DEBUG=false", "DATABASE_URL=sqlite:///./app.db", "SECRET_KEY=change-me"]
    if payments:
        env_lines.append("STRIPE_API_KEY=sk_test_...")
        env_lines.append("STRIPE_WEBHOOK_SECRET=whsec_...")
    if ai:
        env_lines.append("OPENAI_API_KEY=sk-...")
    (target / ".env.example").write_text("\n".join(env_lines) + "\n")

    # Docker
    if docker:
        dockerfile = '''FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
'''
        (target / "Dockerfile").write_text(dockerfile)

        compose = '''version: "3.8"
services:
  app:
    build: .
    ports:
      - "8000:8000"
    env_file: .env
'''
        (target / "docker-compose.yml").write_text(compose)

    # pyproject.toml
    deps = [
        '    "fastapi>=0.109.0",',
        '    "uvicorn[standard]>=0.25.0",',
        '    "pydantic>=2.5",',
        '    "pydantic-settings>=2.1",',
        '    "sqlalchemy>=2.0",',
    ]
    if payments:
        deps.extend([
            '    "python-jose[cryptography]>=3.3",',
            '    "passlib[bcrypt]>=1.7",',
        ])

    pyproject = f'''[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.9"
dependencies = [
{chr(10).join(deps)}
]
'''
    (target / "pyproject.toml").write_text(pyproject)

    # README.md
    readme = f'''# {name}

A SaaS application built with Saasify Starter.

## Quick Start

```bash
uv pip install -e ".[dev]"
uvicorn src.{pkg_name}.app:app --reload
```

Open http://localhost:8000/docs for API documentation.
'''
    (target / "README.md").write_text(readme)

    console.print("   Created project skeleton")
    if payments: console.print("   Stripe payments configured")
    if ai: console.print("   AI integration configured")
    if docker: console.print("   Docker setup ready")


if __name__ == "__main__":
    main()
