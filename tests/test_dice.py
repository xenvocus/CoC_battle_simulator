"""
骰子系统单元测试
"""

import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from dice import Dice, DiceResult, D100Result


def test_d100_basic():
    """测试基础D100投掷"""
    print("测试: 基础D100投掷")
    
    results = []
    for _ in range(10):
        result = Dice.roll_d100()
        assert isinstance(result, D100Result)
        assert 1 <= result.result <= 100
        results.append(result.result)
    
    print(f"  ✓ 10次投掷结果: {results}")


def test_d100_with_bonus():
    """测试带奖励骰的D100"""
    print("\n测试: 带奖励骰的D100")
    
    results = []
    for _ in range(10):
        result = Dice.roll_d100(bonus=1)
        assert isinstance(result, D100Result)
        assert 1 <= result.result <= 100
        assert result.bonus == 1
        assert len(result.tens_rolls) == 2  # 1个基础 + 1个奖励
        results.append(result.result)
    
    print(f"  ✓ 10次奖励骰投掷结果: {results}")


def test_d100_with_penalty():
    """测试带惩罚骰的D100"""
    print("\n测试: 带惩罚骰的D100")
    
    results = []
    for _ in range(10):
        result = Dice.roll_d100(penalty=1)
        assert isinstance(result, D100Result)
        assert 1 <= result.result <= 100
        assert result.penalty == 1
        assert len(result.tens_rolls) == 2  # 1个基础 + 1个惩罚
        results.append(result.result)
    
    print(f"  ✓ 10次惩罚骰投掷结果: {results}")


def test_d100_bonus_penalty_cancel():
    """测试奖惩骰抵消"""
    print("\n测试: 奖惩骰抵消")
    
    # 奖励骰和惩罚骰相互抵消
    result = Dice.roll_d100(bonus=1, penalty=1)
    assert result.bonus == 0
    assert result.penalty == 0
    assert len(result.tens_rolls) == 1  # 只有1个基础骰
    print("  ✓ 1个奖励骰 + 1个惩罚骰 = 抵消")
    
    # 奖励骰多
    result = Dice.roll_d100(bonus=2, penalty=1)
    assert result.bonus == 1
    assert result.penalty == 0
    print("  ✓ 2个奖励骰 + 1个惩罚骰 = 净1个奖励骰")


def test_basic_dice():
    """测试基础骰子投掷"""
    print("\n测试: 基础骰子投掷")
    
    # 1d6
    result = Dice.roll(6)
    assert isinstance(result, DiceResult)
    assert len(result.rolls) == 1
    assert 1 <= result.rolls[0] <= 6
    print(f"  ✓ 1d6: {result}")
    
    # 2d6
    result = Dice.roll(6, 2)
    assert len(result.rolls) == 2
    assert all(1 <= r <= 6 for r in result.rolls)
    print(f"  ✓ 2d6: {result}")
    
    # 3d10
    result = Dice.roll(10, 3)
    assert len(result.rolls) == 3
    assert all(1 <= r <= 10 for r in result.rolls)
    print(f"  ✓ 3d10: {result}")


def test_expression_parsing():
    """测试表达式解析"""
    print("\n测试: 表达式解析")
    
    # 简单表达式
    dice_list, modifier = Dice.parse_expression("1d6")
    assert dice_list == [(1, 6)]
    assert modifier == 0
    print("  ✓ 1d6 => [(1, 6)], modifier=0")
    
    # 带修正值
    dice_list, modifier = Dice.parse_expression("2d6+3")
    assert dice_list == [(2, 6)]
    assert modifier == 3
    print("  ✓ 2d6+3 => [(2, 6)], modifier=3")
    
    # 复杂表达式
    dice_list, modifier = Dice.parse_expression("1d10+1d4")
    assert dice_list == [(1, 10), (1, 4)]
    assert modifier == 0
    print("  ✓ 1d10+1d4 => [(1, 10), (1, 4)], modifier=0")
    
    # 带减法
    dice_list, modifier = Dice.parse_expression("d6-2")
    assert dice_list == [(1, 6)]
    assert modifier == -2
    print("  ✓ d6-2 => [(1, 6)], modifier=-2")
    
    # 复杂组合
    dice_list, modifier = Dice.parse_expression("2d6+1d4+3")
    assert dice_list == [(2, 6), (1, 4)]
    assert modifier == 3
    print("  ✓ 2d6+1d4+3 => [(2, 6), (1, 4)], modifier=3")


