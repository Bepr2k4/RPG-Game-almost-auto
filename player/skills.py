"""
Module này định nghĩa cấu trúc dữ liệu cho các kỹ năng (Skill)
và các Enum liên quan để tăng tính nhất quán và giảm lỗi.
"""
from typing import TypedDict, Optional, Literal, List, Dict, Any
from enum import Enum

class SkillType(str, Enum):
    ATTACK = "attack"
    MAGIC = "magic"
    DEBUFF = "debuff"
    BUFF = "buff"
    HEAL = "heal"
    COUNTER = "counter"
    SUMMON = "summon"
    COMMAND = "command"
    PASSIVE = "passive"
    ULTIMATE = "ultimate"
    REVIVE_SUMMON = "revive_summon"

class ActionType(str, Enum):
    QUICK = "quick"
    NORMAL = "normal"

class ElementType(str, Enum):
    ARCANE = "arcane"
    HOLY = "holy"
    FIRE = "fire"
    ELECTRIC = "electric"
    WIND = "wind"
    ICE = "ice"
    FROZEN = "frozen"
    CHAOS = "chaos"
    VOID = "void"

class Skill(TypedDict):
    """
    Định nghĩa cấu trúc dữ liệu cho một kỹ năng, đồng bộ với data/skills.py.
    Sử dụng TypedDict để có gợi ý code và kiểm tra kiểu tốt hơn.
    """
    name: str
    type: str # Hoặc SkillType sau khi refactor toàn bộ
    desc: str
    power: Optional[float]
    cost: Optional[int]
    cooldown: Optional[int]
    element: Optional[str] # Hoặc ElementType
    # Và các trường tùy chọn khác
    # ...