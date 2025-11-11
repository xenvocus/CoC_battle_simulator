"""
骰子系统模块

纯粹的骰子投掷实现，不涉及游戏逻辑：
- D100检定（支持奖惩骰）
- 基础骰子投掷（dx）
- 骰子表达式解析（xdx+y格式）
"""

import random
import re
from typing import List, Tuple, Optional


class DiceResult:
    """骰子投掷结果"""
    
    def __init__(self, rolls: List[int], modifier: int = 0):
        """
        Args:
            rolls: 每个骰子的投掷结果
            modifier: 修正值
        """
        self.rolls = rolls
        self.modifier = modifier
        self.total = sum(rolls) + modifier
    
    def __repr__(self):
        if self.modifier == 0:
            return f"DiceResult(rolls={self.rolls}, total={self.total})"
        else:
            return f"DiceResult(rolls={self.rolls}, modifier={self.modifier:+d}, total={self.total})"
    
    def format_readable(self) -> str:
        """格式化为易读的伤害描述"""
        if not self.rolls:
            return str(self.modifier) if self.modifier != 0 else "0"
        
        # 显示骰子结果
        if len(self.rolls) == 1:
            dice_str = f"投出{self.rolls[0]}"
        else:
            dice_str = f"投出{'+'.join(map(str, self.rolls))}={sum(self.rolls)}"
        
        # 添加修正值
        if self.modifier > 0:
            return f"{dice_str}+{self.modifier}={self.total}"
        elif self.modifier < 0:
            return f"{dice_str}{self.modifier}={self.total}"
        else:
            return f"{dice_str}={self.total}" if len(self.rolls) > 1 else f"{self.rolls[0]}"


class D100Result:
    """D100投掷结果（支持奖惩骰详情）"""
    
    def __init__(self, result: int, ones: int, tens_rolls: List[int], selected_tens: int, 
                 bonus: int = 0, penalty: int = 0):
        """
        Args:
            result: 最终结果(1-100)
            ones: 个位数(0-9)
            tens_rolls: 所有十位数投掷结果列表
            selected_tens: 选中的十位数(0-9)
            bonus: 净奖励骰数量
            penalty: 净惩罚骰数量
        """
        self.result = result
        self.ones = ones
        self.tens_rolls = tens_rolls
        self.selected_tens = selected_tens
        self.bonus = bonus
        self.penalty = penalty
    
    def has_bonus_penalty(self) -> bool:
        """是否有奖惩骰"""
        return self.bonus > 0 or self.penalty > 0
    
    def get_description(self) -> str:
        """获取投掷描述"""
        if not self.has_bonus_penalty():
            return f"{self.result:02d}"
        
        # 构建所有可能结果
        possible_results = [t * 10 + self.ones for t in self.tens_rolls]
        possible_results = [100 if r == 0 else r for r in possible_results]
        
        if self.bonus > 0:
            # 格式: [奖励骰×1, 结果1, 结果2] 最终结果
            all_results = ", ".join(map(str, possible_results))
            desc = f"[奖励骰×{self.bonus}, {all_results}] {self.result:02d}"
        else:
            # 格式: [惩罚骰×1, 结果1, 结果2] 最终结果
            all_results = ", ".join(map(str, possible_results))
            desc = f"[惩罚骰×{self.penalty}, {all_results}] {self.result:02d}"
        
        return desc
    
    def __repr__(self):
        return self.get_description()


