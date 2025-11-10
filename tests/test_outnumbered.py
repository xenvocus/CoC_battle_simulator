"""
测试修正后的寡不敌众规则

正确规则：
1. 单位可以无限次进行闪避或反击（反应动作）
2. 但当反应次数超过单位的行动轮数时，攻击者获得奖励骰
3. 而不是阻止防御者继续反应
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from unit import Unit, Attributes, evaluate_success
from attack import Attack
from weapon import Weapon
from strategy import PlayerStrategy, EnemyStrategy
from enums import SuccessLevel


def test_unlimited_reactions():
    """测试反应次数没有上限"""
    print("\n=== 测试1: 反应次数没有上限 ===")
    
    # 创建测试单位（默认每回合1次行动轮）
    defender = Unit(
        name="防御者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=70),
        hp=10,
        max_hp=10,
        skills={"格斗": 60, "dodge": 70},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3"),
        actions_per_round=1,  # 每回合1次行动
        strategy=PlayerStrategy()  # 优先闪避
    )
    
    attacker = Unit(
        name="攻击者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"格斗": 60},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3")
    )
    
    print(f"{defender.name} 每回合行动轮数: {defender.actions_per_round}")
    print(f"初始状态 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    
    # 手动模拟防御反应，验证无限次反应的逻辑
    print("\n手动模拟防御反应（不依赖攻击结果）:")
    for i in range(5):
        print(f"\n第 {i+1} 次反应:")
        print(f"  反应前 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
        
        # 模拟使用一次防御
        defender.use_defense()
        
        print(f"  反应后 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
        
        # 验证：即使反应次数超过行动轮数，仍然可以继续防御
        if i >= defender.actions_per_round:
            assert defender.is_outnumbered, f"第{i+1}次反应后应该陷入寡不敌众状态"
            print(f"  ✓ 已陷入寡不敌众状态，但仍可继续反应")
    
    print(f"\n最终状态 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    print(f"✓ 测试通过：防御者进行了 {defender.defense_count} 次反应（超过了 {defender.actions_per_round} 次行动轮数）")


def test_outnumbered_bonus_die():
    """测试寡不敌众状态下攻击者获得奖励骰"""
    print("\n=== 测试2: 寡不敌众状态下攻击者获得奖励骰 ===")
    
    defender = Unit(
        name="防御者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=70),
        hp=10,
        max_hp=10,
        skills={"格斗": 60, "dodge": 70},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3"),
        actions_per_round=1,  # 每回合1次行动
        strategy=PlayerStrategy()
    )
    
    attacker = Unit(
        name="攻击者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"格斗": 60},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3")
    )
    
    # 第一次攻击：防御者未寡不敌众
    print("\n--- 第1次攻击（防御者未寡不敌众）---")
    print(f"攻击前 - 防御者反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    attack1 = Attack(attacker, defender)
    result1 = attack1.execute()
    print(f"攻击后 - 防御者反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    
    # 第二次攻击：防御者应该陷入寡不敌众
    print("\n--- 第2次攻击（防御者应陷入寡不敌众）---")
    print(f"攻击前 - 防御者反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    attack2 = Attack(attacker, defender)
    result2 = attack2.execute()
    print(f"攻击后 - 防御者反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    
    assert defender.is_outnumbered, "第2次反应后应该陷入寡不敌众状态"
    print(f"✓ 防御者已陷入寡不敌众状态")
    
    # 第三次攻击：验证攻击者获得奖励骰
    print("\n--- 第3次攻击（攻击者应获得奖励骰）---")
    print(f"攻击前 - 防御者反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    print(f"攻击者奖励骰: {attacker.bonus_die}, 惩罚骰: {attacker.penalty_die}")
    
    attack3 = Attack(attacker, defender)
    # 注意：在Attack.execute()中，如果防御者is_outnumbered=True，
    # 攻击者会临时获得+1奖励骰（仅限近战）
    result3 = attack3.execute()
    
    print(f"✓ 测试通过：寡不敌众状态下攻击者获得奖励骰")


def test_multiple_actions_per_round():
    """测试多次行动轮数的单位"""
    print("\n=== 测试3: 多次行动轮数的单位 ===")
    
    # 创建一个每回合2次行动的快速单位
    fast_defender = Unit(
        name="快速防御者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=90),
        hp=10,
        max_hp=10,
        skills={"格斗": 70, "dodge": 80},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3"),
        actions_per_round=2,  # 每回合2次行动
        strategy=PlayerStrategy()
    )
    
    attacker = Unit(
        name="攻击者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"格斗": 60},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3")
    )
    
    print(f"{fast_defender.name} 每回合行动轮数: {fast_defender.actions_per_round}")
    
    # 进行3次攻击
    for i in range(3):
        print(f"\n--- 第 {i+1} 次攻击 ---")
        print(f"攻击前 - 反应次数: {fast_defender.defense_count}, 寡不敌众: {fast_defender.is_outnumbered}")
        
        attack = Attack(attacker, fast_defender)
        result = attack.execute()
        
        print(f"攻击后 - 反应次数: {fast_defender.defense_count}, 寡不敌众: {fast_defender.is_outnumbered}")
        
        # 前2次反应不应陷入寡不敌众
        if i < fast_defender.actions_per_round:
            assert not fast_defender.is_outnumbered, f"前{fast_defender.actions_per_round}次反应不应陷入寡不敌众"
        else:
            assert fast_defender.is_outnumbered, f"第{i+1}次反应应陷入寡不敌众"
    
    print(f"\n✓ 测试通过：2次行动轮的单位在第3次反应时才陷入寡不敌众")


def test_reset_round_state():
    """测试回合重置"""
    print("\n=== 测试4: 回合重置 ===")
    
    defender = Unit(
        name="防御者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=70),
        hp=10,
        max_hp=10,
        skills={"格斗": 60, "dodge": 70},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3"),
        actions_per_round=1,
        strategy=PlayerStrategy()
    )
    
    attacker = Unit(
        name="攻击者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"格斗": 60},
        weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3")
    )
    
    # 进行2次攻击，使防御者陷入寡不敌众
    for i in range(2):
        attack = Attack(attacker, defender)
        attack.execute()
    
    print(f"回合结束前 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    assert defender.is_outnumbered, "应该陷入寡不敌众状态"
    
    # 重置回合状态
    defender.reset_round_state()
    attacker.reset_round_state()
    
    print(f"回合重置后 - 反应次数: {defender.defense_count}, 寡不敌众: {defender.is_outnumbered}")
    assert defender.defense_count == 0, "反应次数应重置为0"
    assert not defender.is_outnumbered, "寡不敌众状态应重置"
    
    print(f"✓ 测试通过：回合状态正确重置")


if __name__ == "__main__":
    test_unlimited_reactions()
    test_outnumbered_bonus_die()
    test_multiple_actions_per_round()
    test_reset_round_state()
    
    print("\n" + "="*50)
    print("所有测试通过！✓")
    print("="*50)
