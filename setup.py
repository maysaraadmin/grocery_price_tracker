"""
Setup script for the modular Grocery Price Tracker.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    with open(requirements_file, "r", encoding="utf-8") as f:
        requirements = [
            line.strip() 
            for line in f 
            if line.strip() and not line.startswith("#")
        ]

setup(
    name="grocery-price-tracker",
    version="2.0.0",
    author="Grocery Price Tracker Team",
    author_email="contact@grocerypricetracker.com",
    description="A modular grocery price tracking application with async search and mapping capabilities",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/grocery-price-tracker/grocery-price-tracker",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial",
        "Topic :: Internet :: WWW/HTTP :: Indexing/Search",
        "Topic :: Scientific/Engineering :: Information Analysis",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.5.0",
        ],
        "api": [
            "fastapi>=0.104.0",
            "uvicorn>=0.24.0",
        ],
        "cache": [
            "redis>=4.6.0",
        ],
        "visualization": [
            "matplotlib>=3.7.0",
            "seaborn>=0.12.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "grocery-tracker=main:main",
            "gpt=main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.json", "*.md", "*.txt"],
        "config": ["*.yaml", "*.json"],
        "data": ["*.db", "*.json", "*.html"],
        "docs": ["*.md", "*.rst"],
    },
    zip_safe=False,
    keywords="grocery prices tracking comparison shopping async mapping",
    project_urls={
        "Bug Reports": "https://github.com/grocery-price-tracker/grocery-price-tracker/issues",
        "Source": "https://github.com/grocery-price-tracker/grocery-price-tracker",
        "Documentation": "https://grocery-price-tracker.readthedocs.io/",
    },
)
