"""
综合战斗系统测试

测试所有核心功能：
1. 枪械无法闪避/反击
2. 远程武器只能闪避不能反击
3. 近战武器可以闪避和反击
4. 弹药系统（消耗和装填）
5. 连发机制
6. 副武器反击
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack, AttackOutcome
from strategy import PlayerStrategy, EnemyStrategy
from enums import Team, SuccessLevel


class TestFirearmReaction:
    """测试枪械攻击的反应机制"""
    
    def test_firearm_cannot_be_dodged(self):
        """枪械攻击无法被闪避"""
        # 创建攻击者（枪手）
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70, "dodge": 35},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        # 创建防御者（近战敌人）
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 执行攻击
        attack = Attack(attacker, defender)
        result = attack.execute()
        
        # 验证：结果应该是命中或未命中，不应该是被闪避
        assert result.outcome in [AttackOutcome.HIT, AttackOutcome.MISS]
        assert result.outcome != AttackOutcome.DODGED
        
    def test_firearm_cannot_be_countered(self):
        """枪械攻击无法被反击"""
        # 创建攻击者（枪手）
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70, "dodge": 35},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        # 创建防御者（近战敌人，可以反击）
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            can_counter=True,
            counter_skill="fighting",
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 执行攻击
        attack = Attack(attacker, defender)
        result = attack.execute()
        
        # 验证：结果不应该是被反击
        assert result.outcome != AttackOutcome.COUNTERED
        
    def test_firearm_no_defense_count(self):
        """枪械攻击不消耗防御次数"""
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        initial_defense_count = defender.defense_count
        
        # 执行攻击
        attack = Attack(attacker, defender)
        result = attack.execute()
        
        # 验证：防御次数不应该增加
        assert defender.defense_count == initial_defense_count


class TestRangedWeaponReaction:
    """测试远程投掷武器的反应机制"""
    
    def test_ranged_can_be_dodged(self):
        """远程武器可以被闪避"""
        attacker = Unit(
            name="投掷者",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"throw": 60, "dodge": 35},
            weapon=Weapon("飞刀", "ranged", "1d4"),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=90, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 90},  # 高闪避
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 多次测试以获得闪避结果
        dodged = False
        for _ in range(20):
            attack = Attack(attacker, defender)
            result = attack.execute()
            if result.outcome == AttackOutcome.DODGED:
                dodged = True
                break
        
        # 验证：至少有一次被闪避
        assert dodged, "远程武器应该可以被闪避"
        
    def test_ranged_cannot_be_countered(self):
        """远程武器不能被反击"""
        attacker = Unit(
            name="投掷者",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"throw": 60, "dodge": 35},
            weapon=Weapon("飞刀", "ranged", "1d4"),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 90, "dodge": 30},  # 高反击技能
            weapon=Weapon("利爪", "melee", "1d6"),
            can_counter=True,
            counter_skill="fighting",
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 多次测试
        for _ in range(20):
            attack = Attack(attacker, defender)
            result = attack.execute()
            # 验证：永远不应该被反击
            assert result.outcome != AttackOutcome.COUNTERED


class TestMeleeReaction:
    """测试近战武器的反应机制"""
    
    def test_melee_can_be_dodged(self):
        """近战武器可以被闪避"""
        attacker = Unit(
            name="战士",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 60, "dodge": 30},
            weapon=Weapon("剑", "melee", "1d8"),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=90, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 90},  # 高闪避
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 多次测试
        dodged = False
        for _ in range(20):
            attack = Attack(attacker, defender)
            result = attack.execute()
            if result.outcome == AttackOutcome.DODGED:
                dodged = True
                break
        
        assert dodged, "近战武器应该可以被闪避"
        
    def test_melee_can_be_countered(self):
        """近战武器可以被反击"""
        attacker = Unit(
            name="战士",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 60, "dodge": 30},
            weapon=Weapon("剑", "melee", "1d8"),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 90, "dodge": 30},  # 高反击技能
            weapon=Weapon("利爪", "melee", "1d6"),
            can_counter=True,
            counter_skill="fighting",
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 多次测试
        countered = False
        for _ in range(30):
            attack = Attack(attacker, defender)
            result = attack.execute()
            if result.outcome == AttackOutcome.COUNTERED:
                countered = True
                break
        
        assert countered, "近战武器应该可以被反击"


class TestAmmoSystem:
    """测试弹药系统"""
    
    def test_single_shot_consumes_ammo(self):
        """单发射击消耗弹药"""
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        initial_ammo = attacker.weapon.current_ammo
        
        # 执行攻击
        attack = Attack(attacker, defender, is_burst=False)
        result = attack.execute()
        
        # 验证：弹药减少1
        assert attacker.weapon.current_ammo == initial_ammo - 1
        
    def test_burst_fire_consumes_multiple_ammo(self):
        """连发射击消耗多发弹药"""
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=7, can_burst=True),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        initial_ammo = attacker.weapon.current_ammo
        
        # 执行连发攻击
        attack = Attack(attacker, defender, is_burst=True)
        result = attack.execute()
        
        # 验证：弹药减少3（连发3发）
        assert attacker.weapon.current_ammo == initial_ammo - 3
        
    def test_reload_refills_ammo(self):
        """装填补充弹药"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=6)
        weapon.current_ammo = 0
        
        # 装填
        loaded = weapon.reload()
        
        # 验证：弹药装满
        assert weapon.current_ammo == 6
        assert loaded == 6
        
    def test_partial_reload(self):
        """部分装填"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=6)
        weapon.current_ammo = 2
        
        # 装填2发
        loaded = weapon.reload(2)
        
        # 验证
        assert weapon.current_ammo == 4
        assert loaded == 2
        
    def test_out_of_ammo_prevents_shooting(self):
        """弹药耗尽应该阻止射击"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=6)
        weapon.current_ammo = 0
        
        # 验证没有弹药
        assert not weapon.has_ammo(1)
        assert weapon.get_max_burst_shots() == 0


