"""
测试完善的反击系统
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack, AttackOutcome
from strategy import PlayerStrategy, EnemyStrategy


def test_counter_damage():
    """测试反击伤害"""
    print("=== 测试反击伤害系统 ===\n")
    
    # 攻击者（弱攻击）
    attacker = Unit(
        name="刺客",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=70),
        hp=10,
        max_hp=10,
        skills={"fighting": 50},
        weapon=Weapon("匕首", "melee", "1d4+DB", impale=True),
        armor=0,
        strategy=PlayerStrategy()
    )
    
    # 防御者（强反击，有护甲）
    defender = Unit(
        name="骑士",
        attributes=Attributes(STR=75, CON=70, SIZ=70, DEX=50),
        hp=14,
        max_hp=14,
        skills={"fighting": 70, "dodge": 25},
        weapon=Weapon("长剑", "melee", "1d8+DB", impale=True),
        armor=3,
        can_counter=True,
        counter_skill="fighting",
        strategy=EnemyStrategy()  # 优先反击
    )
    
    print(f"攻击者: {attacker.name}")
    print(f"  格斗: 50, 武器: {attacker.weapon.name} ({attacker.weapon.damage}), 护甲: {attacker.armor}")
    print(f"\n防御者: {defender.name}")
    print(f"  格斗: 70, 武器: {defender.weapon.name} ({defender.weapon.damage}), 护甲: {defender.armor}")
    print(f"  DB: {defender.damage_bonus}\n")
    
    # 执行多次攻击，观察反击
    counter_count = 0
    for i in range(10):
        print(f"--- 第{i+1}次攻击 ---")
        attack = Attack(attacker, defender)
        result = attack.execute()
        
        if result.outcome == AttackOutcome.COUNTERED:
            # 反击成功
            counter_count += 1
            print(f"  >> 反击！{defender.name} 对 {attacker.name} 造成 {result.final_damage} 点伤害")
            attacker.take_damage(result.final_damage)
            print(f"  >> {attacker.name} 剩余HP: {attacker.hp}/{attacker.max_hp}")
        
        print()
        
        if not attacker.is_alive():
            print(f"{attacker.name} 被反击致死！")
            break
    
    print(f"\n统计: 共{i+1}次攻击，成功反击{counter_count}次")
    print(f"{attacker.name} 最终HP: {attacker.hp}/{attacker.max_hp}")
    
    print("\n[OK] 反击伤害测试完成\n")


def test_counter_vs_dodge():
    """对比反击和闪避的区别"""
    print("=== 对比反击与闪避 ===\n")
    
    # 攻击者
    attacker = Unit(
        name="斗士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 65},
        weapon=Weapon("战斧", "melee", "1d8+2+DB"),
        armor=1,
        strategy=PlayerStrategy()
    )
    
    # 防御者1：选择闪避
    defender_dodge = Unit(
        name="闪避者",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=75),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 37},
        weapon=Weapon("短剑", "melee", "1d6+DB", impale=True),
        armor=0,
        can_counter=True,
        strategy=PlayerStrategy()  # 玩家策略：总是闪避
    )
    
    # 防御者2：选择反击
    defender_counter = Unit(
        name="反击者",
        attributes=Attributes(STR=70, CON=65, SIZ=65, DEX=55),
        hp=13,
        max_hp=13,
        skills={"fighting": 65, "dodge": 27},
        weapon=Weapon("长矛", "melee", "1d8+DB", impale=True),
        armor=0,
        can_counter=True,
        counter_skill="fighting",
        strategy=EnemyStrategy()  # 敌方策略：优先反击
    )
    
    print("1. 攻击闪避者（总是选择闪避）:")
    for i in range(3):
        print(f"\n--- 攻击{i+1} ---")
        attack = Attack(attacker, defender_dodge)
        result = attack.execute()
        if result.outcome == AttackOutcome.HIT:
            print(f"  结果: 命中，造成{result.final_damage}点伤害")
        else:
            print(f"  结果: {result.outcome.value}")
    
    print("\n\n2. 攻击反击者（总是选择反击）:")
    for i in range(3):
        print(f"\n--- 攻击{i+1} ---")
        attack = Attack(attacker, defender_counter)
        result = attack.execute()
        if result.outcome == AttackOutcome.HIT:
            print(f"  结果: 命中，造成{result.final_damage}点伤害")
        elif result.outcome == AttackOutcome.COUNTERED:
            print(f"  结果: 反击成功，对攻击者造成{result.final_damage}点反击伤害")
        else:
            print(f"  结果: {result.outcome.value}")
    
    print("\n[OK] 对比测试完成")


if __name__ == "__main__":
    test_counter_damage()
    test_counter_vs_dodge()
