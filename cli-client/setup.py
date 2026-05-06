from setuptools import setup, find_packages
setup(
    name="vaultix",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "requests",
        "rich",
    ],
    entry_points={
        "console_scripts": [
            "vaultix=cli.main:cli",
        ],
    },
)