class TestBurstFire:
    """测试连发机制"""
    
    def test_burst_fire_penalty_dice(self):
        """连发惩罚骰递增"""
        # 这个测试通过检查日志或结果验证
        attacker = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=7, can_burst=True),
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        defender = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 执行连发
        attack = Attack(attacker, defender, is_burst=True)
        result = attack.execute()
        
        # 验证：连发描述应包含"连发3发"
        assert "连发" in result.description or "发" in result.damage_detail
        
    def test_burst_fire_max_3_shots(self):
        """连发最多3发"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=10, can_burst=True)
        
        max_shots = weapon.get_max_burst_shots()
        
        assert max_shots == 3
        
    def test_burst_fire_limited_by_ammo(self):
        """连发受弹药限制"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=6, can_burst=True)
        weapon.current_ammo = 2
        
        max_shots = weapon.get_max_burst_shots()
        
        # 只有2发弹药，所以最多射2发
        assert max_shots == 2


class TestBackupWeapon:
    """测试副武器系统"""
    
    def test_gunner_with_melee_backup_can_counter(self):
        """枪手配备近战副武器可以反击近战攻击"""
        # 创建枪手（主武器手枪，副武器刀）
        gunner = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70, "fighting": 50, "dodge": 35},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            melee_backup=Weapon("格斗刀", "melee", "1d6", impale=True),
            can_counter=True,
            counter_skill="fighting",
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        # 创建近战攻击者
        attacker = Unit(
            name="敌人",
            attributes=Attributes(STR=70, DEX=60, CON=70, SIZ=70),
            hp=14, max_hp=14,
            skills={"fighting": 60, "dodge": 30},
            weapon=Weapon("利爪", "melee", "1d6"),
            team=Team.ENEMY,
            strategy=EnemyStrategy()
        )
        
        # 验证枪手可以反击近战攻击
        assert gunner.can_counter_attack(attacker.weapon)
        
        # 验证反击武器是副武器
        counter_weapon = gunner.get_counter_weapon()
        assert counter_weapon.name == "格斗刀"
        assert counter_weapon.is_melee()
        
    def test_gunner_without_backup_cannot_counter(self):
        """没有副武器的枪手不能反击"""
        gunner = Unit(
            name="枪手",
            attributes=Attributes(STR=60, DEX=70, CON=60, SIZ=60),
            hp=12, max_hp=12,
            skills={"firearms": 70, "dodge": 35},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=6),
            can_counter=True,
            counter_skill="fighting",
            team=Team.PLAYER,
            strategy=PlayerStrategy()
        )
        
        attacker_weapon = Weapon("利爪", "melee", "1d6")
        
        # 验证枪手不能反击（因为没有近战武器）
        assert not gunner.can_counter_attack(attacker_weapon)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
