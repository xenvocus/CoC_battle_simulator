"""
简单测试奖惩骰显示
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack
from strategy import PlayerStrategy, EnemyStrategy


def test_bonus_penalty_display():
    """测试奖惩骰显示"""
    print("=== 测试奖惩骰显示 ===\n")
    
    # 创建有奖励骰的单位
    unit_with_bonus = Unit(
        name="幸运者",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"fighting": 60},
        weapon=Weapon("长剑", "melee", "1d8+DB", impale=True),
        bonus_die=1,  # 1个奖励骰
        strategy=PlayerStrategy()
    )
    
    # 创建有惩罚骰的单位
    unit_with_penalty = Unit(
        name="倒霉蛋",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"dodge": 30},
        weapon=Weapon("短剑", "melee", "1d6+DB", impale=True),
        penalty_die=1,  # 1个惩罚骰
        strategy=PlayerStrategy()
    )
    
    print("1. 攻击者有奖励骰:")
    attack1 = Attack(unit_with_bonus, unit_with_penalty)
    result1 = attack1.execute()
    print()
    
    print("2. 防御者有惩罚骰:")
    attack2 = Attack(unit_with_penalty, unit_with_bonus)
    result2 = attack2.execute()
    print()
    
    # 测试连发（自带惩罚骰）
    shooter = Unit(
        name="枪手",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
        hp=12,
        max_hp=12,
        skills={"firearms": 70},
        weapon=Weapon("冲锋枪", "firearm", "1d10", magazine=30, can_burst=True),
        strategy=PlayerStrategy()
    )
    
    target = Unit(
        name="目标",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=50),
        hp=12,
        max_hp=12,
        skills={"dodge": 25},
        weapon=Weapon("步枪", "firearm", "2d6"),
        strategy=EnemyStrategy()
    )
    
    print("3. 连发射击（自动惩罚骰）:")
    burst_attack = Attack(shooter, target, is_burst=True)
    burst_result = burst_attack.execute()
    print()
    
    print("✓ 测试完成")


if __name__ == "__main__":
    test_bonus_penalty_display()
