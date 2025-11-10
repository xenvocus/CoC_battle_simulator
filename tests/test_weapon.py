"""
武器类单元测试
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from weapon import Weapon


def test_melee_weapon():
    """测试近战武器"""
    print("测试: 近战武器")
    
    # 钝器（默认）
    club = Weapon("棒球棍", "melee", "1d8")
    assert club.is_melee()
    assert not club.is_firearm()
    assert not club.is_ranged()
    assert not club.impale
    print("  ✓ 钝器（默认非贯穿）")
    
    # 贯穿武器（手动设置）
    spear = Weapon("长矛", "melee", "1d8", impale=True)
    assert spear.is_melee()
    assert spear.impale
    print("  ✓ 贯穿武器（手动设置）")


def test_firearm():
    """测试枪械"""
    print("\n测试: 枪械")
    
    pistol = Weapon("点45手枪", "firearm", "1d10", magazine=7, can_burst=False)
    assert pistol.is_firearm()
    assert pistol.is_ranged_attack()
    assert pistol.impale  # 枪械自动判断为贯穿
    assert pistol.magazine == 7
    assert pistol.current_ammo == 7
    assert not pistol.can_burst
    print("  ✓ 手枪（自动贯穿）")
    
    smg = Weapon("冲锋枪", "firearm", "1d10", magazine=30, can_burst=True)
    assert smg.can_burst
    assert smg.impale  # 枪械自动判断为贯穿
    print("  ✓ 冲锋枪（连发，自动贯穿）")


def test_ranged_weapon_auto_impale():
    """测试远程武器自动判断贯穿"""
    print("\n测试: 远程武器自动判断贯穿")
    
    # 贯穿类
    bow = Weapon("弓箭", "ranged", "1d6")
    assert bow.is_ranged()
    assert bow.is_ranged_attack()
    assert bow.impale
    print("  ✓ 弓箭（名称含'箭'→贯穿）")
    
    dart = Weapon("飞镖", "ranged", "1d3")
    assert dart.impale
    print("  ✓ 飞镖（名称含'镖'→贯穿）")
    
    javelin = Weapon("标枪", "ranged", "1d8")
    assert javelin.impale
    print("  ✓ 标枪（名称含'标枪'→贯穿）")
    
    # 钝器类
    sling = Weapon("投石", "ranged", "1d6")
    assert not sling.impale
    print("  ✓ 投石（名称含'石'→钝器）")
    
    rock = Weapon("石头", "ranged", "1d4")
    assert not rock.impale
    print("  ✓ 石头（名称含'石'→钝器）")


def test_ammo_management():
    """测试弹药管理"""
    print("\n测试: 弹药管理")
    
    pistol = Weapon("手枪", "firearm", "1d10", magazine=7)
    
    # 初始弹药
    assert pistol.current_ammo == 7
    assert pistol.has_ammo()
    print("  ✓ 初始弹药")
    
    # 消耗弹药
    pistol.consume_ammo(3)
    assert pistol.current_ammo == 4
    print("  ✓ 消耗弹药")
    
    # 装填弹药
    loaded = pistol.reload(2)
    assert loaded == 2
    assert pistol.current_ammo == 6
    print("  ✓ 部分装填")
    
    # 装满弹药
    pistol.reload()
    assert pistol.current_ammo == 7
    print("  ✓ 装满弹药")
    
    # 弹药不足
    pistol.consume_ammo(7)
    assert pistol.current_ammo == 0
    assert not pistol.has_ammo()
    print("  ✓ 弹药耗尽")


def test_burst_fire():
    """测试连发"""
    print("\n测试: 连发")
    
    smg = Weapon("冲锋枪", "firearm", "1d10", magazine=30, can_burst=True)
    
    # 弹药充足时可以连发3发
    max_shots = smg.get_max_burst_shots()
    assert max_shots == 3
    print("  ✓ 弹药充足时最多3发")
    
    # 弹药不足时受限
    smg.consume_ammo(28)  # 剩余2发
    max_shots = smg.get_max_burst_shots()
    assert max_shots == 2
    print("  ✓ 弹药不足时受限")
    
    # 不支持连发的武器
    pistol = Weapon("手枪", "firearm", "1d10", magazine=7, can_burst=False)
    max_shots = pistol.get_max_burst_shots()
    assert max_shots == 1
    print("  ✓ 不支持连发的武器")


def test_damage_formula_parsing():
    """测试伤害公式解析"""
    print("\n测试: 伤害公式解析")
    
    # 无DB
    weapon1 = Weapon("手枪", "firearm", "1d10", magazine=7)
    base, db = weapon1.parse_damage_formula()
    assert base == "1d10"
    assert db is None
    print("  ✓ 无DB: 1d10")
    
    # 带DB
    weapon2 = Weapon("长剑", "melee", "1d8+DB")
    base, db = weapon2.parse_damage_formula()
    assert base == "1d8"
    assert db == "1"
    print("  ✓ 带DB: 1d8+DB")
    
    # 带1/2DB
    weapon3 = Weapon("匕首", "melee", "1d4+1/2DB")
    base, db = weapon3.parse_damage_formula()
    assert base == "1d4"
    assert db == "0.5"
    print("  ✓ 带1/2DB: 1d4+1/2DB")
    
    # 带固定加值和DB
    weapon4 = Weapon("战锤", "melee", "1d8+2+DB")
    base, db = weapon4.parse_damage_formula()
    assert base == "1d8+2"
    assert db == "1"
    print("  ✓ 带固定加值和DB: 1d8+2+DB")


def test_from_dict():
    """测试从字典创建武器"""
    print("\n测试: 从字典创建武器")
    
    # 枪械：不指定impale，自动判断为贯穿
    weapon_data1 = {
        "name": "点38左轮",
        "type": "firearm",
        "damage": "1d10",
        "magazine": 6,
        "can_burst": False
    }
    revolver = Weapon.from_dict(weapon_data1)
    assert revolver.is_firearm()
    assert revolver.impale  # 自动判断为贯穿
    print("  ✓ 枪械（自动贯穿）")
    
    # 近战：不指定impale，自动判断为钝器
    weapon_data2 = {
        "name": "铁棍",
        "type": "melee",
        "damage": "1d6"
    }
    staff = Weapon.from_dict(weapon_data2)
    assert staff.is_melee()
    assert not staff.impale  # 自动判断为钝器
    print("  ✓ 近战（自动钝器）")
    
    # 远程：根据名称自动识别
    weapon_data3 = {
        "name": "弩箭",
        "type": "ranged",
        "damage": "1d8"
    }
    crossbow = Weapon.from_dict(weapon_data3)
    assert crossbow.is_ranged()
    assert crossbow.impale  # 名称含'箭'→自动贯穿
    print("  ✓ 远程（根据名称自动识别为贯穿）")
    
    # 手动覆盖：近战武器设置为贯穿
    weapon_data4 = {
        "name": "刺剑",
        "type": "melee",
        "damage": "1d6",
        "impale": True
    }
    rapier = Weapon.from_dict(weapon_data4)
    assert rapier.is_melee()
    assert rapier.impale  # 手动设置为贯穿
    print("  ✓ 手动覆盖为贯穿")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("武器类单元测试")
    print("=" * 60)
    
    test_melee_weapon()
    test_firearm()
    test_ranged_weapon_auto_impale()
    test_ammo_management()
    test_burst_fire()
    test_damage_formula_parsing()
    test_from_dict()
    
    print("\n" + "=" * 60)
    print("所有测试通过！")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
