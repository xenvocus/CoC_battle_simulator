"""
单位类模块

定义战斗单位的属性、状态和行为
"""

from typing import Dict, Optional, TYPE_CHECKING
from dataclasses import dataclass

from dice import Dice
from weapon import Weapon
from enums import SuccessLevel, UnitState, Team

_builtin_print = print


def _print(*args, **kwargs):
    """条件打印函数 - 从battle模块导入verbose状态"""
    try:
        import battle
        if battle._VERBOSE:
            _builtin_print(*args, **kwargs)
    except:
        # 如果battle模块未导入，则总是打印（用于测试）
        _builtin_print(*args, **kwargs)

# 使用TYPE_CHECKING避免运行时循环导入
if TYPE_CHECKING:
    from strategy import Strategy


def evaluate_success(roll: int, skill_value: int) -> SuccessLevel:
    """
    评估检定成功等级
    
    Args:
        roll: D100投掷结果
        skill_value: 技能值
        
    Returns:
        成功等级
    """
    # 01永远是大成功
    if roll == 1:
        return SuccessLevel.CRITICAL
    
    # 100永远是大失败
    if roll == 100:
        return SuccessLevel.FUMBLE
    
    # 96-99在技能值<50时是大失败
    if roll >= 96 and skill_value < 50:
        return SuccessLevel.FUMBLE
    
    # 检查成功等级
    if roll <= skill_value // 5:
        return SuccessLevel.EXTREME
    elif roll <= skill_value // 2:
        return SuccessLevel.HARD
    elif roll <= skill_value:
        return SuccessLevel.REGULAR
    else:
        return SuccessLevel.FAILURE


@dataclass
class Attributes:
    """角色属性"""
    STR: int  # 力量
    CON: int  # 体质
    SIZ: int  # 体型
    DEX: int  # 敏捷


