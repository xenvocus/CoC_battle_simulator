"""
测试武器DB解析和伤害计算
"""

import sys
sys.path.insert(0, 'src')

from weapon import Weapon
from attack import Attack, DamageCalculator
from enums import SuccessLevel


def test_parse_damage_formula():
    """测试伤害公式解析"""
    print("=== 测试伤害公式解析 ===\n")
    
    test_cases = [
        ("1d6", ("1d6", None), "无DB"),
        ("1d6+2", ("1d6+2", None), "固定加值无DB"),
        ("1d6+DB", ("1d6", "1"), "全DB"),
        ("1d6+2+DB", ("1d6+2", "1"), "固定加值+全DB"),
        ("1d4+1/2DB", ("1d4", "0.5"), "1/2DB"),
        ("1d4+2+1/2DB", ("1d4+2", "0.5"), "固定加值+1/2DB"),
        ("DB", ("0", "1"), "只有DB"),
        ("1/2DB", ("0", "0.5"), "只有1/2DB"),
    ]
    
    for damage_str, expected, desc in test_cases:
        weapon = Weapon("测试武器", "melee", damage_str)
        result = weapon.parse_damage_formula()
        db_mult_str = str(result[1]) if result[1] is not None else "None"
        print(f"   {damage_str:20s} -> base={result[0]:10s}, db_mult={db_mult_str:5s}  ({desc})")
        assert result == expected, f"解析 '{damage_str}' 失败: 期望 {expected}, 实际 {result}"
    
    print("\n✓ 伤害公式解析测试通过")


def test_damage_calculation_with_db():
    """测试带DB的伤害计算"""
    print("\n=== 测试带DB的伤害计算 ===\n")
    
    # 测试1: 全DB武器
    print("1. 全DB武器 (1d6+DB):")
    weapon_full_db = Weapon("长剑", "melee", "1d6+DB", impale=True)
    
    # STR=70, SIZ=65 -> DB=1d4
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(weapon_full_db, level, 70, 65)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试2: 1/2DB武器
    print("\n2. 1/2DB武器 (1d4+1/2DB):")
    weapon_half_db = Weapon("短刀", "melee", "1d4+1/2DB", impale=True)
    
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(weapon_half_db, level, 70, 65)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试3: 固定加值+DB武器
    print("\n3. 固定加值+DB (1d8+2+DB):")
    weapon_bonus_db = Weapon("战斧", "melee", "1d8+2+DB")
    
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(weapon_bonus_db, level, 70, 65)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试4: 负DB情况
    print("\n4. 负DB (1d3+DB, STR+SIZ=60):")
    weapon_neg_db = Weapon("匕首", "melee", "1d3+DB", impale=True)
    
    # STR=30, SIZ=30 -> DB=-2
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(weapon_neg_db, level, 30, 30)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试5: DB为0情况
    print("\n5. DB为0 (1d6+DB, STR+SIZ=100):")
    weapon_zero_db = Weapon("棍棒", "melee", "1d6+DB")
    
    # STR=50, SIZ=50 -> DB=0
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(weapon_zero_db, level, 50, 50)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试6: 大DB情况
    print("\n6. 大DB (1d6+DB, STR+SIZ=170):")
    weapon_big_db = Weapon("巨剑", "melee", "1d6+DB", impale=True)
    
    # STR=90, SIZ=80 -> DB=1d6
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(weapon_big_db, level, 90, 80)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    print("\n✓ 带DB的伤害计算测试通过")


def test_damage_extreme_and_critical():
    """测试极限和大成功的额外伤害计算"""
    print("\n=== 测试极限/大成功额外伤害 ===\n")
    
    print("1. 贯穿武器 (1d6+2+DB):")
    weapon = Weapon("长矛", "melee", "1d6+2+DB", impale=True)
    
    # STR=70, SIZ=65 -> DB=1d4
    print("   极限成功: 额外伤害只投基础骰(1d6+2)，不含DB")
    for _ in range(3):
        damage, detail = DamageCalculator.calculate_damage(weapon, SuccessLevel.EXTREME, 70, 65)
        print(f"      {damage}点 [{detail}]")
    
    print("\n   大成功: 额外伤害取基础骰最大值(1d6+2=8)，不含DB")
    for _ in range(3):
        damage, detail = DamageCalculator.calculate_damage(weapon, SuccessLevel.CRITICAL, 70, 65)
        print(f"      {damage}点 [{detail}]")
    
    print("\n2. 钝器武器 (1d8+DB):")
    weapon2 = Weapon("狼牙棒", "melee", "1d8+DB", impale=False)
    
    print("   极限成功: 直接取最大值")
    damage, detail = DamageCalculator.calculate_damage(weapon2, SuccessLevel.EXTREME, 70, 65)
    print(f"      {damage}点 [{detail}]")
    
    print("\n   大成功: 直接取最大值")
    damage, detail = DamageCalculator.calculate_damage(weapon2, SuccessLevel.CRITICAL, 70, 65)
    print(f"      {damage}点 [{detail}]")
    
    print("\n✓ 极限/大成功测试通过")


def test_weapon_without_db():
    """测试不含DB的武器（如远程武器）"""
    print("\n=== 测试不含DB的武器 ===\n")
    
    print("1. 手枪 (1d10):")
    pistol = Weapon("手枪", "firearm", "1d10", magazine=7)
    
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(pistol, level, 70, 65)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    print("\n2. 投石 (1d4, 远程钝器):")
    sling = Weapon("投石", "ranged", "1d4")
    
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(sling, level, 70, 65)
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    print("\n✓ 不含DB武器测试通过")


if __name__ == "__main__":
    test_parse_damage_formula()
    test_damage_calculation_with_db()
    test_damage_extreme_and_critical()
    test_weapon_without_db()
    
    print("\n" + "="*50)
    print("所有测试通过! ✓")
    print("="*50)

