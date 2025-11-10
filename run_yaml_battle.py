"""
从YAML配置运行战斗演示

展示如何使用YAML配置文件来设置和运行战斗
"""

import sys
sys.path.insert(0, 'src')

from config_loader import ConfigLoader, load_scenario
from battle import Battle


def main():
    print("="*80)
    print("COC 7th 战斗模拟器 - YAML配置演示")
    print("="*80)
    
    # 加载配置
    loader = ConfigLoader()
    
    # 显示所有可用场景
    print("\n可用场景:")
    for scenario_id in loader.list_scenarios():
        info = loader.get_scenario_info(scenario_id)
        print(f"\n  [{scenario_id}]")
        print(f"  名称: {info['name']}")
        print(f"  描述: {info['description']}")
        print(f"  玩家: {len(info['players'])}人")
        print(f"  敌方: {len(info['enemies'])}个")
    
    # 选择场景
    print("\n" + "="*80)
    scenario_id = input("\n请选择场景ID (直接回车使用'basic_fight'): ").strip()
    if not scenario_id:
        scenario_id = 'basic_fight'
    
    try:
        # 加载场景
        players, enemies = loader.create_scenario(scenario_id)
        scenario_info = loader.get_scenario_info(scenario_id)
        
        print(f"\n加载场景: {scenario_info['name']}")
        print(f"描述: {scenario_info['description']}")
        
        # 显示参战单位
        print(f"\n玩家方:")
        for unit in players:
            print(f"  - {unit.name}: HP {unit.hp}/{unit.max_hp}, 武器:{unit.weapon.name}")
        
        print(f"\n敌方:")
        for unit in enemies:
            print(f"  - {unit.name}: HP {unit.hp}/{unit.max_hp}, 武器:{unit.weapon.name}")
        
        # 询问是否开始战斗
        print("\n" + "="*80)
        start = input("\n开始战斗? (Y/n): ").strip().lower()
        if start and start != 'y':
            print("\n战斗取消。")
            return
        
        # 创建并执行战斗
        battle = Battle(players, enemies, verbose=True)
        result = battle.execute()
        
        print(f"\n\n{'='*80}")
        print(f"最终结果: {result.name}")
        print("="*80)
        
    except KeyError as e:
        print(f"\n错误: {e}")
        print(f"可用场景: {', '.join(loader.list_scenarios())}")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
