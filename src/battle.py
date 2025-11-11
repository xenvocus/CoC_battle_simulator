"""
战斗模块

管理战斗回合和行动
"""

from abc import ABC, abstractmethod
from typing import Optional, TYPE_CHECKING
from enum import Enum
from dataclasses import dataclass

if TYPE_CHECKING:
    from unit import Unit
    from attack import AttackResult

# 全局打印开关（由Battle初始化时设置）
_VERBOSE = True
_builtin_print = print


def _print(*args, **kwargs):
    """条件打印函数"""
    if _VERBOSE:
        _builtin_print(*args, **kwargs)


class ActionType(Enum):
    """行动类型枚举"""
    STAND_UP = "stand_up"      # 起身
    ATTACK = "attack"          # 攻击
    RELOAD = "reload"          # 装填弹药
    FIRST_AID = "first_aid"    # 急救（待实现）


@dataclass
class ActionResult:
    """
    行动结果
    
    只表示行动已完成，不关心行动的具体效果
    """
    actor_name: str
    action_type: ActionType
    description: str  # 行动描述
    
    def __str__(self):
        return self.description


class Action:
    """
    行动轮管理类
    
    当单位的行动轮开始时，自动判断应执行什么动作并执行
    """
    
    def __init__(self, actor: 'Unit', enemies: list['Unit'], allies: list['Unit']):
        """
        初始化行动
        
        Args:
            actor: 执行行动的单位
            enemies: 敌方单位列表（用于选择目标）
            allies: 友方单位列表（用于急救）
        """
        self.actor = actor
        self.enemies = enemies
        self.allies = allies
    
    def execute(self) -> ActionResult:
        """
        执行行动轮
        
        自动判断优先级：
        1. 如果倒地，先起身
        2. 如果是玩家方且有濒死友方，尝试急救
        3. 如果武器需要装填，装填弹药
        4. 否则使用策略选择目标并攻击
            
        Returns:
            行动结果
        """
        # 1. 检查是否倒地，需要起身
        if self.actor.is_prone:
            return self._stand_up()
        
        # 2. 玩家方检查是否需要急救濒死友方
        from enums import Team
        if self.actor.team == Team.PLAYER and self._has_dying_ally():
            aid_result = self._try_first_aid()
            if aid_result is not None:
                return aid_result
        
        # 3. 检查武器是否需要装填
        if self._needs_reload():
            return self._reload()
        
        # 4. 使用策略选择目标并攻击
        target = None
        if self.actor.strategy:
            target = self.actor.strategy.select_target(self.actor, self.enemies)
        
        if target is None:
            # 没有可攻击的目标
            return ActionResult(
                actor_name=self.actor.name,
                action_type=ActionType.ATTACK,
                description=f"{self.actor.name} 没有可攻击的目标"
            )
        
        return self._attack(target)
    
    def _stand_up(self) -> ActionResult:
        """起身"""
        self.actor.is_prone = False
        self.actor.use_action()  # 记录使用了一次行动轮
        return ActionResult(
            actor_name=self.actor.name,
            action_type=ActionType.STAND_UP,
            description=f"{self.actor.name} 从倒地状态起身"
        )
    
    def _has_dying_ally(self) -> bool:
        """检查是否有濒死的友方单位"""
        return any(ally.is_dying and ally.name not in ally.aided_by for ally in self.allies if ally != self.actor)
    
    def _try_first_aid(self) -> Optional[ActionResult]:
        """尝试急救濒死的友方"""
        # 找到濒死且未被当前单位急救过的友方
        dying_allies = [
            ally for ally in self.allies 
            if ally.is_dying 
            and ally != self.actor
            and self.actor.name not in ally.aided_by
        ]
        
        if not dying_allies:
            return None
        
        # 选择第一个濒死友方进行急救
        target = dying_allies[0]
        success = self.actor.perform_first_aid(target)
        self.actor.use_action()
        
        if success:
            _print(f"  {self.actor.name} 成功急救了 {target.name}！")
            return ActionResult(
                actor_name=self.actor.name,
                action_type=ActionType.FIRST_AID,
                description=f"{self.actor.name} 成功急救了 {target.name}（脱离濒死但仍昏迷）"
            )
        else:
            _print(f"  {self.actor.name} 对 {target.name} 的急救失败")
            return ActionResult(
                actor_name=self.actor.name,
                action_type=ActionType.FIRST_AID,
                description=f"{self.actor.name} 对 {target.name} 的急救失败"
            )
    
    def _needs_reload(self) -> bool:
        """检查是否需要装填弹药"""
        weapon = self.actor.weapon
        if weapon is None:
            return False
        
        # 如果是枪械且弹药为0
        if weapon.is_firearm() and hasattr(weapon, 'current_ammo'):
            return weapon.current_ammo == 0
        
        return False
    
    def _reload(self) -> ActionResult:
        """装填弹药（仅在 _needs_reload() 返回 True 时调用）"""
        weapon = self.actor.weapon
        loaded = weapon.reload()
        self.actor.use_action()  # 记录使用了一次行动轮
        return ActionResult(
            actor_name=self.actor.name,
            action_type=ActionType.RELOAD,
            description=f"{self.actor.name} 为 {weapon.name} 装填了 {loaded} 发弹药"
        )
    
    def _quick_reload_and_shoot(self, target: 'Unit') -> ActionResult:
        """
        快速装填并射击
        
        快速装填1发弹药并立即射击，承受1个惩罚骰
        
        Args:
            target: 目标单位
            
        Returns:
            行动结果
        """
        from attack import Attack
        
        weapon = self.actor.weapon
        loaded = weapon.reload(quick=True)
        
        if loaded == 0:
            # 装填失败（弹匣已满）
            return ActionResult(
                actor_name=self.actor.name,
                action_type=ActionType.RELOAD,
                description=f"{self.actor.name} 的 {weapon.name} 弹匣已满，无法装填"
            )
        
        _print(f"{self.actor.name} 快速装填1发弹药并射击 {target.name}（承受1个惩罚骰）")
        
        # 临时添加惩罚骰
        original_penalty = self.actor.penalty_die
        self.actor.penalty_die += 1
        
        # 创建攻击
        attack = Attack(self.actor, target)
        result = attack.execute()
        
        # 恢复惩罚骰
        self.actor.penalty_die = original_penalty
        
        self.actor.use_action()
        
        return ActionResult(
            actor_name=self.actor.name,
            action_type=ActionType.ATTACK,
            description=result.description
        )
    
    def _attack(self, target: 'Unit') -> ActionResult:
        """执行攻击"""
        from attack import Attack, AttackOutcome
        
        # 检查是否应该使用连发
        use_burst = False
        if self.actor.strategy:
            use_burst = self.actor.strategy.should_use_burst_fire(self.actor, target)
        
        attack = Attack(self.actor, target, is_burst=use_burst)
        attack_result = attack.execute()
        
        self.actor.use_action()  # 记录使用了一次行动轮
        
        # 根据攻击结果结算伤害
        if attack_result.outcome == AttackOutcome.HIT:
            # 攻击命中：对防御者造成伤害
            old_hp = target.hp
            target.take_damage(attack_result.final_damage)
            if attack_result.final_damage > 0:
                _print(f"  {target.name} HP: {old_hp}/{target.max_hp} -> {target.hp}/{target.max_hp}")
        elif attack_result.outcome == AttackOutcome.COUNTERED:
            # 被反击：对攻击者（行动轮主单位）造成反击伤害
            old_hp = self.actor.hp
            self.actor.take_damage(attack_result.final_damage)
            if attack_result.final_damage > 0:
                _print(f"  {self.actor.name} HP: {old_hp}/{self.actor.max_hp} -> {self.actor.hp}/{self.actor.max_hp}")
        # MISS 和 DODGED 不造成伤害，无需处理
        
        # 返回攻击行动的完整描述
        return ActionResult(
            actor_name=self.actor.name,
            action_type=ActionType.ATTACK,
            description=f"{self.actor.name} 对 {target.name} 完成攻击行动\n{attack_result.description}"
        )


