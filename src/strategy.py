"""
战斗策略模块

定义战斗策略接口和具体实现
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict
from unit import Unit
import random


# ===== 战术函数 =====

def tactic_focus_fire(attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
    """
    集火战术：优先攻击血量最低的敌人
    
    Args:
        attacker: 攻击者单位
        enemies: 敌方单位列表
        
    Returns:
        血量最低的敌人
    """
    valid_targets = [e for e in enemies if e.can_act()]
    if not valid_targets:
        return None
    return min(valid_targets, key=lambda e: e.hp)


def tactic_focus_fire_percentage(attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
    """
    按血量百分比集火：优先攻击血量百分比最低的敌人
    
    Args:
        attacker: 攻击者单位
        enemies: 敌方单位列表
        
    Returns:
        血量百分比最低的敌人
    """
    valid_targets = [e for e in enemies if e.can_act()]
    if not valid_targets:
        return None
    return min(valid_targets, key=lambda e: e.hp / e.max_hp)


def tactic_lock_target(attacker: Unit, enemies: List[Unit], locked_targets: Dict[str, str]) -> Optional[Unit]:
    """
    目标锁定战术：选定目标后不切换，直到目标失能
    
    Args:
        attacker: 攻击者单位
        enemies: 敌方单位列表
        locked_targets: 锁定目标字典 {attacker_name: target_name}
        
    Returns:
        锁定的目标或新选择的目标
    """
    valid_targets = [e for e in enemies if e.can_act()]
    if not valid_targets:
        return None
    
    # 检查是否有锁定的目标
    locked_target_name = locked_targets.get(attacker.name)
    if locked_target_name:
        # 查找锁定的目标是否仍然有效
        locked_target = next((e for e in valid_targets if e.name == locked_target_name), None)
        if locked_target:
            return locked_target
        else:
            # 目标已失能，清除锁定
            del locked_targets[attacker.name]
    
    # 随机选择新目标并锁定
    target = random.choice(valid_targets)
    locked_targets[attacker.name] = target.name
    return target


def tactic_random_target(attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
    """
    随机目标战术：每次随机选择目标
    
    Args:
        attacker: 攻击者单位
        enemies: 敌方单位列表
        
    Returns:
        随机选择的敌人
    """
    valid_targets = [e for e in enemies if e.can_act()]
    if not valid_targets:
        return None
    return random.choice(valid_targets)


class Strategy(ABC):
    """战斗策略抽象基类"""
    
    @abstractmethod
    def select_target(self, attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
        """
        选择攻击目标
        
        Args:
            attacker: 攻击者单位
            enemies: 敌方单位列表
            
        Returns:
            选中的目标单位，如果没有可攻击目标则返回None
        """
        pass
    
    @abstractmethod
    def select_action(self, unit: Unit, situation: Dict) -> str:
        """
        选择行动类型
        
        Args:
            unit: 当前行动的单位
            situation: 战场情况字典
                - "allies": 友方单位列表
                - "enemies": 敌方单位列表
                - "is_being_attacked": 是否正在被攻击
                
        Returns:
            行动类型: "attack" (攻击) / "reload" (装填) / "dodge" (闪避)
        """
        pass
    
    @abstractmethod
    def should_use_burst_fire(self, unit: Unit, target: Unit) -> bool:
        """
        是否使用连发
        
        Args:
            unit: 攻击者单位
            target: 目标单位
            
        Returns:
            是否使用连发
        """
        pass
    
    @abstractmethod
    def reaction(self, unit: Unit, attacker: Unit) -> str:
        """
        决定对攻击的反应
        
        Args:
            unit: 被攻击者单位
            attacker: 攻击者单位
            
        Returns:
            反应类型: "counter" (反击) / "dodge" (闪避) / "none" (无反应)
        """
        pass


class PlayerStrategy(Strategy):
    """玩家方策略 - 集火、闪避优先、连发策略"""
    
    def select_target(self, attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
        """
        选择攻击目标 - 使用集火战术
        
        Args:
            attacker: 攻击者单位
            enemies: 敌方单位列表
            
        Returns:
            选中的目标单位
        """
        return tactic_focus_fire(attacker, enemies)
    
    def select_action(self, unit: Unit, situation: Dict) -> str:
        """
        选择行动类型
        - 被攻击时优先闪避
        - 有弹药时攻击，无弹药时装填
        
        Args:
            unit: 当前行动的单位
            situation: 战场情况字典
            
        Returns:
            行动类型
        """
        # 如果正在被攻击，优先闪避
        if situation.get("is_being_attacked", False):
            return "dodge"
        
        # 检查是否需要装填
        if unit.weapon.is_firearm():
            if not unit.weapon.has_ammo():
                return "reload"
        
        # 默认攻击
        return "attack"
    
    def should_use_burst_fire(self, unit: Unit, target: Unit) -> bool:
        """
        是否使用连发 - 枪械且弹药充足时尽可能使用连发
        
        Args:
            unit: 攻击者单位
            target: 目标单位
            
        Returns:
            是否使用连发
        """
        # 检查武器是否支持连发
        if not unit.weapon.can_burst:
            return False
        
        # 检查弹药是否充足（至少需要3发）
        if not unit.weapon.has_ammo(3):
            return False
        
        return True
    
    def reaction(self, unit: Unit, attacker: Unit) -> str:
        """
        决定对攻击的反应 - 玩家方优先闪避
        
        Args:
            unit: 被攻击者单位
            attacker: 攻击者单位
            
        Returns:
            反应类型（玩家方总是闪避）
        """
        # 玩家方策略：总是优先闪避而不是反击
        if attacker.weapon.is_melee() and unit.weapon.is_melee():
            # 即使可以反击，也选择闪避
            return "dodge"
        else:
            # 远程攻击只能闪避
            return "dodge"


class EnemyStrategy(Strategy):
    """敌方策略 - 锁定目标、反击优先"""
    
    def __init__(self):
        """初始化敌方策略"""
        # 记录每个单位锁定的目标
        self._locked_targets: Dict[str, str] = {}  # {attacker_name: target_name}
    
    def select_target(self, attacker: Unit, enemies: List[Unit]) -> Optional[Unit]:
        """
        选择攻击目标 - 使用目标锁定战术
        
        Args:
            attacker: 攻击者单位
            enemies: 敌方单位列表
            
        Returns:
            选中的目标单位
        """
        return tactic_lock_target(attacker, enemies, self._locked_targets)
    
    def select_action(self, unit: Unit, situation: Dict) -> str:
        """
        选择行动类型 - 优先使用成功率最高的技能攻击
        
        Args:
            unit: 当前行动的单位
            situation: 战场情况字典
            
        Returns:
            行动类型
        """
        # 检查是否需要装填
        if unit.weapon.is_firearm():
            if not unit.weapon.has_ammo():
                return "reload"
        
        # 默认攻击
        return "attack"
    
    def should_use_burst_fire(self, unit: Unit, target: Unit) -> bool:
        """
        是否使用连发 - 根据配置决定（一般不使用）
        
        Args:
            unit: 攻击者单位
            target: 目标单位
            
        Returns:
            是否使用连发（敌方一般不使用）
        """
        # 敌方一般不使用连发，保持简单策略
        return False
    
    def reaction(self, unit: Unit, attacker: Unit) -> str:
        """
        决定对攻击的反应 - 敌方优先反击
        
        Args:
            unit: 被攻击者单位
            attacker: 攻击者单位
            
        Returns:
            反应类型
        """
        # 敌方策略：被近战攻击时优先反击
        if unit.can_counter_attack(attacker.weapon):
            return "counter"
        else:
            # 无法反击时选择闪避
            return "dodge"