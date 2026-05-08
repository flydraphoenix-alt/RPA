from setuptools import setup, find_packages

setup(
    name="rpa-flow-automation",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
    install_requires=[
        "playwright>=1.40",
        "openpyxl>=3.1",
        "PyYAML>=6.0",
        "Pillow>=10.0",
    ],
    extras_require={
        "gui": ["PyQt5>=5.15"],
        "dev": ["pytest>=7.4", "pytest-asyncio>=0.21"],
    },
)