class BattleResult(Enum):
    """战斗结果枚举"""
    PLAYER_WIN = "player_win"  # 玩家方获胜
    ENEMY_WIN = "enemy_win"    # 敌方获胜
    DRAW = "draw"              # 平局（双方全灭）
    ONGOING = "ongoing"        # 战斗进行中


@dataclass
class RoundResult:
    """回合结果"""
    round_number: int
    battle_result: BattleResult
    action_results: list[ActionResult]  # 本回合的所有行动结果
    description: str
    
    def __str__(self):
        return self.description


class Round:
    """
    回合管理类
    
    管理一个回合内所有单位的行动轮执行
    """
    
    def __init__(self, round_number: int, players: list['Unit'], enemies: list['Unit'], initiative_order: list['Unit']):
        """
        初始化回合
        
        Args:
            round_number: 回合编号
            players: 玩家方单位列表
            enemies: 敌方单位列表
            initiative_order: 行动顺序（已按敏捷排序）
        """
        self.round_number = round_number
        self.players = players
        self.enemies = enemies
        self.initiative_order = initiative_order
        self.action_results = []
    
    def execute(self) -> RoundResult:
        """
        执行回合
        
        Returns:
            回合结果
        """
        _print(f"\n{'='*50}")
        _print(f"第 {self.round_number} 回合开始")
        _print(f"{'='*50}")
        
        # 回合开始时显示所有单位血量和状态
        _print("\n【当前状态】")
        _print("玩家方:")
        for unit in self.players:
            if unit.is_alive():
                status = unit.get_status_description()
                _print(f"  {unit.name}: HP={unit.hp}/{unit.max_hp}, 状态={status}")
        _print("敌方:")
        for unit in self.enemies:
            if unit.is_alive():
                status = unit.get_status_description()
                _print(f"  {unit.name}: HP={unit.hp}/{unit.max_hp}, 状态={status}")
        
        # 回合开始时重置所有单位的回合状态
        for unit in self.initiative_order:
            unit.reset_round_state()
        
        # 检查初始胜利条件
        result = self._check_victory()
        if result != BattleResult.ONGOING:
            return self._create_result(result)
        
        # 筛选当前存活且未失能的单位
        active_units = [u for u in self.initiative_order if u.is_alive() and u.can_act()]
        
        # 执行每个单位的行动轮
        i = 0
        while i < len(active_units):
            actor = active_units[i]
            
            # 获取该单位的所有行动轮次数
            actions_count = actor.actions_per_round
            
            _print(f"\n--- {actor.name} 的行动轮 (共{actions_count}次行动) ---")
            
            # 连续执行该单位的所有行动轮
            for action_idx in range(actions_count):
                if not actor.can_take_action():
                    break
                
                _print(f"\n{actor.name} 第 {action_idx + 1}/{actions_count} 次行动:")
                
                # 确定敌方和友方单位列表
                if actor in self.players:
                    enemy_list = self.enemies
                    ally_list = self.players
                else:
                    enemy_list = self.players
                    ally_list = self.enemies
                
                # 创建并执行行动
                action = Action(actor, enemy_list, ally_list)
                action_result = action.execute()
                self.action_results.append(action_result)
                
                _print(f"  {action_result.description}")
                
                # 每次行动后检查胜利条件
                result = self._check_victory()
                if result != BattleResult.ONGOING:
                    return self._create_result(result)
                
                # 更新后续行动序列（移除死亡或失能的单位）
                active_units = [u for u in self.initiative_order if u.is_alive() and u.can_act()]
                
                # 重新计算当前单位在序列中的位置
                if actor in active_units:
                    i = active_units.index(actor)
                else:
                    # 当前单位已失能，不需要继续其行动
                    i -= 1  # 因为后面会 i += 1，这里抵消
                    break
            
            i += 1
        
        # 回合结束时，濒死（危急）单位进行体质检定
        self._process_dying_units()
        
        # 回合结束后检查胜利条件
        result = self._check_victory()
        if result != BattleResult.ONGOING:
            return self._create_result(result)
        
        # 回合结束
        _print(f"\n{'='*50}")
        _print(f"第 {self.round_number} 回合结束")
        _print(f"{'='*50}")
        
        return self._create_result(BattleResult.ONGOING)
    
    def _process_dying_units(self):
        """
        处理濒死单位的体质检定
        
        在每个回合结束时调用
        伤势稳定的单位不需要检定
        """
        # 只处理濒死状态的单位（不包括伤势稳定）
        dying_units = [u for u in self.initiative_order if u.is_alive() and u.is_dying and not u.is_dying_stabilized]
        
        if dying_units:
            _print("\n--- 濒死单位体质检定 ---")
            
        for unit in dying_units:
            # 进行体质检定
            from dice import Dice
            from enums import SuccessLevel
            
            con_value = unit.attributes.CON
            d100_result = Dice.roll_d100(bonus=unit.bonus_die, penalty=unit.penalty_die)
            roll = d100_result.result
            
            from unit import evaluate_success
            con_check = evaluate_success(roll, con_value)
            
            roll_desc = d100_result.get_description()
            _print(f"{unit.name} CON检定: {roll_desc}/{con_value} -> {con_check.name}")
            
            if con_check <= SuccessLevel.FAILURE:
                # 检定失败，立即死亡
                unit.is_dead = True
                from enums import UnitState
                unit.state = UnitState.INCAPACITATED
                unit.is_dying = False
                unit.is_dying_stabilized = False
                unit.is_unconscious = False
                unit.is_wounded = False
                _print(f"  {unit.name} 体质检定失败，死亡！")
            else:
                _print(f"  {unit.name} 体质检定成功，继续存活")
    
    def _check_victory(self) -> BattleResult:
        """
        检查胜利条件
        
        一方全部死亡或失能则判定失败
        
        Returns:
            战斗结果
        """
        players_can_fight = any(u.is_alive() and u.can_act() for u in self.players)
        enemies_can_fight = any(u.is_alive() and u.can_act() for u in self.enemies)
        
        if not players_can_fight and not enemies_can_fight:
            return BattleResult.DRAW
        elif not players_can_fight:
            return BattleResult.ENEMY_WIN
        elif not enemies_can_fight:
            return BattleResult.PLAYER_WIN
        else:
            return BattleResult.ONGOING
    
    def _create_result(self, battle_result: BattleResult) -> RoundResult:
        """
        创建回合结果
        
        Args:
            battle_result: 战斗结果
            
        Returns:
            回合结果
        """
        if battle_result == BattleResult.PLAYER_WIN:
            description = f"第 {self.round_number} 回合结束 - 玩家方获胜！"
        elif battle_result == BattleResult.ENEMY_WIN:
            description = f"第 {self.round_number} 回合结束 - 敌方获胜！"
        elif battle_result == BattleResult.DRAW:
            description = f"第 {self.round_number} 回合结束 - 平局！"
        else:
            description = f"第 {self.round_number} 回合结束 - 战斗继续"
        
        return RoundResult(
            round_number=self.round_number,
            battle_result=battle_result,
            action_results=self.action_results,
            description=description
        )


