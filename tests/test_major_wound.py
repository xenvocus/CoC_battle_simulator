"""
测试重伤倒地机制
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon


def test_major_wound_prone():
    """测试重伤导致倒地"""
    print("=== 测试重伤倒地机制 ===\n")
    
    # 创建一个测试单位
    unit = Unit(
        name="测试者",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 60},
        weapon=Weapon("棍棒", "melee", "1d6+DB")
    )
    
    print(f"单位: {unit.name}")
    print(f"  最大HP: {unit.max_hp}")
    print(f"  当前HP: {unit.hp}")
    print(f"  重伤阈值: {unit.max_hp / 2}")
    print(f"  倒地状态: {unit.is_prone}")
    print()
    
    # 场景1: 受到轻微伤害（不重伤）
    print("场景1: 受到3点伤害（不重伤）")
    unit.take_damage(3)
    print(f"  当前HP: {unit.hp}")
    print(f"  是否重伤: {unit.is_wounded}")
    print(f"  是否倒地: {unit.is_prone}")
    print()
    
    # 场景2: 受到重伤伤害
    print("场景2: 受到7点伤害（重伤，>= HP/2）")
    unit.take_damage(7)
    print(f"  当前HP: {unit.hp}")
    print(f"  是否重伤: {unit.is_wounded}")
    print(f"  是否倒地: {unit.is_prone}")
    print(f"  是否昏迷: {unit.is_unconscious}")
    print()
    
    # 场景3: 创建新单位测试从健康到重伤
    print("场景3: 新单位直接受到重伤")
    unit2 = Unit(
        name="新单位",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"fighting": 50},
        weapon=Weapon("拳头", "melee", "1d3+DB")
    )
    
    print(f"单位: {unit2.name}")
    print(f"  最大HP: {unit2.max_hp}, 重伤阈值: {unit2.max_hp / 2}")
    print(f"  受到6点伤害（>= 5，应该重伤+倒地）")
    unit2.take_damage(6)
    print(f"  当前HP: {unit2.hp}")
    print(f"  是否重伤: {unit2.is_wounded}")
    print(f"  是否倒地: {unit2.is_prone}")
    print(f"  是否昏迷: {unit2.is_unconscious}")
    print()
    
    print("[OK] 重伤倒地测试完成\n")


if __name__ == "__main__":
    test_major_wound_prone()
