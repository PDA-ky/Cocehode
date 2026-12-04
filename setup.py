from setuptools import setup, find_packages

setup(
    name="cocehode",
    version="1.0.1",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "cocehode=cocehode.cli:main",
        ],
    },
    python_requires=">=3.8",
)