def test_expression_rolling():
    """测试表达式投掷"""
    print("\n测试: 表达式投掷")
    
    # 简单表达式
    result = Dice.roll_expression("1d6")
    assert isinstance(result, DiceResult)
    assert len(result.rolls) == 1
    assert 1 <= result.total <= 6
    print(f"  ✓ 1d6: {result.format_readable()}")
    
    # 带修正值
    result = Dice.roll_expression("1d10+2")
    assert len(result.rolls) == 1
    assert result.modifier == 2
    assert 3 <= result.total <= 12  # 1-10 + 2
    print(f"  ✓ 1d10+2: {result.format_readable()}")
    
    # 复杂表达式
    result = Dice.roll_expression("2d6+1d4")
    assert len(result.rolls) == 3  # 2个d6 + 1个d4
    assert 3 <= result.total <= 16  # 2-12 + 1-4
    print(f"  ✓ 2d6+1d4: {result.format_readable()}")
    
    # 零表达式
    result = Dice.roll_expression("0")
    assert result.total == 0
    print(f"  ✓ 0: {result.format_readable()}")


def test_max_value():
    """测试最大值计算"""
    print("\n测试: 最大值计算")
    
    assert Dice.get_max_value("1d6") == 6
    print("  ✓ 1d6 最大值 = 6")
    
    assert Dice.get_max_value("1d6+2") == 8
    print("  ✓ 1d6+2 最大值 = 8")
    
    assert Dice.get_max_value("2d6+1d4") == 16
    print("  ✓ 2d6+1d4 最大值 = 16")
    
    assert Dice.get_max_value("0") == 0
    print("  ✓ 0 最大值 = 0")


def test_dice_result_format():
    """测试骰子结果格式化"""
    print("\n测试: 骰子结果格式化")
    
    # 单个骰子
    result = DiceResult([5])
    assert result.format_readable() == "5"
    print(f"  ✓ 单个骰子: {result.format_readable()}")
    
    # 多个骰子
    result = DiceResult([3, 5])
    formatted = result.format_readable()
    assert "3+5" in formatted and "8" in formatted
    print(f"  ✓ 多个骰子: {formatted}")
    
    # 带修正值
    result = DiceResult([5], modifier=2)
    formatted = result.format_readable()
    assert "5" in formatted and "7" in formatted
    print(f"  ✓ 带修正值: {formatted}")
    
    # 多个骰子带修正值
    result = DiceResult([3, 5], modifier=2)
    formatted = result.format_readable()
    assert "3+5" in formatted and "10" in formatted
    print(f"  ✓ 多个骰子带修正值: {formatted}")


def test_d100_result_description():
    """测试D100结果描述"""
    print("\n测试: D100结果描述")
    
    # 无奖惩骰
    result = D100Result(result=45, ones=5, tens_rolls=[4], selected_tens=4, bonus=0, penalty=0)
    desc = result.get_description()
    assert desc == "45"
    print(f"  ✓ 无奖惩骰: {desc}")
    
    # 有奖励骰
    result = D100Result(result=23, ones=3, tens_rolls=[2, 4, 7], selected_tens=2, bonus=2, penalty=0)
    desc = result.get_description()
    assert "奖励骰" in desc
    assert "23" in desc  # 最终结果
    print(f"  ✓ 有奖励骰: {desc}")
    
    # 有惩罚骰
    result = D100Result(result=73, ones=3, tens_rolls=[2, 4, 7], selected_tens=7, bonus=0, penalty=2)
    desc = result.get_description()
    assert "惩罚骰" in desc
    assert "73" in desc  # 最终结果
    print(f"  ✓ 有惩罚骰: {desc}")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("骰子系统单元测试")
    print("=" * 60)
    
    test_d100_basic()
    test_d100_with_bonus()
    test_d100_with_penalty()
    test_d100_bonus_penalty_cancel()
    test_basic_dice()
    test_expression_parsing()
    test_expression_rolling()
    test_max_value()
    test_dice_result_format()
    test_d100_result_description()
    
    print("\n" + "=" * 60)
    print("所有测试通过！")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
