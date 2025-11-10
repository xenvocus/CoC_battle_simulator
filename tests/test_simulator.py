"""
测试战斗模拟器
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from unit import Unit, Attributes
from weapon import Weapon
from simulator import BattleSimulator
from strategy import PlayerStrategy, EnemyStrategy
from enums import Team


def create_players():
    """创建玩家方单位"""
    return [
        Unit(
            name="战士",
            attributes=Attributes(STR=70, CON=65, SIZ=65, DEX=60),
            hp=13,
            max_hp=13,
            skills={"fighting": 70, "dodge": 40},
            weapon=Weapon(name="长剑", weapon_type="melee", damage="1d8+1"),
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        )
    ]


def create_enemies():
    """创建敌方单位"""
    return [
        Unit(
            name="怪物",
            attributes=Attributes(STR=75, CON=70, SIZ=70, DEX=55),
            hp=14,
            max_hp=14,
            skills={"fighting": 65, "dodge": 35},
            weapon=Weapon(name="利爪", weapon_type="melee", damage="1d8+1"),
            can_counter=True,
            counter_skill="fighting",
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
    ]


def test_simulator_quiet():
    """测试静默模式"""
    print("\n=== 测试：静默模式（10次战斗） ===\n")
    
    simulator = BattleSimulator(
        player_factory=create_players,
        enemy_factory=create_enemies,
        max_rounds=20,
        verbose=False,
        save_battle_logs=False
    )
    
    stats = simulator.simulate(num_battles=10, show_progress=False)
    simulator.print_statistics(stats)


def test_simulator_with_logs():
    """测试保存日志模式"""
    print("\n=== 测试：保存日志模式（5次战斗） ===\n")
    
    simulator = BattleSimulator(
        player_factory=create_players,
        enemy_factory=create_enemies,
        max_rounds=20,
        verbose=False,
        save_battle_logs=True
    )
    
    stats = simulator.simulate(num_battles=5, show_progress=False)
    simulator.print_statistics(stats)
    simulator.export_results("test_results.json", include_logs=False)
    simulator.save_battle_logs_to_file("test_battle_logs.txt")
    
    print("\n查看 test_battle_logs.txt 可以看到战斗详细过程")


def test_simulator_verbose():
    """测试详细输出模式"""
    print("\n=== 测试：详细输出模式（1次战斗） ===\n")
    
    simulator = BattleSimulator(
        player_factory=create_players,
        enemy_factory=create_enemies,
        max_rounds=20,
        verbose=True,
        save_battle_logs=False
    )
    
    stats = simulator.simulate(num_battles=1, show_progress=False)
    simulator.print_statistics(stats)


if __name__ == "__main__":
    test_simulator_quiet()
    print("\n" + "="*80 + "\n")
    test_simulator_with_logs()
    print("\n" + "="*80 + "\n")
    test_simulator_verbose()
    
    print("\n" + "="*80)
    print("所有测试完成！")
    print("="*80)
