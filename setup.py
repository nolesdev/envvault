from setuptools import setup, find_packages

setup(
    name="envvault",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "cryptography",
        "flask"
    ],
    entry_points={
        "console_scripts": [
            "envvault=envvault.cli:main"
        ]
    }
)
