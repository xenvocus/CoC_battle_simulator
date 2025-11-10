"""
枚举定义模块

定义战斗系统中使用的各种枚举类型
"""

from enum import Enum, auto


class SuccessLevel(Enum):
    """技能检定成功等级"""
    FUMBLE = 0      # 大失败
    FAILURE = 1     # 失败
    REGULAR = 2     # 常规成功
    HARD = 3        # 困难成功
    EXTREME = 4     # 极限成功
    CRITICAL = 5    # 大成功
    
    def __lt__(self, other):
        """支持成功等级比较"""
        if isinstance(other, SuccessLevel):
            return self.value < other.value
        return NotImplemented
    
    def __le__(self, other):
        """支持成功等级比较"""
        if isinstance(other, SuccessLevel):
            return self.value <= other.value
        return NotImplemented
    
    def __gt__(self, other):
        """支持成功等级比较"""
        if isinstance(other, SuccessLevel):
            return self.value > other.value
        return NotImplemented
    
    def __ge__(self, other):
        """支持成功等级比较"""
        if isinstance(other, SuccessLevel):
            return self.value >= other.value
        return NotImplemented


class UnitState(Enum):
    """单位基础状态（互斥）"""
    NORMAL = auto()         # 正常
    INCAPACITATED = auto()  # 失能


class Team(Enum):
    """单位阵营"""
    PLAYER = auto()  # 玩家方
    ENEMY = auto()   # 敌方
