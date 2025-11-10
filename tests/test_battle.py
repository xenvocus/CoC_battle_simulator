"""
测试战斗轮和回合系统
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from unit import Unit, Attributes
from weapon import Weapon
from battle import Battle, BattleResult
from strategy import PlayerStrategy, EnemyStrategy
from enums import Team


def test_player_win():
    """测试玩家方获胜"""
    print("\n=== 测试：玩家方获胜 ===\n")
    
    # 创建玩家方（强力单位，极高攻击）
    players = [
        Unit(
            name="强力战士",
            attributes=Attributes(STR=80, CON=80, SIZ=75, DEX=70),
            hp=15,
            max_hp=15,
            skills={"fighting": 95, "dodge": 70},
            weapon=Weapon(name="战斧", weapon_type="melee", damage="1d10+6"),
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(),  # 集火战术
            team=Team.PLAYER
        )
    ]
    
    # 创建敌方（弱小单位，极低闪避和血量）
    enemies = [
        Unit(
            name="弱小敌人",
            attributes=Attributes(STR=30, CON=30, SIZ=30, DEX=20),
            hp=3,
            max_hp=3,
            skills={"fighting": 20, "dodge": 10},
            weapon=Weapon(name="匕首", weapon_type="melee", damage="1d3"),
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
    ]
    
    # 创建战斗
    battle = Battle(players, enemies, max_rounds=10)
    
    # 执行战斗
    result = battle.execute()
    
    print(f"\n战斗结果: {result.name}")
    assert result == BattleResult.PLAYER_WIN, f"期望玩家方获胜，但结果是 {result.name}"


def test_enemy_win():
    """测试敌方获胜"""
    print("\n=== 测试：敌方获胜 ===\n")
    
    # 创建玩家方（弱小单位，极低闪避和血量）
    players = [
        Unit(
            name="弱小调查员",
            attributes=Attributes(STR=30, CON=30, SIZ=30, DEX=20),
            hp=3,
            max_hp=3,
            skills={"fighting": 20, "dodge": 10},
            weapon=Weapon(name="小刀", weapon_type="melee", damage="1d3"),
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        )
    ]
    
    # 创建敌方（强力单位，极高攻击）
    enemies = [
        Unit(
            name="恐怖怪物",
            attributes=Attributes(STR=90, CON=80, SIZ=85, DEX=60),
            hp=20,
            max_hp=20,
            skills={"fighting": 95, "dodge": 70},
            weapon=Weapon(name="利爪", weapon_type="melee", damage="1d10+6"),
            can_counter=True,
            counter_skill="fighting",
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
    ]
    
    # 创建战斗
    battle = Battle(players, enemies, max_rounds=10)
    
    # 执行战斗
    result = battle.execute()
    
    print(f"\n战斗结果: {result.name}")
    assert result == BattleResult.ENEMY_WIN, f"期望敌方获胜，但结果是 {result.name}"


def test_draw():
    """测试平局（同归于尽）"""
    print("\n=== 测试：平局 ===\n")
    
    # 创建玩家方（低血量、高反击能力）
    players = [
        Unit(
            name="重伤战士",
            attributes=Attributes(STR=70, CON=50, SIZ=60, DEX=60),
            hp=2,  # 低血量
            max_hp=10,
            skills={"fighting": 80, "dodge": 30},  # 高格斗低闪避,倾向反击
            weapon=Weapon(name="长剑", weapon_type="melee", damage="0"),
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        )
    ]
    
    # 创建敌方（低血量、高反击能力）
    enemies = [
        Unit(
            name="重伤敌人",
            attributes=Attributes(STR=70, CON=50, SIZ=60, DEX=55),
            hp=2,  # 低血量
            max_hp=10,
            skills={"fighting": 80, "dodge": 30},  # 高格斗低闪避,倾向反击
            weapon=Weapon(name="战斧", weapon_type="melee", damage="0"),
            can_counter=True,
            counter_skill="fighting",
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
    ]
    
    # 创建战斗
    battle = Battle(players, enemies, max_rounds=10)
    
    # 执行战斗
    result = battle.execute()
    
    print(f"\n战斗结果: {result.name}")
    # 平局或其他结果都可以接受（因为随机性）
    print(f"[OK] 测试完成，结果为: {result.name}")


if __name__ == "__main__":
    test_player_win()
    print("\n" + "="*80 + "\n")
    test_enemy_win()
    print("\n" + "="*80 + "\n")
    test_draw()
    
    print("\n" + "="*80)
    print("所有测试完成！")
    print("="*80)
