"""Load the 12 synthetic incidents into memory:  python -m scripts.seed"""
from app import agent

print(f"Retained {agent.seed()} incidents into {agent.memory.name}")
