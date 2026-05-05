from setuptools import setup, find_packages
setup(
    name="mycli",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "requests",
        "rich",
    ],
    entry_points={
        "console_scripts": [
            "mycli=cli.main:cli",
        ],
    },
)