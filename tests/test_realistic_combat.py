"""
测试带DB的近战武器在实际战斗中的表现
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack, DamageCalculator
from enums import SuccessLevel


def test_realistic_weapons():
    """测试符合COC规则的真实武器"""
    print("=== 测试真实武器场景 ===\n")
    
    # 创建测试单位
    fighter = Unit(
        name="战士",
        attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=50),
        hp=12,
        max_hp=12,
        skills={"fighting": 65},
        weapon=Weapon("长剑", "melee", "1d8+DB", impale=True),  # 正确：近战武器应该在定义时包含DB
        armor=0
    )
    
    print(f"1. {fighter.name}:")
    print(f"   STR={fighter.attributes.STR}, SIZ={fighter.attributes.SIZ}")
    print(f"   自动计算的DB: {fighter.damage_bonus}")
    print(f"   武器: {fighter.weapon.name} (伤害公式: {fighter.weapon.damage})")
    print(f"   解析后: base={fighter.weapon.parse_damage_formula()[0]}, db_mult={fighter.weapon.parse_damage_formula()[1]}")
    
    print("\n   伤害测试:")
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(
            fighter.weapon,
            level,
            fighter.attributes.STR,
            fighter.attributes.SIZ
        )
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试1/2DB武器
    print("\n2. 轻型武器(1/2DB):")
    rogue = Unit(
        name="游侠",
        attributes=Attributes(STR=60, CON=55, SIZ=55, DEX=70),
        hp=11,
        max_hp=11,
        skills={"fighting": 60},
        weapon=Weapon("短剑", "melee", "1d6+1/2DB", impale=True),
        armor=0
    )
    
    print(f"   {rogue.name}:")
    print(f"   STR={rogue.attributes.STR}, SIZ={rogue.attributes.SIZ}")
    print(f"   自动计算的DB: {rogue.damage_bonus}")
    print(f"   武器: {rogue.weapon.name} (伤害公式: {rogue.weapon.damage})")
    
    print("\n   伤害测试:")
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME]:
        damage, detail = DamageCalculator.calculate_damage(
            rogue.weapon,
            level,
            rogue.attributes.STR,
            rogue.attributes.SIZ
        )
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试钝器
    print("\n3. 钝器武器:")
    barbarian = Unit(
        name="野蛮人",
        attributes=Attributes(STR=90, CON=80, SIZ=80, DEX=40),
        hp=16,
        max_hp=16,
        skills={"fighting": 70},
        weapon=Weapon("巨锤", "melee", "1d8+2+DB", impale=False),
        armor=0
    )
    
    print(f"   {barbarian.name}:")
    print(f"   STR={barbarian.attributes.STR}, SIZ={barbarian.attributes.SIZ}")
    print(f"   自动计算的DB: {barbarian.damage_bonus}")
    print(f"   武器: {barbarian.weapon.name} (伤害公式: {barbarian.weapon.damage})")
    
    print("\n   伤害测试:")
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(
            barbarian.weapon,
            level,
            barbarian.attributes.STR,
            barbarian.attributes.SIZ
        )
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    # 测试远程武器（无DB）
    print("\n4. 远程武器（无DB）:")
    archer = Unit(
        name="弓箭手",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=75),
        hp=12,
        max_hp=12,
        skills={"firearms": 75},
        weapon=Weapon("步枪", "firearm", "2d6+4", magazine=5),
        armor=0
    )
    
    print(f"   {archer.name}:")
    print(f"   武器: {archer.weapon.name} (伤害公式: {archer.weapon.damage})")
    print(f"   解析后: base={archer.weapon.parse_damage_formula()[0]}, db_mult={archer.weapon.parse_damage_formula()[1]}")
    
    print("\n   伤害测试:")
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(
            archer.weapon,
            level,
            archer.attributes.STR,
            archer.attributes.SIZ
        )
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    print("\n✓ 真实武器场景测试完成")


def test_from_config():
    """测试从配置创建带DB的武器"""
    print("\n=== 测试配置文件方式 ===\n")
    
    unit_data = {
        "name": "骑士",
        "attributes": {"STR": 75, "CON": 70, "SIZ": 70, "DEX": 55},
        "skills": {"fighting": 70},
        "weapon": {
            "name": "长枪",
            "type": "melee",
            "damage": "1d10+DB",  # 配置中直接写DB
            "impale": True
        },
        "armor": 3
    }
    
    knight = Unit.from_dict(unit_data)
    
    print(f"单位: {knight.name}")
    print(f"STR={knight.attributes.STR}, SIZ={knight.attributes.SIZ}")
    print(f"自动计算的DB: {knight.damage_bonus}")
    print(f"武器: {knight.weapon.name} (伤害公式: {knight.weapon.damage})")
    
    print("\n伤害测试:")
    for level in [SuccessLevel.REGULAR, SuccessLevel.EXTREME, SuccessLevel.CRITICAL]:
        damage, detail = DamageCalculator.calculate_damage(
            knight.weapon,
            level,
            knight.attributes.STR,
            knight.attributes.SIZ
        )
        print(f"   {level.name}: {damage}点 [{detail}]")
    
    print("\n✓ 配置文件测试完成")


if __name__ == "__main__":
    test_realistic_weapons()
    test_from_config()
    
    print("\n" + "="*50)
    print("所有测试通过! ✓")
    print("现在近战武器需要在定义时明确包含DB！")
    print("="*50)

