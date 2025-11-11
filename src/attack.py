"""
战斗模块

定义攻击行为和战斗逻辑
"""

from typing import Tuple, Optional
from dataclasses import dataclass
from enum import Enum
from dice import Dice, DiceResult
from enums import SuccessLevel
from weapon import Weapon
from unit import Unit


_builtin_print = print


def _print(*args, **kwargs):
    """条件打印函数 - 从battle模块导入verbose状态"""
    import battle
    if battle._VERBOSE:
        _builtin_print(*args, **kwargs)


class AttackOutcome(Enum):
    """攻击结果状态枚举"""
    MISS = "miss"           # 攻击未命中
    HIT = "hit"             # 攻击命中
    DODGED = "dodged"       # 被闪避
    COUNTERED = "countered" # 被反击成功


@dataclass
class AttackResult:
    """
    攻击结果
    
    根据 outcome 判断伤害目标：
    - HIT: damage/final_damage 是对 defender 的伤害
    - COUNTERED: damage/final_damage 是对 attacker 的反击伤害
    - MISS/DODGED: 无伤害
    """
    attacker_name: str
    defender_name: str
    outcome: AttackOutcome  # 攻击结果状态
    damage: int  # 护甲减免前的伤害
    damage_detail: str  # 伤害计算详情
    final_damage: int  # 护甲减免后的实际伤害
    description: str = ""  # 完整的战斗描述
    
    def __str__(self):
        return self.description


class DamageCalculator:
    """伤害计算器 - 纯静态方法，负责伤害计算"""
    
    @staticmethod
    def calculate_damage(
        weapon: Weapon,
        success_level: SuccessLevel,
        attacker_str: int,
        attacker_siz: int
    ) -> Tuple[int, str]:
        """
        计算攻击伤害
        
        Args:
            weapon: 武器对象
            success_level: 攻击成功等级
            attacker_str: 攻击者力量
            attacker_siz: 攻击者体型
            
        Returns:
            (伤害值, 详细描述)
        """
        if success_level <= SuccessLevel.FAILURE:
            return 0, "失败，无伤害"
        
        # 导入Unit类计算伤害加值（避免循环导入）
        from unit import Unit
        damage_bonus_str = Unit.calculate_damage_bonus(attacker_str, attacker_siz)
        
        # 解析武器伤害公式
        base_damage, db_multiplier = weapon.parse_damage_formula()
        
        # 构建完整伤害表达式
        if db_multiplier is not None:
            # 武器伤害中包含DB
            if damage_bonus_str == "0":
                # DB为0，直接使用基础伤害
                damage_expr = base_damage if base_damage != "0" else "0"
            elif damage_bonus_str.startswith("-"):
                # DB为负数
                damage_expr = f"{base_damage}{damage_bonus_str}" if base_damage != "0" else damage_bonus_str
            else:
                # 计算实际DB
                if db_multiplier == "0.5":
                    # 1/2DB - 需要计算一半的DB
                    if damage_bonus_str in ["-2", "-1"]:
                        # 负数DB的一半
                        half_db_value = int(damage_bonus_str) // 2
                        actual_db = str(half_db_value)
                    else:
                        # 骰子形式的DB（如1d4），取一半期望值的整数部分作为固定值
                        # 简化处理：1d4->+1, 1d6->+2, 2d6->+4
                        dice_match = damage_bonus_str.split('d')
                        if len(dice_match) == 2:
                            num_dice = int(dice_match[0])
                            dice_size = int(dice_match[1])
                            expected = num_dice * (dice_size + 1) // 2
                            half_expected = expected // 2
                            actual_db = f"+{half_expected}" if half_expected > 0 else "0"
                        else:
                            actual_db = "+1"  # 默认值
                else:
                    # 全DB
                    actual_db = f"+{damage_bonus_str}" if not damage_bonus_str.startswith("-") else damage_bonus_str
                
                # 组合表达式
                if base_damage == "0":
                    damage_expr = actual_db.lstrip("+")
                else:
                    damage_expr = f"{base_damage}{actual_db}"
        else:
            # 武器伤害中不包含DB（如远程武器）
            damage_expr = base_damage
        
        # 根据成功等级计算伤害
        if success_level == SuccessLevel.CRITICAL:
            # 大成功：全额极限成功伤害
            if weapon.impale:
                # 贯穿武器：最大伤害 + 额外伤害的最大值（额外伤害只用基础骰，不含DB）
                max_damage = Dice.get_max_value(damage_expr)
                extra_max = Dice.get_max_value(base_damage)
                total = max_damage + extra_max
                detail = f"大成功(贯穿武器)：{damage_expr}取最大值{max_damage}点 + {base_damage}额外最大值{extra_max}点 = {total}点"
                return total, detail
            else:
                # 钝器：最大伤害
                max_val = Dice.get_max_value(damage_expr)
                detail = f"大成功(钝器)：{damage_expr}取最大值 = {max_val}点"
                return max_val, detail
        
        elif success_level == SuccessLevel.EXTREME:
            # 极限成功
            if weapon.impale:
                # 贯穿武器：最大伤害 + 额外一次伤害骰（额外伤害只用基础骰，不含DB）
                max_damage = Dice.get_max_value(damage_expr)
                extra_result = Dice.roll_expression(base_damage)
                total = max_damage + extra_result.total
                detail = f"极限成功(贯穿武器)：{damage_expr}取最大值{max_damage}点 + {base_damage}额外伤害({extra_result.format_readable()})点 = {total}点"
                return total, detail
            else:
                # 钝器：最大伤害
                max_val = Dice.get_max_value(damage_expr)
                detail = f"极限成功(钝器)：{damage_expr}取最大值 = {max_val}点"
                return max_val, detail
        
        else:
            # 常规成功或困难成功：正常投掷
            result = Dice.roll_expression(damage_expr)
            detail = f"{damage_expr} ({result.format_readable()})点"
            return result.total, detail


