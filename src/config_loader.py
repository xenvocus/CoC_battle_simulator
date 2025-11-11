"""
YAML配置加载模块

从YAML文件中读取单位配置和战斗场景
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional
from unit import Unit, Attributes
from weapon import Weapon
from enums import Team


class ConfigLoader:
    """配置加载器 - 从YAML文件加载单位和场景配置"""
    
    def __init__(self, config_file: str = "config/units.yaml"):
        """
        初始化配置加载器
        
        Args:
            config_file: YAML配置文件路径
        """
        self.config_file = Path(config_file)
        self.config_data = None
        self.load_config()
    
    def load_config(self):
        """加载YAML配置文件"""
        if not self.config_file.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_file}")
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            self.config_data = yaml.safe_load(f)
        
        if not self.config_data:
            raise ValueError(f"配置文件为空: {self.config_file}")
    
    def create_unit_from_config(self, unit_id: str, name_override: Optional[str] = None) -> Unit:
        """
        从配置创建单位
        
        Args:
            unit_id: 单位ID（在YAML中定义）
            name_override: 覆盖单位名称（用于创建多个同类型单位）
            
        Returns:
            Unit对象
            
        Raises:
            KeyError: 如果单位ID不存在
        """
        if 'units' not in self.config_data:
            raise ValueError("配置文件中没有'units'部分")
        
        if unit_id not in self.config_data['units']:
            available = ', '.join(self.config_data['units'].keys())
            raise KeyError(f"单位ID '{unit_id}' 不存在。可用的单位: {available}")
        
        unit_config = self.config_data['units'][unit_id]
        
        # 解析属性（只使用战斗相关的4个属性）
        attr_config = unit_config['attributes']
        attributes = Attributes(
            STR=attr_config['STR'],
            DEX=attr_config['DEX'],
            CON=attr_config['CON'],
            SIZ=attr_config['SIZ']
        )
        
        # 解析武器
        weapon_config = unit_config['weapon']
        
        # 确定武器类型（优先检查is_firearm，避免默认为melee）
        if weapon_config.get('is_firearm', False):
            weapon_type = "firearm"
        elif weapon_config.get('is_melee', False):
            weapon_type = "melee"
        else:
            # 如果都没有指定，根据magazine判断
            if weapon_config.get('magazine') is not None:
                weapon_type = "firearm"
            else:
                weapon_type = "melee"
        
        weapon = Weapon(
            name=weapon_config['name'],
            weapon_type=weapon_type,
            damage=weapon_config['damage'],
            impale=weapon_config.get('impale'),
            magazine=weapon_config.get('magazine'),
            can_burst=weapon_config.get('can_burst', False)
        )
        
        # 解析副武器（可选）
        melee_backup = None
        if 'melee_backup' in unit_config:
            backup_config = unit_config['melee_backup']
            melee_backup = Weapon(
                name=backup_config['name'],
                weapon_type=backup_config.get('type', 'melee'),
                damage=backup_config['damage'],
                impale=backup_config.get('impale'),
                magazine=backup_config.get('magazine'),
                can_burst=backup_config.get('can_burst', False)
            )
        
        # 解析团队
        team_str = unit_config.get('team', 'PLAYER')
        team = Team.PLAYER if team_str == 'PLAYER' else Team.ENEMY
        
        # 根据团队分配策略
        from strategy import PlayerStrategy, EnemyStrategy
        if team == Team.PLAYER:
            strategy = PlayerStrategy()
        else:
            strategy = EnemyStrategy()
        
        # 创建单位
        name = name_override if name_override else unit_config['name']
        hp_value = unit_config['hp']
        
        unit = Unit(
            name=name,
            attributes=attributes,
            hp=hp_value,
            max_hp=hp_value,  # 初始HP等于最大HP
            skills=unit_config.get('skills', {}),
            weapon=weapon,
            armor=unit_config.get('armor', 0),
            actions_per_round=unit_config.get('actions_per_round', 1),
            can_counter=unit_config.get('can_counter', False),
            counter_skill=unit_config.get('counter_skill'),
            team=team,
            strategy=strategy,
            melee_backup=melee_backup
        )
        
        return unit
    
    def list_units(self) -> List[str]:
        """
        列出所有可用的单位ID
        
        Returns:
            单位ID列表
        """
        if 'units' not in self.config_data:
            return []
        return list(self.config_data['units'].keys())
    
    def get_unit_info(self, unit_id: str) -> Dict:
        """
        获取单位的配置信息
        
        Args:
            unit_id: 单位ID
            
        Returns:
            单位配置字典
        """
        if 'units' not in self.config_data:
            raise ValueError("配置文件中没有'units'部分")
        
        if unit_id not in self.config_data['units']:
            raise KeyError(f"单位ID '{unit_id}' 不存在")
        
        return self.config_data['units'][unit_id]
    
    def create_scenario(self, scenario_id: str) -> tuple[List[Unit], List[Unit]]:
        """
        创建预定义场景
        
        Args:
            scenario_id: 场景ID
            
        Returns:
            (玩家单位列表, 敌方单位列表)
        """
        if 'scenarios' not in self.config_data:
            raise ValueError("配置文件中没有'scenarios'部分")
        
        if scenario_id not in self.config_data['scenarios']:
            available = ', '.join(self.config_data['scenarios'].keys())
            raise KeyError(f"场景ID '{scenario_id}' 不存在。可用场景: {available}")
        
        scenario = self.config_data['scenarios'][scenario_id]
        
        # 创建玩家单位
        players = []
        player_counter = {}
        for unit_id in scenario['players']:
            # 为同类型单位添加编号
            if unit_id not in player_counter:
                player_counter[unit_id] = 0
            player_counter[unit_id] += 1
            
            if player_counter[unit_id] > 1:
                name_override = f"{self.config_data['units'][unit_id]['name']}{player_counter[unit_id]}"
            else:
                name_override = None
            
            unit = self.create_unit_from_config(unit_id, name_override)
            players.append(unit)
        
        # 创建敌方单位
        enemies = []
        enemy_counter = {}
        for unit_id in scenario['enemies']:
            # 为同类型单位添加编号
            if unit_id not in enemy_counter:
                enemy_counter[unit_id] = 0
            enemy_counter[unit_id] += 1
            
            if enemy_counter[unit_id] > 1:
                name_override = f"{self.config_data['units'][unit_id]['name']}{enemy_counter[unit_id]}"
            else:
                name_override = None
            
            unit = self.create_unit_from_config(unit_id, name_override)
            enemies.append(unit)
        
        return players, enemies
    
    def list_scenarios(self) -> List[str]:
        """
        列出所有可用的场景ID
        
        Returns:
            场景ID列表
        """
        if 'scenarios' not in self.config_data:
            return []
        return list(self.config_data['scenarios'].keys())
    
    def get_scenario_info(self, scenario_id: str) -> Dict:
        """
        获取场景信息
        
        Args:
            scenario_id: 场景ID
            
        Returns:
            场景配置字典
        """
        if 'scenarios' not in self.config_data:
            raise ValueError("配置文件中没有'scenarios'部分")
        
        if scenario_id not in self.config_data['scenarios']:
            raise KeyError(f"场景ID '{scenario_id}' 不存在")
        
        return self.config_data['scenarios'][scenario_id]


# 便捷函数
def load_unit(unit_id: str, config_file: str = "config/units.yaml") -> Unit:
    """
    便捷函数：加载单个单位
    
    Args:
        unit_id: 单位ID
        config_file: 配置文件路径
        
    Returns:
        Unit对象
    """
    loader = ConfigLoader(config_file)
    return loader.create_unit_from_config(unit_id)


def load_scenario(scenario_id: str, config_file: str = "config/units.yaml") -> tuple[List[Unit], List[Unit]]:
    """
    便捷函数：加载场景
    
    Args:
        scenario_id: 场景ID
        config_file: 配置文件路径
        
    Returns:
        (玩家单位列表, 敌方单位列表)
    """
    loader = ConfigLoader(config_file)
    return loader.create_scenario(scenario_id)
