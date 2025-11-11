"""
战斗模拟器综合演示
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.', 'src'))

from unit import Unit, Attributes
from weapon import Weapon
from simulator import BattleSimulator
from strategy import PlayerStrategy, EnemyStrategy, tactic_special_target, tactic_random_target
from enums import Team


def create_players():
    """创建玩家方单位"""
    return [
        Unit(
            name="伊芙",
            attributes=Attributes(STR=50, CON=55, SIZ=75, DEX=55),
            hp=12,
            max_hp=13,
            skills={"fighting": 80, "dodge": 32},
            weapon=Weapon(name="棒球棒", weapon_type="melee", damage="1d4+DB"),
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        ),
        Unit(
            name="埃芙琳",
            attributes=Attributes(STR=80, CON=60, SIZ=60, DEX=65),
            hp=12,
            max_hp=12,
            skills={"fighting": 55},
            weapon=Weapon(name="钢骨伞", weapon_type="melee", damage="1d8+DB"),
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        ),
        Unit(
            name="林登",
            attributes=Attributes(STR=65, CON=70, SIZ=70, DEX=55),
            hp=14,
            max_hp=14,
            skills={"firearms": 70, "fighting": 50, "dodge": 30},
            weapon=Weapon(name="左轮手枪", weapon_type="firearm", damage="1d10", magazine=6, can_burst=True, max_reload_per_round=2),
            armor=0,
            can_counter=True,
            counter_skill="fighting",
            strategy=PlayerStrategy(target_selector=tactic_special_target),
            team=Team.PLAYER
        )
    ]
def create_players():
   return [Unit(
            name=f"面包人{i}",
            attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
            hp=12,
            max_hp=12,
            skills={"fighting": 65, "dodge": 30},
            weapon=Weapon(name="面包刀", weapon_type="melee", damage="1d6+DB"),
            can_counter=True,
            counter_skill="fighting",
            actions_per_round=1,
            strategy=PlayerStrategy(),
            team=Team.PLAYER
        ) for i in range(6)]

def create_enemies():
    """创建敌方单位"""
    return [
        Unit(
            name=f"斯芬克斯之子",
            attributes=Attributes(STR=110, CON=85, SIZ=95, DEX=55),
            hp=18,
            max_hp=18,
            skills={"fighting": 65, "dodge": 35},
            weapon=Weapon(name="利爪", weapon_type="melee", damage="1d6+DB"),
            armor=2,
            can_counter=True,
            counter_skill="fighting",
            actions_per_round=1,
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        ),
        Unit(
            name=f"行尸1",
            attributes=Attributes(STR=85, CON=90, SIZ=65, DEX=30),
            hp=16,
            max_hp=16,
            skills={"fighting": 65, "dodge": 35},
            weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3+DB"),
            can_counter=True,
            counter_skill="fighting",
            actions_per_round=1,
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        ),
        Unit(
            name=f"行尸2",
            attributes=Attributes(STR=105, CON=120, SIZ=65, DEX=30),
            hp=16,
            max_hp=16,
            skills={"fighting": 65, "dodge": 35},
            weapon=Weapon(name="拳头", weapon_type="melee", damage="1d3+DB"),
            can_counter=True,
            counter_skill="fighting",
            actions_per_round=1,
            strategy=EnemyStrategy(),
            team=Team.ENEMY
        )
                
    ]

def create_enemies():
    return [Unit(
                name=f"面包敌人{i}",
                attributes=Attributes(STR=70, CON=70, SIZ=70, DEX=50),
                hp=12,
                max_hp=12,
                skills={"fighting": 65, "dodge": 30},
                weapon=Weapon(name="面包刀", weapon_type="melee", damage="1d6+DB"),
                can_counter=True,
                counter_skill="fighting",
                actions_per_round=1,
                strategy=EnemyStrategy(),
                team=Team.ENEMY
          ) for i in range(6)]

def main():
    print("="*80)
    print("COC 7th 战斗模拟器演示")
    print("="*80)
    
    print("\n配置:")
    print("  玩家方: ")
    for player in create_players():
        print(f"    - {player.name}: HP {player.hp}/{player.max_hp}, 格斗{player.skills.get('fighting',0)}, 闪避{player.skills.get('dodge',0)}")
    print("  敌方: ")
    for enemy in create_enemies():
        print(f"    - {enemy.name}: HP {enemy.hp}/{enemy.max_hp}, 格斗{enemy.skills.get('fighting',0)}, 闪避{enemy.skills.get('dodge',0)}")
    print("  模拟次数: 1000次")
    print("  最大回合数: 50")
    
    # 创建模拟器（静默模式+保存日志）
    print("\n正在初始化模拟器...")
    simulator = BattleSimulator(
        player_factory=create_players,
        enemy_factory=create_enemies,
        max_rounds=50,
        verbose=False,           # 不在屏幕打印
        save_battle_logs=True    # 保存到变量
    )
    
    # 执行1000次模拟
    print("正在执行 1000 次战斗模拟...")
    stats = simulator.simulate(num_battles=1000, show_progress=True)
    
    # 显示统计结果
    simulator.print_statistics(stats)
    
    # 导出结果
    print("\n导出结果...")
    simulator.export_results("simulation_results.json", include_logs=False)
    simulator.save_battle_logs_to_file("battle_logs.txt")
    
    print("\n" + "="*80)
    print("模拟完成！")
    print("="*80)
    print("\n生成的文件:")
    print("  1. simulation_results.json - 包含:")
    print("     - 统计数据（胜率、平均回合数等）")
    print("     - 每场战斗的详细单位状态（HP、技能值、属性）")
    print("  2. battle_logs.txt - 包含:")
    print("     - 所有100场战斗的完整过程")
    print("     - 每次攻击的检定结果")
    print("     - 伤害计算详情")
    print("\n提示: 可以用任意文本编辑器打开这些文件查看详情")


if __name__ == "__main__":
    main()
