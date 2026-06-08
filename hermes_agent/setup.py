from setuptools import setup, find_packages

setup(
    name="hermes-agent",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.54.0",
        "rich>=13.7.0",
        "typer>=0.12.0",
        "prompt_toolkit>=3.0.0",
        "httpx>=0.27.0",
    ],
    entry_points={
        "console_scripts": [
            "hermes=hermes_agent.cli:main",
        ],
    },
    python_requires=">=3.10",
)
