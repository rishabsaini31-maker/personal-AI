from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="jarvis_ai_assistant",
    version="0.1.0",
    description="A voice-activated personal assistant system",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.8",
)