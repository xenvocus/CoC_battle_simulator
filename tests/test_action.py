"""
测试行动轮系统
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from battle import Action, ActionType
from strategy import PlayerStrategy, EnemyStrategy


def test_action_priority():
    """测试行动优先级"""
    print("=== 测试行动优先级 ===\n")
    
    # 创建两个单位
    attacker = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 70},
        weapon=Weapon("长剑", "melee", "1d8+DB", impale=True),
        strategy=PlayerStrategy()
    )
    
    defender = Unit(
        name="盗贼",
        attributes=Attributes(STR=55, CON=50, SIZ=60, DEX=70),
        hp=10,
        max_hp=10,
        skills={"dodge": 35},
        weapon=Weapon("匕首", "melee", "1d4+DB", impale=True),
        strategy=PlayerStrategy()
    )
    
    # 场景1: 正常攻击
    print("场景1: 正常状态，执行攻击")
    action = Action(attacker)
    result = action.execute(target=defender)
    print(f"  行动类型: {result.action_type.value}")
    print(f"  成功: {result.success}")
    print(f"  描述: {result.description.split(chr(10))[0]}")  # 只显示第一行
    print()
    
    # 场景2: 倒地后起身
    print("场景2: 倒地状态，优先起身")
    attacker.is_prone = True
    action = Action(attacker)
    result = action.execute(target=defender)
    print(f"  行动类型: {result.action_type.value}")
    print(f"  成功: {result.success}")
    print(f"  描述: {result.description}")
    print()
    
    # 场景3: 枪械装填（如果武器支持）
    print("场景3: 枪械弹药耗尽，装填弹药")
    gunner = Unit(
        name="枪手",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
        hp=12,
        max_hp=12,
        skills={"firearms": 75},
        weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
        strategy=PlayerStrategy()
    )
    
    # 模拟弹药耗尽
    if hasattr(gunner.weapon, 'current_ammo'):
        gunner.weapon.current_ammo = 0
        action = Action(gunner)
        result = action.execute(target=defender)
        print(f"  行动类型: {result.action_type.value}")
        print(f"  成功: {result.success}")
        print(f"  描述: {result.description}")
    else:
        print("  (武器不支持装填)")
    print()
    
    print("[OK] 行动优先级测试完成\n")


def test_action_result():
    """测试行动结果结构"""
    print("=== 测试行动结果结构 ===\n")
    
    attacker = Unit(
        name="测试者",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 60},
        weapon=Weapon("棍棒", "melee", "1d6+DB"),
        strategy=PlayerStrategy()
    )
    
    defender = Unit(
        name="目标",
        attributes=Attributes(STR=55, CON=55, SIZ=55, DEX=55),
        hp=11,
        max_hp=11,
        skills={"dodge": 30},
        weapon=Weapon("拳头", "melee", "1d3+DB"),
        strategy=PlayerStrategy()
    )
    
    action = Action(attacker)
    result = action.execute(target=defender)
    
    print("ActionResult结构:")
    print(f"  actor_name: {result.actor_name}")
    print(f"  action_type: {result.action_type.value}")
    print(f"  success: {result.success}")
    print(f"  attack_result: {result.attack_result is not None}")
    if result.attack_result:
        print(f"    - outcome: {result.attack_result.outcome.value}")
        print(f"    - final_damage: {result.attack_result.final_damage}")
    
    print("\n[OK] 行动结果结构测试通过\n")


if __name__ == "__main__":
    test_action_priority()
    test_action_result()
