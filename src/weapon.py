"""
武器类模块

定义武器属性和弹药管理，不涉及伤害计算逻辑
"""

from typing import Optional, Tuple
import re


class Weapon:
    """武器类，管理武器属性和状态"""
    
    def __init__(
        self,
        name: str,
        weapon_type: str,
        damage: str,
        impale: Optional[bool] = None,
        magazine: Optional[int] = None,
        can_burst: bool = False,
        max_reload_per_round: Optional[int] = None
    ):
        """
        初始化武器
        
        Args:
            name: 武器名称
            weapon_type: 武器类型（"melee"近战, "firearm"枪械, "ranged"远程投掷）
            damage: 伤害骰表达式（如"1d6", "1d10+2", "1d6+DB", "1d4+1/2DB"）
            impale: 是否为贯穿武器（影响极限成功伤害），None时根据武器类型自动判断
                   - 枪械(firearm): 默认为True（子弹贯穿）
                   - 远程(ranged): 根据武器名称智能判断（箭/矢/镖/刀/矛→贯穿，石/球/锤→钝器）
                   - 近战(melee): 默认为False（钝器），可手动设置为True（如刺刀、长矛）
            magazine: 弹匣容量（仅枪械有效，None表示无限弹药）
            can_burst: 是否可连发（仅枪械有效）
            max_reload_per_round: 每轮最大装填数（None表示全部装填）
        """
        self.name = name
        self.type = weapon_type.lower()
        self.damage = damage
        self.magazine = magazine
        
        # 自动判断贯穿属性
        if impale is None:
            if self.type == "firearm":
                # 枪械默认为贯穿（子弹）
                self.impale = True
            elif self.type == "ranged":
                # 远程武器：根据武器名称智能判断
                # 贯穿类：箭、弩、矢、镖、刀、剑、枪、矛、标枪、飞刀等
                # 钝器类：石、球、锤等
                pierce_keywords = ['箭', '弩', '矢', '镖', '刀', '剑', '枪', '矛', '标枪', '飞刀', 'arrow', 'bolt', 'dart', 'javelin', 'spear']
                blunt_keywords = ['石', '球', '锤', 'stone', 'rock', 'sling', 'ball']
                
                name_lower = self.name.lower()
                
                # 检查是否包含钝器关键词
                if any(keyword in name_lower for keyword in blunt_keywords):
                    self.impale = False
                # 检查是否包含贯穿关键词
                elif any(keyword in name_lower for keyword in pierce_keywords):
                    self.impale = True
                else:
                    # 无法判断，默认为贯穿（大多数远程武器是贯穿的）
                    self.impale = True
            else:
                # 近战武器默认为钝器
                self.impale = False
        else:
            self.impale = impale
        
        self.can_burst = can_burst and self.type == "firearm"
        self.max_reload_per_round = max_reload_per_round  # None表示无限制
        
        # 当前弹药数
        self.current_ammo = magazine if magazine is not None else 0
    
    def parse_damage_formula(self) -> Tuple[str, Optional[str]]:
        """
        解析伤害公式，分离基础伤害和DB部分
        
        Returns:
            (base_damage, db_multiplier): 
            - base_damage: 基础伤害骰表达式（如"1d6", "1d6+2"）
            - db_multiplier: DB乘数（"1"表示全DB, "0.5"表示1/2DB, None表示无DB）
            
        Examples:
            "1d6" -> ("1d6", None)
            "1d6+2" -> ("1d6+2", None)
            "1d6+DB" -> ("1d6", "1")
            "1d6+2+DB" -> ("1d6+2", "1")
            "1d4+1/2DB" -> ("1d4", "0.5")
            "1d4+2+1/2DB" -> ("1d4+2", "0.5")
        """
        # 保留原始大小写，但匹配时忽略大小写
        damage_str = self.damage.replace(" ", "")
        damage_upper = damage_str.upper()
        
        # 检查是否包含DB
        if "DB" not in damage_upper:
            return (self.damage, None)
        
        # 匹配 DB 或 1/2DB
        if "1/2DB" in damage_upper:
            # 去掉 +1/2DB 部分，返回剩余部分和0.5
            # 找到1/2DB的位置（忽略大小写）
            idx = damage_upper.find("1/2DB")
            base = damage_str[:idx].rstrip("+")
            return (base if base else "0", "0.5")
        elif "DB" in damage_upper:
            # 去掉 +DB 部分，返回剩余部分和1
            # 找到DB的位置（忽略大小写）
            idx = damage_upper.find("DB")
            base = damage_str[:idx].rstrip("+")
            return (base if base else "0", "1")
        
        # 不应该到这里，但以防万一
        return (self.damage, None)
    
    def is_melee(self) -> bool:
        """是否为近战武器"""
        return self.type == "melee"
    
    def is_firearm(self) -> bool:
        """是否为枪械（使用射击技能）"""
        return self.type == "firearm"
    
    def is_ranged(self) -> bool:
        """是否为远程武器（投掷类，使用投掷技能）"""
        return self.type == "ranged"
    
    def is_ranged_attack(self) -> bool:
        """是否为远程攻击（包括枪械和投掷）"""
        return self.type in ["firearm", "ranged"]
    
    def has_ammo(self, count: int = 1) -> bool:
        """
        检查是否有足够弹药
        
        Args:
            count: 需要的弹药数量
            
        Returns:
            是否有足够弹药（无限弹药时总是True）
        """
        if self.magazine is None:
            return True  # 无限弹药（如近战武器）
        return self.current_ammo >= count
    
    def consume_ammo(self, count: int = 1) -> bool:
        """
        消耗弹药
        
        Args:
            count: 消耗数量
            
        Returns:
            是否成功消耗（弹药不足时返回False）
        """
        if self.magazine is None:
            return True  # 无限弹药
        
        if self.current_ammo >= count:
            self.current_ammo -= count
            return True
        return False
    
    def reload(self, count: Optional[int] = None, quick: bool = False) -> int:
        """
        装填弹药
        
        Args:
            count: 装填数量（None表示装满或装填max_reload_per_round）
            quick: 是否快速装填（装填1发）
            
        Returns:
            实际装填数量
        """
        if self.magazine is None:
            return 0  # 无弹匣
        
        if quick:
            # 快速装填：只装填1发
            if self.current_ammo >= self.magazine:
                return 0
            self.current_ammo += 1
            return 1
        
        if count is None:
            # 检查是否有每轮装填限制
            if self.max_reload_per_round is not None:
                # 受限于max_reload_per_round
                max_load = self.magazine - self.current_ammo
                loaded = min(self.max_reload_per_round, max_load)
                self.current_ammo += loaded
            else:
                # 装满弹匣
                loaded = self.magazine - self.current_ammo
                self.current_ammo = self.magazine
        else:
            # 装填指定数量
            max_load = self.magazine - self.current_ammo
            loaded = min(count, max_load)
            self.current_ammo += loaded
        
        return loaded
    
    def get_max_burst_shots(self) -> int:
        """
        获取本次可连发的最大弹数
        
        Returns:
            可连发数量（最多3发，受弹药限制）
        """
        # COC规则：每轮最多射击3发
        max_shots = 3 if self.can_burst else 1
        
        if self.magazine is not None:
            # 受弹药限制
            max_shots = min(max_shots, self.current_ammo)
        
        return max_shots
    
    def reset(self):
        """重置武器状态（重新装满弹药）"""
        if self.magazine is not None:
            self.current_ammo = self.magazine
    
    def __repr__(self):
        if self.is_firearm():
            if self.magazine is not None:
                ammo_info = f", ammo={self.current_ammo}/{self.magazine}"
            else:
                ammo_info = ", ammo=∞"
            burst_info = ", burst" if self.can_burst else ""
            impale_info = ", impale" if self.impale else ""
            return f"Weapon({self.name}, {self.type}, {self.damage}{ammo_info}{burst_info}{impale_info})"
        else:
            impale_info = ", impale" if self.impale else ""
            return f"Weapon({self.name}, {self.type}, {self.damage}{impale_info})"
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Weapon':
        """
        从字典创建武器对象
        
        Args:
            data: 武器配置字典
            
        Returns:
            Weapon对象
            
        Example:
            >>> weapon_data = {
            ...     "name": "点45手枪",
            ...     "type": "firearm",
            ...     "damage": "1d10",
            ...     "magazine": 7,
            ...     "can_burst": False
            ... }
            >>> weapon = Weapon.from_dict(weapon_data)
            >>> # 枪械自动设置为贯穿武器
        """
        # 如果配置中明确指定了impale，使用指定值；否则传None让构造函数自动判断
        impale = data.get("impale") if "impale" in data else None
        
        return cls(
            name=data.get("name", "未命名武器"),
            weapon_type=data.get("type", "melee"),
            damage=data.get("damage", "1d3"),
            impale=impale,
            magazine=data.get("magazine"),
            can_burst=data.get("can_burst", False)
        )
