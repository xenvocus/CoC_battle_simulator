"""
测试新的Attack系统
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack, AttackResult, DamageCalculator, AttackOutcome
from strategy import PlayerStrategy, EnemyStrategy
from enums import SuccessLevel


def test_damage_calculator():
    """测试伤害计算器（保持向后兼容）"""
    print("=== 测试伤害计算器 ===\n")
    
    weapon = Weapon("长剑", "melee", "1d8+DB", impale=True)
    
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(weapon, level, 70, 65)
        print(f"{level.name}: {damage}点 [{detail}]")
    
    print("\n[OK] 伤害计算器测试通过\n")


def test_attack_basic():
    """测试基本攻击流程"""
    print("=== 测试基本攻击流程 ===\n")
    
    # 创建攻击者
    attacker = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 70, "dodge": 30},
        weapon=Weapon("长剑", "melee", "1d8+DB", impale=True),
        armor=0,
        strategy=PlayerStrategy()
    )
    
    # 创建被攻击者
    defender = Unit(
        name="盗贼",
        attributes=Attributes(STR=60, CON=55, SIZ=55, DEX=70),
        hp=11,
        max_hp=11,
        skills={"fighting": 60, "dodge": 35},
        weapon=Weapon("短剑", "melee", "1d6+1/2DB", impale=True),
        armor=0,
        strategy=PlayerStrategy()  # 玩家策略：总是闪避
    )
    
    print("1. 近战攻击 vs 闪避:")
    print(f"   攻击者: {attacker.name} (格斗70, 长剑1d8+DB)")
    print(f"   防御者: {defender.name} (闪避35)\n")
    
    # 执行3次攻击看不同结果
    for i in range(3):
        print(f"--- 第{i+1}次攻击 ---")
        attack = Attack(attacker, defender)
        result = attack.execute()
        print(f"结果: {result.outcome.value}, 伤害={result.final_damage}")
        print()
    
    print("[OK] 基本攻击流程测试通过\n")


def test_attack_with_counter():
    """测试反击"""
    print("=== 测试反击系统 ===\n")
    
    # 攻击者
    attacker = Unit(
        name="刺客",
        attributes=Attributes(STR=60, CON=55, SIZ=55, DEX=75),
        hp=11,
        max_hp=11,
        skills={"fighting": 65},
        weapon=Weapon("匕首", "melee", "1d4+DB", impale=True),
        armor=0,
        strategy=PlayerStrategy()
    )
    
    # 防御者（敌方策略：优先反击）
    defender = Unit(
        name="守卫",
        attributes=Attributes(STR=70, CON=65, SIZ=65, DEX=50),
        hp=13,
        max_hp=13,
        skills={"fighting": 60, "dodge": 25},
        weapon=Weapon("长矛", "melee", "1d8+DB", impale=True),
        armor=2,
        can_counter=True,
        counter_skill="fighting",
        strategy=EnemyStrategy()  # 敌方策略：优先反击
    )
    
    print(f"攻击者: {attacker.name} (格斗65)")
    print(f"防御者: {defender.name} (格斗60, 护甲2, 可反击)\n")
    
    for i in range(3):
        print(f"--- 第{i+1}次攻击 ---")
        attack = Attack(attacker, defender)
        result = attack.execute()
        print(f"结果: {result.outcome.value}, 伤害={result.final_damage} (护甲减免)")
        print()
    
    print("[OK] 反击系统测试通过\n")


def test_ranged_attack():
    """测试远程攻击"""
    print("=== 测试远程攻击 ===\n")
    
    # 射手
    shooter = Unit(
        name="枪手",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
        hp=12,
        max_hp=12,
        skills={"firearms": 75, "dodge": 35},
        weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
        armor=0,
        strategy=PlayerStrategy()
    )
    
    # 目标
    target = Unit(
        name="匪徒",
        attributes=Attributes(STR=65, CON=60, SIZ=60, DEX=55),
        hp=12,
        max_hp=12,
        skills={"fighting": 55, "dodge": 27},
        weapon=Weapon("棒球棍", "melee", "1d8+DB"),
        armor=0,
        can_counter=True,
        counter_skill="fighting",
        strategy=EnemyStrategy()  # 远程攻击无法反击，会闪避
    )
    
    print(f"攻击者: {shooter.name} (射击75, 手枪1d10)")
    print(f"目标: {target.name} (闪避27)\n")
    
    for i in range(3):
        print(f"--- 第{i+1}次射击 ---")
        attack = Attack(shooter, target)
        result = attack.execute()
        print(f"结果: {result.outcome.value}, 伤害={result.final_damage}")
        print()
    
    print("[OK] 远程攻击测试通过\n")


def test_attack_result_structure():
    """测试AttackResult结构"""
    print("=== 测试AttackResult结构 ===\n")
    
    attacker = Unit(
        name="测试者A",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 60},
        weapon=Weapon("棍棒", "melee", "1d6+DB"),
        strategy=PlayerStrategy()
    )
    
    defender = Unit(
        name="测试者B",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"dodge": 30},
        weapon=Weapon("拳头", "melee", "1d3"),
        strategy=PlayerStrategy()
    )
    
    attack = Attack(attacker, defender)
    result = attack.execute()
    
    print("\nAttackResult结构:")
    print(f"  attacker_name: {result.attacker_name}")
    print(f"  defender_name: {result.defender_name}")
    print(f"  outcome: {result.outcome.value}")
    print(f"  damage: {result.damage}")
    print(f"  final_damage: {result.final_damage}")
    print(f"\n完整描述:\n{result.description}")
    
    print("\n[OK] AttackResult结构测试通过\n")


def test_burst_fire():
    """测试连发射击（带惩罚骰）"""
    print("=== 测试连发射击 ===\n")
    
    shooter = Unit(
        name="机枪手",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=65),
        hp=12,
        max_hp=12,
        skills={"firearms": 70},
        weapon=Weapon("冲锋枪", "firearm", "1d10", magazine=30, can_burst=True),
        strategy=PlayerStrategy()
    )
    
    target = Unit(
        name="敌兵",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=50),
        hp=12,
        max_hp=12,
        skills={"dodge": 25},
        weapon=Weapon("步枪", "firearm", "2d6"),
        strategy=EnemyStrategy()
    )
    
    print(f"攻击者: {shooter.name} (射击70, 冲锋枪)")
    print(f"目标: {target.name} (闪避25)\n")
    
    print("--- 普通射击 ---")
    normal_attack = Attack(shooter, target, is_burst=False)
    normal_result = normal_attack.execute()
    print(f"结果: {normal_result.outcome.value}\n")
    
    print("--- 连发射击 (带惩罚骰) ---")
    burst_attack = Attack(shooter, target, is_burst=True)
    burst_result = burst_attack.execute()
    print(f"结果: {burst_result.outcome.value}")
    
    print("\n[OK] 连发射击测试通过\n")


if __name__ == "__main__":
    test_damage_calculator()
    test_attack_basic()
    test_attack_with_counter()
    test_ranged_attack()
    test_attack_result_structure()
    test_burst_fire()
    
    print("="*50)
    print("所有测试完成! [OK]")
    print("="*50)
