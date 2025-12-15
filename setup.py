"""Setup script for CoCounsel package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="cocounsel",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered legal research agent with quality control",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/cocounsel-langsmith",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Legal Industry",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=8.3.4",
            "pytest-asyncio>=0.25.2",
            "pytest-cov>=6.0.0",
            "black>=24.10.0",
            "ruff>=0.8.5",
            "mypy>=1.14.0",
        ],
        "docs": [
            "mkdocs>=1.6.1",
            "mkdocs-material>=9.5.51",
        ],
    },
    entry_points={
        "console_scripts": [
            "cocounsel=cocounsel.cli:main",
        ],
    },
)