class Battle:
    """
    战斗轮管理类
    
    管理整个战斗的流程，包括初始化、回合管理等
    """
    
    def __init__(self, players: list['Unit'], enemies: list['Unit'], max_rounds: int = 100, verbose: bool = True):
        """
        初始化战斗
        
        Args:
            players: 玩家方单位列表
            enemies: 敌方单位列表
            max_rounds: 最大回合数（防止无限循环）
            verbose: 是否打印战斗过程
        """
        self.players = players
        self.enemies = enemies
        self.max_rounds = max_rounds
        self.current_round = 0
        self.round_results = []
        self.verbose = verbose
        
        # 设置全局打印开关（通过模块级变量）
        import battle
        battle._VERBOSE = verbose
        
        # 根据敏捷从大到小创建行动序列，同DEX按战斗技能高低排序
        all_units = players + enemies
        def sort_key(u):
            # 获取单位的战斗技能值（使用主武器对应的技能）
            if u.weapon.is_melee():
                combat_skill = u.skills.get("fighting", 0)
            elif u.weapon.is_firearm():
                combat_skill = u.skills.get("firearms", 0)
            else:
                combat_skill = u.skills.get("throw", 0)
            # 返回(DEX, 战斗技能)，都是从高到低
            return (u.attributes.DEX, combat_skill)
        
        self.initiative_order = sorted(all_units, key=sort_key, reverse=True)
        
        if self.verbose:
            _print(f"\n{'#'*50}")
            _print("战斗开始！")
            _print(f"{'#'*50}")
            
            _print("\n玩家方：")
            for unit in players:
                _print(f"  {unit.name}: HP {unit.hp}/{unit.max_hp}")
            
            _print("\n敌方：")
            for unit in enemies:
                _print(f"  {unit.name}: HP {unit.hp}/{unit.max_hp}")
            
            _print("\n行动顺序（按敏捷排序）：")
            for i, unit in enumerate(self.initiative_order, 1):
                team = "玩家方" if unit in players else "敌方"
                _print(f"  {i}. {unit.name} ({team}, DEX={unit.attributes.DEX})")
    
    def execute(self) -> BattleResult:
        """
        执行战斗
        
        Returns:
            战斗结果
        """
        while self.current_round < self.max_rounds:
            self.current_round += 1
            
            # 创建并执行回合
            round_obj = Round(self.current_round, self.players, self.enemies, self.initiative_order)
            round_result = round_obj.execute()
            self.round_results.append(round_result)
            
            # 检查战斗是否结束
            if round_result.battle_result != BattleResult.ONGOING:
                self._print_final_result(round_result.battle_result)
                return round_result.battle_result
        
        # 达到最大回合数
        _print(f"\n战斗达到最大回合数 {self.max_rounds}，判定为平局")
        return BattleResult.DRAW
    
    def _print_final_result(self, result: BattleResult):
        """打印最终战斗结果"""
        _print(f"\n{'#'*50}")
        _print("战斗结束！")
        _print(f"{'#'*50}")
        
        if result == BattleResult.PLAYER_WIN:
            _print("\n*** 玩家方获胜！ ***")
            _print("\n存活单位：")
            for unit in self.players:
                if unit.is_alive():
                    _print(f"  - {unit.name}: HP {unit.hp}/{unit.max_hp}")
        elif result == BattleResult.ENEMY_WIN:
            _print("\n*** 敌方获胜！ ***")
            _print("\n存活单位：")
            for unit in self.enemies:
                if unit.is_alive():
                    _print(f"  - {unit.name}: HP {unit.hp}/{unit.max_hp}")
        elif result == BattleResult.DRAW:
            _print("\n*** 平局！双方全灭 ***")
        
        _print(f"\n总回合数: {self.current_round}")
        _print(f"{'#'*50}\n")