class Unit:
    """战斗单位类"""
    
    def __init__(
        self,
        name: str,
        attributes: Attributes,
        hp: int,
        max_hp: int,
        skills: Dict[str, int],
        weapon: Weapon,
        armor: int = 0,
        bonus_die: int = 0,
        penalty_die: int = 0,
        can_counter: bool = False,
        counter_skill: Optional[str] = None,
        strategy: Optional['Strategy'] = None,
        actions_per_round: int = 1,
        team: Team = Team.PLAYER,
        melee_backup: Optional[Weapon] = None
    ):
        """
        初始化单位
        
        Args:
            name: 单位名称
            attributes: 属性值（STR, CON, SIZ, DEX）
            hp: 当前生命值
            max_hp: 最大生命值
            skills: 技能字典 {技能名: 技能值}
            weapon: 武器对象
            armor: 护甲值
            bonus_die: 奖励骰数量（0-2）
            penalty_die: 惩罚骰数量（0-2）
            can_counter: 是否可以反击
            counter_skill: 反击使用的技能名
            strategy: 战斗策略对象（可选）
            actions_per_round: 每回合的行动轮数（默认1，特殊单位可以>1）
            team: 阵营（Team.PLAYER 或 Team.ENEMY）
            melee_backup: 近战副武器（可选，用于远程单位的反击）
        """
        self.name = name
        self.attributes = attributes
        self.strategy = strategy
        self.team = team
        self.hp = hp
        self.max_hp = max_hp
        self.weapon = weapon
        self.melee_backup = melee_backup
        self.armor = armor
        self.bonus_die = bonus_die
        self.penalty_die = penalty_die
        self.can_counter = can_counter
        self.counter_skill = counter_skill
        self.is_prone = False  # 倒地状态
        
        # 自动计算伤害加值
        self.damage_bonus = self.calculate_damage_bonus(attributes.STR, attributes.SIZ)
        
        # 技能字典：自动注册属性为技能和默认技能值
        self.skills = skills.copy()
        if "STR" not in self.skills:
            self.skills["STR"] = attributes.STR
        if "CON" not in self.skills:
            self.skills["CON"] = attributes.CON
        if "SIZ" not in self.skills:
            self.skills["SIZ"] = attributes.SIZ
        if "DEX" not in self.skills:
            self.skills["DEX"] = attributes.DEX
        
        # 闪避默认值：DEX//2，如果用户设定了更高的值则使用用户设定值
        default_dodge = attributes.DEX // 2
        if "dodge" not in self.skills:
            self.skills["dodge"] = default_dodge
        else:
            # 取用户设定值和默认值的较大值
            self.skills["dodge"] = max(self.skills["dodge"], default_dodge)
        
        # 其他战斗技能默认值（仅在未设置时填充）
        if "fighting" not in self.skills:
            self.skills["fighting"] = 25
        if "firearms" not in self.skills:
            self.skills["firearms"] = 20
        if "throw" not in self.skills:
            self.skills["throw"] = 20
        if "first_aid" not in self.skills:
            self.skills["first_aid"] = 30
        
        # 基础状态（正常 vs 失能）
        self.state = UnitState.NORMAL
        
        # 状态标记（可叠加）
        self.is_dead = False         # 死亡（与重伤、濒死、昏迷互斥）
        self.is_wounded = False      # 重伤
        self.is_unconscious = False  # 昏迷
        self.is_dying = False        # 濒死（危急）- 需要体质检定
        self.is_dying_stabilized = False  # 濒死（稳定）- 已被急救，效果同昏迷
        
        # 行动状态
        self.has_acted = False       # 本回合是否已行动
        self.is_reloading = False    # 是否正在装填
        
        # 多次行动轮
        self.actions_per_round = actions_per_round  # 每回合的行动轮数（默认1，特殊单位可以>1）
        self.action_count = 0                        # 本回合已使用的行动轮数
        
        # 寡不敌众规则
        self.defense_count = 0            # 本轮已使用的反应次数（闪避/反击）
        self.is_outnumbered = False       # 是否陷入寡不敌众（反应次数 > 行动轮数）
        
        # 急救相关
        self.has_been_aided = False       # 本场战斗是否已被成功急救过
        self.aided_by = set()             # 记录已尝试急救过此单位的人（避免重复）
    
    def is_alive(self) -> bool:
        """是否存活"""
        return not self.is_dead
    
    
    def is_incapacitated(self) -> bool:
        """是否失能（无法行动）"""
        return self.state == UnitState.INCAPACITATED
    
    
    def can_act(self) -> bool:
        """是否可以行动（未失能即可行动，死亡状态已包含在失能中）"""
        return not self.is_incapacitated()
    
    
    def skill_check(self, skill_name: str, bonus: int = 0, penalty: int = 0) -> SuccessLevel:
        """
        进行技能检定
        
        从技能字典中获取技能值，如果不存在则使用默认值5
        
        Args:
            skill_name: 技能名称
            bonus: 额外奖励骰
            penalty: 额外惩罚骰
            
        Returns:
            成功等级
        """
        # 从技能字典获取技能值
        skill_value = self.skills.get(skill_name, 5)
        
        # 计算总奖惩骰
        total_bonus = self.bonus_die + bonus
        total_penalty = self.penalty_die + penalty
        
        # 投掷D100
        d100_result = Dice.roll_d100(total_bonus, total_penalty)
        roll = d100_result.result
        success_level = evaluate_success(roll, skill_value)
        
        # 打印检定结果，包含奖惩骰信息
        roll_desc = d100_result.get_description()
        _print(f'{self.name} {skill_name}检定: {skill_value}/{roll_desc} -> {success_level.name}')
        
        # 判定成功等级
        return success_level
    
    @staticmethod
    def calculate_build(strength: int, size: int) -> int:
        """
        根据STR和SIZ计算体格(Build)
        
        COC 7版规则：
        STR + SIZ     体格
        2-64          -2
        65-84         -1
        85-124         0
        125-164       +1
        165-204       +2
        205-284       +3
        285-364       +4
        365-444       +5
        每+80         +1
        
        Args:
            strength: 力量值
            size: 体型值
            
        Returns:
            体格值
        """
        total = strength + size
        
        if total <= 64:
            return -2
        elif total <= 84:
            return -1
        elif total <= 124:
            return 0
        elif total <= 164:
            return 1
        elif total <= 204:
            return 2
        else:
            # 445以上，每80点+1
            return 2 + (total - 205) // 80 + 1
    
    @staticmethod
    def calculate_damage_bonus(strength: int, size: int) -> str:
        """
        根据STR和SIZ计算体格，进而推算伤害加值(DB)
        """
        build = Unit.calculate_build(strength, size)
        
        if build == -2:
            return "-2"
        elif build == -1:
            return "-1"
        elif build == 0:
            return "0"
        elif build == 1:
            return "1d4"
        elif build == 2:
            return "1d6"
        else:
            # 445以上，每80点+1d6
            extra_dice = (build - 2)
            return f"{1 + extra_dice}d6"
    
    
    def take_damage(self, damage: int) -> bool:
        """
        受到伤害
        
        按照COC规则：
        1. 单次伤害 >= 最大HP：立即死亡
        2. 单次伤害 >= 最大HP/2：获得重伤状态，倒地，体质检定
        3. 判定HP是否归零：
           - 有重伤状态且HP归零 → 濒死
           - 无重伤状态且HP归零 → 昏迷
        - HP不计算负值
        - 昏迷或死亡 → 失能
        
        Args:
            damage: 伤害值（护甲减免后）
            
        Returns:
            是否存活
        """
        if damage <= 0:
            return True
        
        # 1. 判定死亡：单次伤害 >= 最大HP
        if damage >= self.max_hp:
            self.is_dead = True
            self.state = UnitState.INCAPACITATED
            self.hp = 0  # HP归零
            # 清除其他状态标记
            self.is_wounded = False
            self.is_unconscious = False
            self.is_dying = False
            self.is_dying_stabilized = False
            _print(f"  {self.name} 受到致命伤害，当场死亡！")
            return False
        
        # 2. 判定重伤：单次伤害 >= 最大HP/2
        if damage >= self.max_hp / 2:
            if not self.is_wounded:
                self.is_wounded = True
                self.is_prone = True  # 重伤导致倒地
                _print(f"  {self.name} 受到重伤！")
                # 需要体质检定
                con_check = self.skill_check("CON")
                if con_check <= SuccessLevel.FAILURE:
                    self.is_unconscious = True
                    self.state = UnitState.INCAPACITATED
                    _print(f"  {self.name} 体质检定失败，陷入昏迷！")
        
        # 3. 计算伤害后的HP（不低于0）
        new_hp = max(0, self.hp - damage)
        self.hp = new_hp
        
        # 4. 判定HP归零的后果
        if self.hp == 0:
            if self.is_wounded:
                # 有重伤状态 → 濒死
                self.is_dying = True
                self.is_unconscious = True
                self.state = UnitState.INCAPACITATED
                _print(f"  {self.name} 陷入濒死状态！")
            else:
                # 无重伤状态 → 昏迷
                self.is_unconscious = True
                self.state = UnitState.INCAPACITATED
                _print(f"  {self.name} HP归零，陷入昏迷！")
        
        return self.is_alive()
 
    
    def can_counter_attack(self, attacker_weapon: Weapon) -> bool:
        """
        判断是否可以反击
        
        Args:
            attacker_weapon: 攻击者的武器
            
        Returns:
            是否可以反击
        """
        # 基础条件：存活、未失能（反击是反应动作，与是否已行动无关）
        if not self.can_act():
            return False
        
        # 必须设置了反击
        if not self.can_counter:
            return False
        
        # 必须被近战武器攻击
        if not attacker_weapon.is_melee():
            return False
        
        # 必须有近战武器（主武器或副武器）
        if not self.weapon.is_melee() and not (self.melee_backup and self.melee_backup.is_melee()):
            return False
        
        return True
    
    def get_counter_weapon(self) -> Weapon:
        """
        获取反击使用的武器
        
        Returns:
            反击武器（优先使用近战主武器，否则使用副武器）
        """
        if self.weapon.is_melee():
            return self.weapon
        elif self.melee_backup and self.melee_backup.is_melee():
            return self.melee_backup
        else:
            return self.weapon  # 理论上不应该到这里
    
    
    def reset_round_state(self):
        """重置回合状态"""
        self.has_acted = False
        self.is_reloading = False
        self.defense_count = 0
        self.is_outnumbered = False
        self.action_count = 0
    
    def use_defense(self):
        """
        使用一次防御（闪避或反击）
        
        反应次数没有上限，但当反应次数超过行动轮数时，
        攻击者获得寡不敌众奖励骰
        """
        self.defense_count += 1
        # 当反应次数超过行动轮数时，陷入寡不敌众状态
        if self.defense_count > self.actions_per_round:
            self.is_outnumbered = True
    
    def use_action(self):
        """
        使用一次行动轮
        """
        self.action_count += 1
        self.has_acted = True
    
    def can_take_action(self) -> bool:
        """
        是否还能进行行动
        
        Returns:
            是否还有剩余行动轮
        """
        return self.action_count < self.actions_per_round and self.can_act()
    
    def get_remaining_actions(self) -> int:
        """
        获取剩余行动轮数
        
        Returns:
            剩余行动轮数
        """
        return self.actions_per_round - self.action_count
    
    def perform_first_aid(self, target: 'Unit') -> bool:
        """
        对目标进行急救
        
        Args:
            target: 急救目标（必须是濒死（危急）状态）
            
        Returns:
            是否急救成功
        """
        if not target.is_dying:
            return False
        
        # 检查是否已经尝试过急救此目标
        if self.name in target.aided_by:
            return False
        
        # 记录尝试
        target.aided_by.add(self.name)
        
        # 进行急救检定
        first_aid_skill = self.skills.get("first_aid", 30)  # 默认急救技能30
        aid_check = self.skill_check("first_aid")
        
        from enums import SuccessLevel
        if aid_check >= SuccessLevel.REGULAR:
            # 急救成功：
            # 1. 移除濒死状态
            target.is_dying = False
            # 2. 改为伤势稳定状态
            target.is_dying_stabilized = True
            target.has_been_aided = True
            # 3. 回复1点HP
            target.hp = 1
            # 4. 保持失能状态（效果同昏迷）
            # target.is_unconscious = True  # 已经是True
            # target.is_wounded = True      # 已经是True
            # target.state = UnitState.INCAPACITATED  # 已经是INCAPACITATED
            _print(f"  {target.name} 急救成功，伤势稳定，HP回复至1")
            return True
        
        return False
    
    def is_player(self) -> bool:
        """是否为玩家方单位"""
        return self.team == Team.PLAYER
    
    def is_enemy(self) -> bool:
        """是否为敌方单位"""
        return self.team == Team.ENEMY
    
    def get_status_description(self) -> str:
        """获取状态描述"""
        if self.is_dead:
            return "死亡"
        
        status_parts = []
        if self.is_wounded:
            status_parts.append("重伤")
        if self.is_dying:
            status_parts.append("濒死")
        elif self.is_dying_stabilized:
            status_parts.append("伤势稳定")
        elif self.is_unconscious:
            status_parts.append("昏迷")
        
        return ",".join(status_parts) if status_parts else "正常"
   
    
    def __repr__(self):
        hp_str = f"{self.hp}/{self.max_hp}"
        status = self.get_status_description()
        team_str = "玩家方" if self.is_player() else "敌方"
        return f"Unit({self.name}, {team_str}, HP:{hp_str}, Status:{status}, Weapon:{self.weapon.name})"
    
    @classmethod
    def from_dict(cls, data: dict, strategy: Optional['Strategy'] = None) -> 'Unit':
        """
        从字典创建单位
        
        Args:
            data: 单位配置字典
            strategy: 战斗策略对象（可选，如果不提供则从配置中读取）
            
        Returns:
            Unit对象
        """
        # 解析属性
        attr_data = data.get("attributes", {})
        attributes = Attributes(
            STR=attr_data.get("STR", 50),
            CON=attr_data.get("CON", 50),
            SIZ=attr_data.get("SIZ", 50),
            DEX=attr_data.get("DEX", 50)
        )
        
        # 解析武器
        weapon_data = data.get("weapon", {})
        weapon = Weapon.from_dict(weapon_data)
        
        # 解析技能并注册属性为技能
        skills = data.get("skills", {}).copy()
        
        # 将属性注册为技能（如果未在技能表中定义）
        if "STR" not in skills:
            skills["STR"] = attributes.STR
        if "CON" not in skills:
            skills["CON"] = attributes.CON
        if "SIZ" not in skills:
            skills["SIZ"] = attributes.SIZ
        if "DEX" not in skills:
            skills["DEX"] = attributes.DEX
        if "dodge" not in skills:
            skills["dodge"] = attributes.DEX // 2
        else:
            skills["dodge"] = max(skills["dodge"], attributes.DEX // 2)
        
        # 自动计算生命值
        hp = (attributes.CON + attributes.SIZ) // 10
        max_hp = hp
        
        # 处理策略：如果未提供则从配置读取
        if strategy is None:
            strategy_type = data.get("strategy", "enemy")
            if strategy_type == "player":
                from strategy import PlayerStrategy
                strategy = PlayerStrategy()
            elif strategy_type == "enemy":
                from strategy import EnemyStrategy
                strategy = EnemyStrategy()
            # 如果是None或其他值，保持strategy=None
        
        return cls(
            name=data.get("name", "未命名"),
            attributes=attributes,
            hp=hp,
            max_hp=max_hp,
            skills=skills,
            weapon=weapon,
            armor=data.get("armor", 0),
            bonus_die=data.get("bonus_die", 0),
            penalty_die=data.get("penalty_die", 0),
            can_counter=data.get("can_counter", False),
            counter_skill=data.get("counter_skill", "fighting"),
            strategy=strategy,
            team=Team.PLAYER if data.get("team", "player") == "player" else Team.ENEMY
        )
