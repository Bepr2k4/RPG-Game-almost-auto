import random

def clamp(v, a, b):
    return max(a, min(b, v))

def roll_chance(p):
    """Trả về True với xác suất p"""
    return random.random() < p
