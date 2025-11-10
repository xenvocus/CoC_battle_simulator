"""
从YAML配置快速运行战斗

非交互模式，直接运行指定场景
"""

import sys
sys.path.insert(0, 'src')

from config_loader import ConfigLoader
from battle import Battle


def run_scenario(scenario_id: str = 'basic_fight'):
    """
    运行指定场景
    
    Args:
        scenario_id: 场景ID
    """
    # 加载配置
    loader = ConfigLoader()
    
    # 加载场景
    players, enemies = loader.create_scenario(scenario_id)
    scenario_info = loader.get_scenario_info(scenario_id)
    
    print("="*80)
    print(f"场景: {scenario_info['name']}")
    print(f"描述: {scenario_info['description']}")
    print("="*80)
    
    # 创建并执行战斗
    battle = Battle(players, enemies, verbose=True)
    result = battle.execute()
    
    return result


if __name__ == "__main__":
    # 可以从命令行参数传入场景ID
    scenario = sys.argv[1] if len(sys.argv) > 1 else 'basic_fight'
    
    print(f"\n启动场景: {scenario}\n")
    result = run_scenario(scenario)
    
    print(f"\n{'='*80}")
    print(f"最终结果: {result.name}")
    print("="*80)