class Attack:
    """攻击行动 - 表示一次完整的攻击行为"""
    
    def __init__(self, attacker: Unit, defender: Unit, is_burst: bool = False):
        """
        初始化攻击
        
        Args:
            attacker: 攻击者
            defender: 被攻击者
            is_burst: 是否为连发攻击
        """
        self.attacker = attacker
        self.defender = defender
        self.is_burst = is_burst
        self.weapon = attacker.weapon
    
    def get_attack_skill_name(self) -> str:
        """获取攻击使用的技能名"""
        if self.weapon.is_firearm():
            return "firearms"
        elif self.weapon.is_ranged():
            return "throw"
        else:
            return "fighting"
    
    def execute(self) -> AttackResult:
        """
        执行攻击
        
        Returns:
            攻击结果
        """
        # 如果是连发，使用特殊的连发处理逻辑
        if self.is_burst:
            return self._execute_burst_fire()
        
        # 1. 攻击者投掷攻击检定
        skill_name = self.get_attack_skill_name()
        skill_value = self.attacker.skills.get(skill_name, 5)
        
        # 计算奖惩骰
        bonus = self.attacker.bonus_die
        penalty = self.attacker.penalty_die
        
        # 寡不敌众规则：如果是近战攻击且防御者已陷入寡不敌众，攻击者获得奖励骰
        if self.weapon.is_melee() and self.defender.is_outnumbered:
            bonus += 1
            _print(f"  {self.defender.name} 陷入寡不敌众，{self.attacker.name} 获得奖励骰！")
        
        d100_result = Dice.roll_d100(bonus=bonus, penalty=penalty)
        attack_roll = d100_result.result
        
        from unit import evaluate_success
        attack_success = evaluate_success(attack_roll, skill_value)
        
        if not self.is_burst:
            _print(f"{self.attacker.name} 使用 {self.weapon.name} 攻击 {self.defender.name}")
        roll_desc = d100_result.get_description()
        _print(f"  {self.attacker.name} 攻击检定: {roll_desc}/{skill_value} -> {attack_success.name}")
        
        # 消耗弹药（单发射击）
        if self.weapon.is_firearm() and not self.is_burst:
            if not self.weapon.consume_ammo(1):
                _print(f"  警告：弹药不足！")
        
        # 2. 检查攻击类型，决定是否允许反应
        # 枪械：无法闪避或反击，直接判定结果
        # 远程武器（投掷）：只能闪避，不能反击
        # 近战武器：可以闪避或反击
        
        if self.weapon.is_firearm():
            # 枪械攻击：无法闪避或反击，不消耗防御次数，不掷骰
            _print(f"  枪械攻击无法反应")
            # 直接根据攻击检定结果判断
            if attack_success == SuccessLevel.FUMBLE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="大失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击大失败！"
                )
            elif attack_success == SuccessLevel.FAILURE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="攻击失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击失败"
                )
            else:
                # 攻击成功，直接命中
                return self._resolve_direct_hit(attack_success)
        
        # 3. 非枪械攻击：允许反应
        # 被攻击者选择反应（无论攻击是否成功）
        if self.defender.strategy:
            reaction = self.defender.strategy.reaction(self.defender, self.attacker)
        else:
            # 默认闪避
            reaction = "dodge"
        
        # 远程武器（投掷）不能被反击，只能闪避
        if self.weapon.is_ranged() and reaction == "counter":
            _print(f"  {self.defender.name} 选择反击，但远程武器无法反击，改为闪避")
            reaction = "dodge"
        
        _print(f"  {self.defender.name} 选择: {reaction}")
        
        # 重要：选择反应的时候就消耗反应次数（无论攻击检定结果和反应检定结果如何）
        if reaction in ["dodge", "counter"]:
            self.defender.use_defense()
        
        # 4. 执行防御检定（无论攻击是否成功，防御方都要检定）
        if reaction == "dodge":
            return self._resolve_with_dodge(attack_success)
        elif reaction == "counter":
            return self._resolve_with_counter(attack_success)
        else:
            # 无反应
            # 判断攻击是否成功
            if attack_success == SuccessLevel.FUMBLE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="大失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击大失败！"
                )
            elif attack_success == SuccessLevel.FAILURE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="攻击失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击失败"
                )
            else:
                # 无反应且攻击成功，直接命中
                return self._resolve_direct_hit(attack_success)
    
    def _resolve_with_dodge(self, attack_success: SuccessLevel) -> AttackResult:
        """解决闪避对抗"""
        # 被攻击者投掷闪避
        dodge_skill = self.defender.skills.get("dodge", self.defender.attributes.DEX // 2)
        d100_result = Dice.roll_d100(
            bonus=self.defender.bonus_die,
            penalty=self.defender.penalty_die
        )
        dodge_roll = d100_result.result
        
        from unit import evaluate_success
        dodge_success = evaluate_success(dodge_roll, dodge_skill)
        
        roll_desc = d100_result.get_description()
        _print(f"  {self.defender.name} 闪避检定: {roll_desc}/{dodge_skill} -> {dodge_success.name}")
        
        # 先检查攻击是否成功
        if attack_success == SuccessLevel.FUMBLE:
            # 攻击大失败，无论闪避如何都不命中
            return AttackResult(
                attacker_name=self.attacker.name,
                defender_name=self.defender.name,
                outcome=AttackOutcome.MISS,
                damage=0,
                damage_detail="攻击大失败",
                final_damage=0,
                description=f"{self.attacker.name} 攻击大失败！"
            )
        elif attack_success == SuccessLevel.FAILURE:
            # 攻击失败，无论闪避如何都不命中
            return AttackResult(
                attacker_name=self.attacker.name,
                defender_name=self.defender.name,
                outcome=AttackOutcome.MISS,
                damage=0,
                damage_detail="攻击失败",
                final_damage=0,
                description=f"{self.attacker.name} 攻击失败"
            )
        
        # 攻击成功，进行对抗判定
        if dodge_success > attack_success:
            # 闪避成功
            return AttackResult(
                attacker_name=self.attacker.name,
                defender_name=self.defender.name,
                outcome=AttackOutcome.DODGED,
                damage=0,
                damage_detail="闪避成功",
                final_damage=0,
                description=f"{self.defender.name} 成功闪避了 {self.attacker.name} 的攻击！"
            )
        else:
            # 闪避失败，攻击命中
            return self._calculate_hit_result(attack_success)
    
    def _resolve_with_counter(self, attack_success: SuccessLevel) -> AttackResult:
        """解决反击对抗"""
        # 被攻击者投掷反击
        counter_skill_name = self.defender.counter_skill or "fighting"
        counter_skill = self.defender.skills.get(counter_skill_name, 5)
        d100_result = Dice.roll_d100(
            bonus=self.defender.bonus_die,
            penalty=self.defender.penalty_die
        )
        counter_roll = d100_result.result
        
        from unit import evaluate_success
        counter_success = evaluate_success(counter_roll, counter_skill)
        
        roll_desc = d100_result.get_description()
        _print(f"  {self.defender.name} 反击检定: {roll_desc}/{counter_skill} -> {counter_success.name}")
        
        # 关键：对抗判定 - 反击成功等级必须高于攻击成功等级
        # 即使攻击失败，如果反击成功（反击成功 > 攻击失败），反击者也能造成伤害
        if counter_success > attack_success:
            # 反击成功：格挡成功并对原攻击者造成反击伤害
            # 反击伤害：使用反击者的近战武器（主武器或副武器）
            counter_weapon = self.defender.get_counter_weapon()
            counter_damage, counter_detail = DamageCalculator.calculate_damage(
                counter_weapon,
                SuccessLevel.REGULAR,  # 反击伤害按普通成功计算
                self.defender.attributes.STR,
                self.defender.attributes.SIZ
            )
            
            # 应用原攻击者的护甲减免
            final_counter_damage = max(0, counter_damage - self.attacker.armor)
            
            armor_desc = ""
            if self.attacker.armor > 0:
                armor_desc = f" (护甲减免{self.attacker.armor}点)"
            
            description = (
                f"{self.defender.name} 成功反击！格挡了 {self.attacker.name} 的攻击并反击造成伤害！\n"
                f"  反击伤害: {counter_damage}点{armor_desc} -> 实际伤害: {final_counter_damage}点\n"
                f"  {counter_detail}"
            )
            
            _print(f"  反击成功！对 {self.attacker.name} 造成 {final_counter_damage} 点伤害")
            
            return AttackResult(
                attacker_name=self.attacker.name,
                defender_name=self.defender.name,
                outcome=AttackOutcome.COUNTERED,
                damage=counter_damage,  # 反击伤害
                damage_detail=counter_detail,
                final_damage=final_counter_damage,
                description=description
            )
        else:
            # 反击失败
            # 如果攻击本身也失败，则无伤害
            if attack_success == SuccessLevel.FUMBLE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="攻击大失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击大失败！"
                )
            elif attack_success == SuccessLevel.FAILURE:
                return AttackResult(
                    attacker_name=self.attacker.name,
                    defender_name=self.defender.name,
                    outcome=AttackOutcome.MISS,
                    damage=0,
                    damage_detail="攻击失败",
                    final_damage=0,
                    description=f"{self.attacker.name} 攻击失败"
                )
            else:
                # 攻击成功但反击失败，攻击命中
                return self._calculate_hit_result(attack_success)
    
    def _resolve_direct_hit(self, attack_success: SuccessLevel) -> AttackResult:
        """无防御的直接命中"""
        return self._calculate_hit_result(attack_success)
    
    def _calculate_hit_result(self, attack_success: SuccessLevel) -> AttackResult:
        """计算命中后的伤害结果"""
        # 计算伤害
        damage, damage_detail = DamageCalculator.calculate_damage(
            self.weapon,
            attack_success,
            self.attacker.attributes.STR,
            self.attacker.attributes.SIZ
        )
        
        # 应用护甲减免
        final_damage = max(0, damage - self.defender.armor)
        
        # 构建描述
        armor_desc = ""
        if self.defender.armor > 0:
            armor_desc = f" (护甲减免{self.defender.armor}点)"
        
        description = (
            f"{self.attacker.name} 击中 {self.defender.name}！\n"
            f"  造成伤害: {damage}点{armor_desc} -> 实际伤害: {final_damage}点\n"
            f"  {damage_detail}"
        )
        
        _print(f"  命中！造成 {final_damage} 点伤害")
        
        return AttackResult(
            attacker_name=self.attacker.name,
            defender_name=self.defender.name,
            outcome=AttackOutcome.HIT,
            damage=damage,
            damage_detail=damage_detail,
            final_damage=final_damage,
            description=description
        )
    
    def _execute_burst_fire(self) -> AttackResult:
        """
        执行连发攻击
        
        连发规则：
        - 第1发：无惩罚骰
        - 第2发：+1惩罚骰
        - 第3发：+2惩罚骰
        - 每发分别掷骰判定
        
        Returns:
            合并后的攻击结果（记录总伤害）
        """
        max_shots = self.weapon.get_max_burst_shots()
        _print(f"{self.attacker.name} 使用 {self.weapon.name} 连发攻击 {self.defender.name}（{max_shots}发）")
        
        # 消耗子弹
        if self.weapon.magazine is not None:
            self.weapon.current_ammo = max(0, self.weapon.current_ammo - max_shots)
        
        skill_name = self.get_attack_skill_name()
        skill_value = self.attacker.skills.get(skill_name, 5)
        
        total_damage = 0
        total_final_damage = 0
        hit_count = 0
        damage_details = []
        
        from unit import evaluate_success
        
        # 逐发射击
        for shot_num in range(1, max_shots + 1):
            # 计算本发的惩罚骰数量
            penalty_dice = min(shot_num - 1, 2)  # 第1发0个，第2发1个，第3发2个
            
            # 计算总惩罚骰（加上单位自身的）
            total_penalty = self.attacker.penalty_die + penalty_dice
            
            # 投掷攻击检定
            d100_result = Dice.roll_d100(
                bonus=self.attacker.bonus_die,
                penalty=total_penalty
            )
            attack_roll = d100_result.result
            attack_success = evaluate_success(attack_roll, skill_value)
            
            roll_desc = d100_result.get_description()
            _print(f"  第{shot_num}发 (惩罚骰×{penalty_dice}): {roll_desc}/{skill_value} -> {attack_success.name}")
            
            # 判断是否命中
            if attack_success >= SuccessLevel.REGULAR:
                # 命中，计算伤害
                damage, damage_detail = DamageCalculator.calculate_damage(
                    self.weapon,
                    attack_success,
                    self.attacker.attributes.STR,
                    self.attacker.attributes.SIZ
                )
                
                # 应用护甲减免
                final_damage = max(0, damage - self.defender.armor)
                
                total_damage += damage
                total_final_damage += final_damage
                hit_count += 1
                
                damage_details.append(f"第{shot_num}发命中: {damage}点 -> {final_damage}点")
                _print(f"    命中！造成 {final_damage} 点伤害")
            else:
                _print(f"    未命中")
        
        # 构建结果描述
        if hit_count > 0:
            armor_desc = ""
            if self.defender.armor > 0:
                armor_desc = f" (护甲减免{self.defender.armor}点/发)"
            
            description = (
                f"{self.attacker.name} 连发{max_shots}发，命中{hit_count}发！\n"
                f"  总伤害: {total_damage}点{armor_desc} -> 实际总伤害: {total_final_damage}点\n"
            )
            for detail in damage_details:
                description += f"  {detail}\n"
            
            outcome = AttackOutcome.HIT
        else:
            description = f"{self.attacker.name} 连发{max_shots}发，全部未命中！"
            outcome = AttackOutcome.MISS
        
        return AttackResult(
            attacker_name=self.attacker.name,
            defender_name=self.defender.name,
            outcome=outcome,
            damage=total_damage,
            damage_detail=f"连发{max_shots}发，命中{hit_count}发",
            final_damage=total_final_damage,
            description=description
        )