class Dice:
    """纯粹的骰子工具类，只负责投掷"""
    
    def __init__(self, seed: Optional[int] = None):
        """
        初始化骰子系统
        
        Args:
            seed: 随机种子，None为随机，整数为固定种子（用于结果重现）
        """
        if seed is not None:
            random.seed(seed)
    
    @staticmethod
    def roll_d100(bonus: int = 0, penalty: int = 0) -> D100Result:
        """
        投掷D100，支持奖惩骰
        
        COC规则：
        - 基础投掷：1d100（个位数+十位数）
        - 奖励骰：额外投掷十位数骰子，选择最有利结果
        - 惩罚骰：额外投掷十位数骰子，选择最不利结果
        - 奖惩骰可相互抵消
        
        Args:
            bonus: 奖励骰数量（0-2）
            penalty: 惩罚骰数量（0-2）
            
        Returns:
            D100Result对象，包含投掷详情
            
        Examples:
            >>> result = Dice.roll_d100()  # 基础投掷
            >>> result.result
            43
            >>> result = Dice.roll_d100(bonus=1)  # 1个奖励骰
            >>> result.get_description()
            "23 [奖励骰×1, 可选: [23, 43, 73], 取最小]"
        """
        # 奖惩骰相互抵消
        net_bonus = max(0, bonus - penalty)
        net_penalty = max(0, penalty - bonus)
        
        # 投掷个位数（0-9）
        ones = random.randint(0, 9)
        
        # 投掷十位数（0-9）
        tens = random.randint(0, 9)
        tens_rolls = [tens]
        
        # 额外投掷奖励骰的十位数
        for _ in range(net_bonus):
            tens_rolls.append(random.randint(0, 9))
        
        # 额外投掷惩罚骰的十位数
        for _ in range(net_penalty):
            tens_rolls.append(random.randint(0, 9))
        
        # 选择最有利（奖励骰）或最不利（惩罚骰）的十位数
        if net_bonus > 0:
            # 有奖励骰：选择最小的十位数（结果最小）
            selected_tens = min(tens_rolls)
        elif net_penalty > 0:
            # 有惩罚骰：选择最大的十位数（结果最大）
            selected_tens = max(tens_rolls)
        else:
            # 无奖惩骰
            selected_tens = tens
        
        # 组合结果（十位数×10 + 个位数）
        result = selected_tens * 10 + ones
        
        # 特殊情况：00表示100
        if result == 0:
            result = 100
        
        return D100Result(result, ones, tens_rolls, selected_tens, net_bonus, net_penalty)
    
    @staticmethod
    def roll(sides: int, count: int = 1) -> DiceResult:
        """
        投掷骰子
        
        Args:
            sides: 骰子面数（如6表示d6）
            count: 骰子数量
            
        Returns:
            DiceResult对象，包含每个骰子的结果和总和
            
        Examples:
            >>> Dice.roll(6)  # 1d6
            DiceResult(rolls=[4], total=4)
            >>> Dice.roll(6, 2)  # 2d6
            DiceResult(rolls=[3, 5], total=8)
        """
        rolls = [random.randint(1, sides) for _ in range(count)]
        return DiceResult(rolls)
    
    @staticmethod
    def parse_expression(expr: str) -> List[Tuple[int, int]]:
        """
        解析骰子表达式为标准化格式
        
        支持的格式：
        - "1d6": 1个6面骰
        - "2d6": 2个6面骰
        - "d6": 1个6面骰（省略数量）
        - "1d10+1d4": 多个骰子组合
        - "2d6+3": 骰子加修正值
        - "1d6-2": 骰子减修正值
        
        Args:
            expr: 骰子表达式字符串
            
        Returns:
            解析结果列表: [(数量, 面数), (数量, 面数), ...] 和修正值
            
        Examples:
            >>> Dice.parse_expression("2d6+3")
            ([(2, 6)], 3)
            >>> Dice.parse_expression("1d10+1d4-2")
            ([(1, 10), (1, 4)], -2)
        """
        expr = expr.lower().replace(' ', '').replace('_', '')
        
        # 分离骰子部分和修正值
        dice_list = []
        modifier = 0
        
        # 匹配所有骰子和数字
        pattern = r'([+-]?\d*d\d+|[+-]\d+)'
        matches = re.findall(pattern, expr)
        
        for match in matches:
            if 'd' in match:
                # 骰子部分
                parts = match.split('d')
                # 处理数量（可能为空、正负号）
                if parts[0] in ['', '+']:
                    count = 1
                elif parts[0] == '-':
                    count = -1
                else:
                    count = int(parts[0])
                sides = int(parts[1])
                dice_list.append((abs(count), sides))
            else:
                # 修正值
                modifier += int(match)
        
        return dice_list, modifier
    
    @staticmethod
    def roll_expression(expr: str) -> DiceResult:
        """
        解析并投掷骰子表达式
        
        Args:
            expression: 骰子表达式（如"1d10+2"、"2d6+1d4"）
            
        Returns:
            DiceResult对象
            
        Examples:
            >>> Dice.roll_expression("1d6+2")
            DiceResult(rolls=[5], modifier=+2, total=7)
            >>> Dice.roll_expression("2d6+1d4")
            DiceResult(rolls=[3, 5, 2], total=10)
        """
        if not expr or expr == "0":
            return DiceResult([], 0)
        
        dice_list, modifier = Dice.parse_expression(expr)
        
        all_rolls = []
        for count, sides in dice_list:
            rolls = [random.randint(1, sides) for _ in range(count)]
            all_rolls.extend(rolls)
        
        return DiceResult(all_rolls, modifier)
    
    @staticmethod
    def get_max_value(expr: str) -> int:
        """
        计算表达式的最大可能值
        
        Args:
            expr: 骰子表达式
            
        Returns:
            最大可能值
            
        Examples:
            >>> Dice.get_max_value("1d6+2")
            8
            >>> Dice.get_max_value("2d6+1d4")
            16
        """
        if not expr or expr == "0":
            return 0
        
        dice_list, modifier = Dice.parse_expression(expr)
        
        max_value = modifier
        for count, sides in dice_list:
            max_value += count * sides
        
        return max_value


# 便捷函数
def d100(bonus: int = 0, penalty: int = 0) -> int:
    """便捷函数：投掷D100"""
    return Dice.roll_d100(bonus, penalty)


def d(sides: int, count: int = 1) -> DiceResult:
    """便捷函数：投掷指定面数的骰子"""
    return Dice.roll(sides, count)


def roll(expr: str) -> DiceResult:
    """便捷函数：投掷骰子表达式"""
    return Dice.roll_expression(expr)
