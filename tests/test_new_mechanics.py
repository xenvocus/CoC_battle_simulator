"""
测试新功能：装填机制、快速装填、默认技能值、策略系统
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from strategy import PlayerStrategy, EnemyStrategy, tactic_random_target
from battle import Battle, Action
from enums import Team


class TestReloadMechanics:
    """测试装填机制"""
    
    def test_default_reload_all(self):
        """测试默认装填全部弹药"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=7)
        weapon.current_ammo = 2
        
        loaded = weapon.reload()
        assert loaded == 5, f"应装填5发，实际装填{loaded}发"
        assert weapon.current_ammo == 7, f"装填后应有7发，实际{weapon.current_ammo}发"
        print("✓ 默认装填全部弹药测试通过")
    
    def test_reload_with_limit(self):
        """测试有装填限制的装填"""
        weapon = Weapon("猎枪", "firearm", "1d10+4", magazine=8, max_reload_per_round=2)
        weapon.current_ammo = 0
        
        loaded = weapon.reload()
        assert loaded == 2, f"应装填2发（受限制），实际装填{loaded}发"
        assert weapon.current_ammo == 2, f"装填后应有2发，实际{weapon.current_ammo}发"
        
        # 第二次装填
        loaded = weapon.reload()
        assert loaded == 2, f"第二次应装填2发，实际装填{loaded}发"
        assert weapon.current_ammo == 4, f"装填后应有4发，实际{weapon.current_ammo}发"
        print("✓ 限制装填数量测试通过")
    
    def test_quick_reload(self):
        """测试快速装填（只装填1发）"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=7)
        weapon.current_ammo = 0
        
        loaded = weapon.reload(quick=True)
        assert loaded == 1, f"快速装填应装填1发，实际装填{loaded}发"
        assert weapon.current_ammo == 1, f"快速装填后应有1发，实际{weapon.current_ammo}发"
        print("✓ 快速装填测试通过")
    
    def test_reload_specified_count(self):
        """测试装填指定数量"""
        weapon = Weapon("手枪", "firearm", "1d10", magazine=7)
        weapon.current_ammo = 2
        
        loaded = weapon.reload(count=3)
        assert loaded == 3, f"应装填3发，实际装填{loaded}发"
        assert weapon.current_ammo == 5, f"装填后应有5发，实际{weapon.current_ammo}发"
        print("✓ 指定数量装填测试通过")


class TestQuickReloadShoot:
    """测试快速装填射击"""
    
    def test_quick_reload_and_shoot(self):
        """测试快速装填并射击"""
        print("\n=== 测试快速装填并射击 ===")
        
        gunner = Unit(
            name="枪手",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={"firearms": 75},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
            strategy=PlayerStrategy()
        )
        
        target = Unit(
            name="目标",
            attributes=Attributes(STR=55, CON=55, SIZ=55, DEX=55),
            hp=10,
            max_hp=10,
            skills={"dodge": 30},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        # 耗尽弹药
        gunner.weapon.current_ammo = 0
        
        # 创建行动并使用快速装填射击
        action = Action(gunner, enemies=[target], allies=[])
        result = action._quick_reload_and_shoot(target)
        
        # 验证弹药状态（射击后应为0）
        assert gunner.weapon.current_ammo == 0, f"快速装填并射击后应为0发，实际{gunner.weapon.current_ammo}发"
        print(f"  结果：{result.description[:80]}...")
        print("✓ 快速装填并射击测试通过")


class TestDefaultSkills:
    """测试默认技能值"""
    
    def test_default_dodge_from_dex(self):
        """测试闪避默认值为DEX//2"""
        unit = Unit(
            name="测试者",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={},  # 不设置任何技能
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        assert unit.skills["dodge"] == 35, f"闪避应为DEX//2=35，实际{unit.skills['dodge']}"
        print("✓ 闪避默认值测试通过")
    
    def test_dodge_takes_max(self):
        """测试闪避取设定值和DEX//2的较大值"""
        # DEX=70，DEX//2=35
        # 设定值25 < 35，应使用35
        unit1 = Unit(
            name="测试者1",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={"dodge": 25},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        assert unit1.skills["dodge"] == 35, f"闪避应为35（DEX//2），实际{unit1.skills['dodge']}"
        
        # 设定值50 > 35，应使用50
        unit2 = Unit(
            name="测试者2",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={"dodge": 50},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        assert unit2.skills["dodge"] == 50, f"闪避应为50（用户设定），实际{unit2.skills['dodge']}"
        print("✓ 闪避取较大值测试通过")
    
    def test_default_combat_skills(self):
        """测试战斗技能默认值"""
        unit = Unit(
            name="测试者",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        assert unit.skills["fighting"] == 25, f"斗殴应为25，实际{unit.skills['fighting']}"
        assert unit.skills["firearms"] == 20, f"射击应为20，实际{unit.skills['firearms']}"
        assert unit.skills["throw"] == 20, f"投掷应为20，实际{unit.skills['throw']}"
        assert unit.skills["first_aid"] == 30, f"急救应为30，实际{unit.skills['first_aid']}"
        print("✓ 战斗技能默认值测试通过")


class TestStrategySystem:
    """测试策略系统"""
    
    def test_player_strategy_default(self):
        """测试玩家默认策略：集火"""
        player = Unit(
            name="战士",
            attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=60),
            hp=12,
            max_hp=12,
            skills={"fighting": 70},
            weapon=Weapon("长剑", "melee", "1d8+DB"),
            strategy=PlayerStrategy()
        )
        
        enemies = [
            Unit("敌人1", Attributes(50, 50, 50, 50), 10, 10, {}, Weapon("拳头", "melee", "1d3"), team=Team.ENEMY),
            Unit("敌人2", Attributes(50, 50, 50, 50), 3, 10, {}, Weapon("拳头", "melee", "1d3"), team=Team.ENEMY),
            Unit("敌人3", Attributes(50, 50, 50, 50), 8, 10, {}, Weapon("拳头", "melee", "1d3"), team=Team.ENEMY),
        ]
        
        target = player.strategy.select_target(player, enemies)
        assert target.name == "敌人2", f"应选择血量最低的敌人2，实际选择{target.name}"
        print("✓ 玩家默认策略（集火）测试通过")
    
    def test_enemy_strategy_default(self):
        """测试敌人默认策略：锁定目标"""
        enemy = Unit(
            name="怪物",
            attributes=Attributes(70, 60, 65, 60),
            hp=15,
            max_hp=15,
            skills={"fighting": 60},
            weapon=Weapon("利爪", "melee", "1d6+DB"),
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
        
        players = [
            Unit("玩家1", Attributes(60, 60, 60, 60), 10, 10, {}, Weapon("剑", "melee", "1d8"), team=Team.PLAYER),
            Unit("玩家2", Attributes(60, 60, 60, 60), 10, 10, {}, Weapon("剑", "melee", "1d8"), team=Team.PLAYER),
        ]
        
        # 第一次选择应锁定目标
        target1 = enemy.strategy.select_target(enemy, players)
        # 第二次选择应返回相同目标（锁定）
        target2 = enemy.strategy.select_target(enemy, players)
        
        assert target1 == target2, f"敌人应锁定目标，但两次选择不同"
        print("✓ 敌人默认策略（锁定目标）测试通过")
    
    def test_custom_strategy(self):
        """测试自定义策略函数"""
        # 使用随机目标策略
        custom_player = Unit(
            name="特殊战士",
            attributes=Attributes(70, 60, 65, 60),
            hp=12,
            max_hp=12,
            skills={"fighting": 70},
            weapon=Weapon("长剑", "melee", "1d8+DB"),
            strategy=PlayerStrategy(target_selector=tactic_random_target)
        )
        
        enemies = [
            Unit("敌人1", Attributes(50, 50, 50, 50), 10, 10, {}, Weapon("拳头", "melee", "1d3"), team=Team.ENEMY),
            Unit("敌人2", Attributes(50, 50, 50, 50), 3, 10, {}, Weapon("拳头", "melee", "1d3"), team=Team.ENEMY),
        ]
        
        # 随机策略应该能选择任意一个敌人
        target = custom_player.strategy.select_target(custom_player, enemies)
        assert target in enemies, "应选择敌人列表中的一个"
        print("✓ 自定义策略函数测试通过")


class TestCombatSkillSelection:
    """测试战斗技能选择"""
    
    def test_firearm_uses_firearms_skill(self):
        """测试枪械使用射击技能"""
        from attack import Attack
        
        shooter = Unit(
            name="枪手",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={"firearms": 75, "fighting": 50},
            weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
            strategy=PlayerStrategy()
        )
        
        target = Unit(
            name="目标",
            attributes=Attributes(STR=55, CON=55, SIZ=55, DEX=55),
            hp=10,
            max_hp=10,
            skills={},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        attack = Attack(shooter, target, shooter.weapon)
        skill_name = attack.get_attack_skill_name()
        assert skill_name == "firearms", f"枪械应使用firearms技能，实际{skill_name}"
        print("✓ 枪械使用射击技能测试通过")
    
    def test_melee_uses_fighting_skill(self):
        """测试近战武器使用斗殴技能"""
        from attack import Attack
        
        fighter = Unit(
            name="战士",
            attributes=Attributes(STR=70, CON=60, SIZ=65, DEX=60),
            hp=12,
            max_hp=12,
            skills={"fighting": 70, "firearms": 30},
            weapon=Weapon("长剑", "melee", "1d8+DB"),
            strategy=PlayerStrategy()
        )
        
        target = Unit(
            name="目标",
            attributes=Attributes(STR=55, CON=55, SIZ=55, DEX=55),
            hp=10,
            max_hp=10,
            skills={},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        attack = Attack(fighter, target, fighter.weapon)
        skill_name = attack.get_attack_skill_name()
        assert skill_name == "fighting", f"近战应使用fighting技能，实际{skill_name}"
        print("✓ 近战使用斗殴技能测试通过")
    
    def test_ranged_uses_throw_skill(self):
        """测试远程武器使用投掷技能"""
        from attack import Attack
        
        thrower = Unit(
            name="投掷者",
            attributes=Attributes(STR=65, CON=60, SIZ=60, DEX=70),
            hp=12,
            max_hp=12,
            skills={"throw": 60, "fighting": 40},
            weapon=Weapon("飞刀", "ranged", "1d4+1/2DB"),
            strategy=PlayerStrategy()
        )
        
        target = Unit(
            name="目标",
            attributes=Attributes(STR=55, CON=55, SIZ=55, DEX=55),
            hp=10,
            max_hp=10,
            skills={},
            weapon=Weapon("拳头", "melee", "1d3+DB"),
            strategy=PlayerStrategy()
        )
        
        attack = Attack(thrower, target, thrower.weapon)
        skill_name = attack.get_attack_skill_name()
        assert skill_name == "throw", f"远程应使用throw技能，实际{skill_name}"
        print("✓ 远程使用投掷技能测试通过")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("新功能单元测试")
    print("=" * 60)
    
    # 装填机制测试
    print("\n【装填机制测试】")
    reload_tests = TestReloadMechanics()
    reload_tests.test_default_reload_all()
    reload_tests.test_reload_with_limit()
    reload_tests.test_quick_reload()
    reload_tests.test_reload_specified_count()
    
    # 快速装填射击测试
    print("\n【快速装填射击测试】")
    quick_tests = TestQuickReloadShoot()
    quick_tests.test_quick_reload_and_shoot()
    
    # 默认技能值测试
    print("\n【默认技能值测试】")
    skill_tests = TestDefaultSkills()
    skill_tests.test_default_dodge_from_dex()
    skill_tests.test_dodge_takes_max()
    skill_tests.test_default_combat_skills()
    
    # 策略系统测试
    print("\n【策略系统测试】")
    strategy_tests = TestStrategySystem()
    strategy_tests.test_player_strategy_default()
    strategy_tests.test_enemy_strategy_default()
    strategy_tests.test_custom_strategy()
    
    # 战斗技能选择测试
    print("\n【战斗技能选择测试】")
    combat_tests = TestCombatSkillSelection()
    combat_tests.test_firearm_uses_firearms_skill()
    combat_tests.test_melee_uses_fighting_skill()
    combat_tests.test_ranged_uses_throw_skill()
    
    print("\n" + "=" * 60)
    print("所有测试通过！✓")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
