"""
单位类单元测试
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from unit import Unit, Attributes, evaluate_success
from weapon import Weapon
from enums import SuccessLevel, UnitState


def test_unit_creation():
    """测试单位创建"""
    print("测试: 单位创建")
    
    melee_weapon = Weapon("棒球棍", "melee", "1d8")
    unit = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 30},
        weapon=melee_weapon,
        armor=0
    )
    
    assert unit.name == "战士"
    assert unit.hp == 12
    assert unit.max_hp == 12
    assert unit.skills["fighting"] == 60
    assert unit.weapon.name == "棒球棍"
    print("✓ 单位创建成功")


def test_skill_check():
    """测试技能检定"""
    print("\n测试: 技能检定")
    
    weapon = Weapon("棒球棍", "melee", "1d8")
    unit = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 30},
        weapon=weapon,
        armor=0
    )
    
    # 进行多次检定，检查返回值类型
    for _ in range(3):
        result = unit.skill_check("fighting")
        assert isinstance(result, SuccessLevel)
    
    print("✓ 技能检定正常工作")


def test_evaluate_success():
    """测试成功等级评估"""
    print("\n测试: 成功等级评估")
    
    # 测试大成功
    assert evaluate_success(1, 50) == SuccessLevel.CRITICAL
    
    # 测试大失败
    assert evaluate_success(100, 50) == SuccessLevel.FUMBLE
    assert evaluate_success(96, 40) == SuccessLevel.FUMBLE
    
    # 测试极限成功
    assert evaluate_success(10, 60) == SuccessLevel.EXTREME  # 10 <= 60/5
    
    # 测试困难成功
    assert evaluate_success(25, 60) == SuccessLevel.HARD  # 25 <= 60/2
    
    # 测试常规成功
    assert evaluate_success(50, 60) == SuccessLevel.REGULAR
    
    # 测试失败
    assert evaluate_success(70, 60) == SuccessLevel.FAILURE
    
    print("✓ 成功等级评估正确")


def test_damage_bonus_calculation():
    """测试伤害加值计算"""
    print("\n测试: 伤害加值计算")
    
    test_cases = [
        (30, 30, "-2"),   # STR+SIZ=60
        (50, 50, "0"),    # STR+SIZ=100
        (70, 65, "1d4"),  # STR+SIZ=135
        (80, 75, "1d4"),  # STR+SIZ=155
        (90, 80, "1d6"),  # STR+SIZ=170
    ]
    
    for strength, size, expected_db in test_cases:
        db = Unit.calculate_damage_bonus(strength, size)
        assert db == expected_db, f"STR={strength}, SIZ={size} 应该得到 DB={expected_db}, 但得到 {db}"
    
    print("✓ 伤害加值计算正确")


def test_take_damage():
    """测试受伤"""
    print("\n测试: 受伤系统")
    
    weapon = Weapon("棒球棍", "melee", "1d8")
    unit = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 30},
        weapon=weapon,
        armor=0
    )
    
    # 测试普通伤害
    unit.take_damage(3)
    assert unit.hp == 9
    assert unit.is_alive()
    assert not unit.is_wounded
    print("  ✓ 普通伤害")
    
    # 测试重伤（单次伤害 >= 最大HP的一半）
    unit.take_damage(7)
    assert unit.is_wounded
    assert unit.is_prone  # 重伤导致倒地
    print("  ✓ 重伤状态")
    
    # 测试死亡（单次伤害 > 最大HP）
    unit2 = Unit(
        name="测试者",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"fighting": 50},
        weapon=Weapon("拳头", "melee", "1d3"),
        armor=0
    )
    unit2.take_damage(15)
    assert unit2.is_dead
    assert not unit2.is_alive()
    assert unit2.is_incapacitated()
    print("  ✓ 死亡状态")


def test_counter_attack_conditions():
    """测试反击条件"""
    print("\n测试: 反击条件")
    
    melee_weapon = Weapon("长剑", "melee", "1d8")
    unit = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 30},
        weapon=melee_weapon,
        armor=0,
        can_counter=True,
        counter_skill="fighting"
    )
    
    # 可以反击近战攻击
    attacker_melee_weapon = Weapon("斧头", "melee", "1d10")
    assert unit.can_counter_attack(attacker_melee_weapon)
    print("  ✓ 可以反击近战攻击")
    
    # 不能反击远程攻击
    attacker_ranged_weapon = Weapon("手枪", "firearm", "1d10", magazine=7)
    assert not unit.can_counter_attack(attacker_ranged_weapon)
    print("  ✓ 不能反击远程攻击")
    
    # 失能后不能反击
    unit.state = UnitState.INCAPACITATED
    assert not unit.can_counter_attack(attacker_melee_weapon)
    print("  ✓ 失能后不能反击")


def test_from_dict():
    """测试从字典创建单位"""
    print("\n测试: 从字典创建单位")
    
    unit_data = {
        "name": "调查员",
        "attributes": {"STR": 65, "CON": 70, "SIZ": 60, "DEX": 55},
        "skills": {"fighting": 55, "firearms": 60, "dodge": 27},
        "weapon": {
            "name": "点38左轮",
            "type": "firearm",
            "damage": "1d10",
            "magazine": 6,
            "can_burst": False
        },
        "armor": 0,
        "bonus_die": 0,
        "penalty_die": 0
    }
    
    unit = Unit.from_dict(unit_data)
    
    assert unit.name == "调查员"
    assert unit.attributes.STR == 65
    assert unit.skills["fighting"] == 55
    assert unit.weapon.name == "点38左轮"
    # HP应该自动计算为 (CON + SIZ) / 10 = (70 + 60) / 10 = 13
    assert unit.hp == 13
    assert unit.max_hp == 13
    print("✓ 从字典创建单位成功")


def test_actions_per_round():
    """测试多次行动轮"""
    print("\n测试: 多次行动轮")
    
    weapon = Weapon("利爪", "melee", "1d6")
    unit = Unit(
        name="怪物",
        attributes=Attributes(STR=70, CON=70, SIZ=70, DEX=60),
        hp=14,
        max_hp=14,
        skills={"fighting": 65},
        weapon=weapon,
        armor=0,
        actions_per_round=2  # 每回合2次行动
    )
    
    assert unit.actions_per_round == 2
    assert unit.action_count == 0
    assert unit.can_take_action()
    
    # 使用第一次行动
    unit.use_action()
    assert unit.action_count == 1
    assert unit.can_take_action()  # 还有1次行动
    
    # 使用第二次行动
    unit.use_action()
    assert unit.action_count == 2
    assert not unit.can_take_action()  # 没有剩余行动
    
    # 重置回合状态
    unit.reset_round_state()
    assert unit.action_count == 0
    assert unit.can_take_action()
    
    print("✓ 多次行动轮正常工作")


def test_outnumbered():
    """测试寡不敌众状态"""
    print("\n测试: 寡不敌众状态")
    
    weapon = Weapon("长剑", "melee", "1d8")
    unit = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 60, "dodge": 30},
        weapon=weapon,
        armor=0,
        actions_per_round=1  # 每回合1次行动
    )
    
    assert not unit.is_outnumbered
    assert unit.defense_count == 0
    
    # 第1次防御
    unit.use_defense()
    assert unit.defense_count == 1
    assert not unit.is_outnumbered  # 1次防御 <= 1次行动
    
    # 第2次防御
    unit.use_defense()
    assert unit.defense_count == 2
    assert unit.is_outnumbered  # 2次防御 > 1次行动
    
    print("✓ 寡不敌众状态正确")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("单位类单元测试")
    print("=" * 60)
    
    test_unit_creation()
    test_skill_check()
    test_evaluate_success()
    test_damage_bonus_calculation()
    test_take_damage()
    test_counter_attack_conditions()
    test_from_dict()
    test_actions_per_round()
    test_outnumbered()
    
    print("\n" + "=" * 60)
    print("所有测试通过！")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
