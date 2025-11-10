"""
枚举类型单元测试
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from enums import SuccessLevel, UnitState, Team


def test_success_level():
    """测试成功等级"""
    print("测试: 成功等级")
    
    # 测试所有等级
    levels = [
        SuccessLevel.FUMBLE,
        SuccessLevel.FAILURE,
        SuccessLevel.REGULAR,
        SuccessLevel.HARD,
        SuccessLevel.EXTREME,
        SuccessLevel.CRITICAL
    ]
    
    for level in levels:
        assert isinstance(level, SuccessLevel)
    
    print("  ✓ 所有成功等级存在")


def test_success_level_comparison():
    """测试成功等级比较"""
    print("\n测试: 成功等级比较")
    
    # 测试小于
    assert SuccessLevel.REGULAR < SuccessLevel.HARD
    assert SuccessLevel.HARD < SuccessLevel.EXTREME
    print("  ✓ 小于比较")
    
    # 测试大于
    assert SuccessLevel.EXTREME > SuccessLevel.REGULAR
    assert SuccessLevel.CRITICAL > SuccessLevel.EXTREME
    print("  ✓ 大于比较")
    
    # 测试大于等于
    assert SuccessLevel.CRITICAL >= SuccessLevel.EXTREME
    assert SuccessLevel.EXTREME >= SuccessLevel.EXTREME
    print("  ✓ 大于等于比较")
    
    # 测试小于等于
    assert SuccessLevel.FAILURE <= SuccessLevel.REGULAR
    assert SuccessLevel.REGULAR <= SuccessLevel.REGULAR
    print("  ✓ 小于等于比较")


def test_unit_state():
    """测试单位状态"""
    print("\n测试: 单位状态")
    
    assert isinstance(UnitState.NORMAL, UnitState)
    assert isinstance(UnitState.INCAPACITATED, UnitState)
    
    print("  ✓ 所有单位状态存在")


def test_team():
    """测试阵营"""
    print("\n测试: 阵营")
    
    assert isinstance(Team.PLAYER, Team)
    assert isinstance(Team.ENEMY, Team)
    
    print("  ✓ 所有阵营存在")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("枚举类型单元测试")
    print("=" * 60)
    
    test_success_level()
    test_success_level_comparison()
    test_unit_state()
    test_team()
    
    print("\n" + "=" * 60)
    print("所有测试通过！")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
