from setuptools import setup, find_packages

setup(
    name="whatsnews",
    version="1.0.0",
    description="Auto-generate Zoho Billing What's New timeline entries from Zoho Connect",
    author="prashandinij1405",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "anthropic>=0.25.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "whatsnews=whatsnews.cli:main",
        ],
    },
)
