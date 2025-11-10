"""
测试Unit类的策略集成
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from strategy import PlayerStrategy, EnemyStrategy


def test_unit_with_strategy():
    """测试直接创建带策略的单位"""
    print("=== 测试Unit策略集成 ===\n")
    
    # 测试1: 直接传入策略
    print("1. 直接传入策略对象:")
    player_strategy = PlayerStrategy()
    player = Unit(
        name="玩家",
        attributes=Attributes(STR=60, CON=60, SIZ=60, DEX=60),
        hp=12,
        max_hp=12,
        skills={"firearms": 70},
        weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
        strategy=player_strategy
    )
    print(f"   {player.name}: strategy={type(player.strategy).__name__}")
    assert player.strategy is player_strategy
    assert isinstance(player.strategy, PlayerStrategy)
    
    # 测试2: 不传入策略（默认None）
    print("\n2. 不传入策略（默认None）:")
    enemy = Unit(
        name="敌人",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"fighting": 50},
        weapon=Weapon("棒球棍", "melee", "1d8")
    )
    print(f"   {enemy.name}: strategy={player.strategy}")
    assert enemy.strategy is None
    
    print("\n✓ 直接创建单位测试通过")


def test_unit_from_dict_with_strategy():
    """测试从配置创建带策略的单位"""
    print("\n3. 从配置创建（指定strategy='player'）:")
    
    player_data = {
        "name": "配置玩家",
        "attributes": {"STR": 60, "CON": 60, "SIZ": 60, "DEX": 60},
        "skills": {"firearms": 70},
        "weapon": {
            "name": "手枪",
            "type": "firearm",
            "damage": "1d10",
            "magazine": 7
        },
        "strategy": "player"
    }
    
    player = Unit.from_dict(player_data)
    print(f"   {player.name}: strategy={type(player.strategy).__name__}")
    assert isinstance(player.strategy, PlayerStrategy)
    
    print("\n4. 从配置创建（指定strategy='enemy'）:")
    
    enemy_data = {
        "name": "配置敌人",
        "attributes": {"STR": 50, "CON": 50, "SIZ": 50, "DEX": 50},
        "skills": {"fighting": 50},
        "weapon": {
            "name": "棒球棍",
            "type": "melee",
            "damage": "1d8"
        },
        "strategy": "enemy"
    }
    
    enemy = Unit.from_dict(enemy_data)
    print(f"   {enemy.name}: strategy={type(enemy.strategy).__name__}")
    assert isinstance(enemy.strategy, EnemyStrategy)
    
    print("\n5. 从配置创建（不指定strategy，默认enemy）:")
    
    default_data = {
        "name": "默认单位",
        "attributes": {"STR": 50, "CON": 50, "SIZ": 50, "DEX": 50},
        "skills": {"fighting": 50},
        "weapon": {
            "name": "拳头",
            "type": "melee",
            "damage": "1d3"
        }
    }
    
    default_unit = Unit.from_dict(default_data)
    print(f"   {default_unit.name}: strategy={type(default_unit.strategy).__name__}")
    assert isinstance(default_unit.strategy, EnemyStrategy)
    
    print("\n✓ 从配置创建单位测试通过")


def test_unit_from_dict_override_strategy():
    """测试配置与显式传入策略的优先级"""
    print("\n6. 显式传入策略（覆盖配置）:")
    
    # 配置说是enemy，但显式传入player策略
    data = {
        "name": "覆盖测试",
        "attributes": {"STR": 50, "CON": 50, "SIZ": 50, "DEX": 50},
        "skills": {"fighting": 50},
        "weapon": {
            "name": "棒球棍",
            "type": "melee",
            "damage": "1d8"
        },
        "strategy": "enemy"
    }
    
    player_strategy = PlayerStrategy()
    unit = Unit.from_dict(data, strategy=player_strategy)
    print(f"   配置中strategy='enemy'，但显式传入PlayerStrategy")
    print(f"   {unit.name}: strategy={type(unit.strategy).__name__}")
    assert isinstance(unit.strategy, PlayerStrategy)
    assert unit.strategy is player_strategy
    
    print("\n✓ 策略覆盖测试通过")


def test_strategy_usage():
    """测试策略实际使用"""
    print("\n7. 测试策略实际使用:")
    
    # 创建玩家单位
    player = Unit.from_dict({
        "name": "玩家A",
        "attributes": {"STR": 60, "CON": 60, "SIZ": 60, "DEX": 60},
        "skills": {"firearms": 70},
        "weapon": {
            "name": "手枪",
            "type": "firearm",
            "damage": "1d10",
            "magazine": 7
        },
        "strategy": "player"
    })
    
    # 创建敌人单位
    enemies = [
        Unit.from_dict({
            "name": f"敌人{i}",
            "attributes": {"STR": 50, "CON": 50, "SIZ": 50, "DEX": 50},
            "skills": {"fighting": 50},
            "weapon": {
                "name": "棒球棍",
                "type": "melee",
                "damage": "1d8"
            },
            "strategy": "enemy"
        })
        for i in range(1, 4)
    ]
    
    # 设置不同血量
    enemies[0].hp = 10
    enemies[1].hp = 5
    enemies[2].hp = 3
    
    # 使用策略选择目标
    target = player.strategy.select_target(player, enemies)
    print(f"   {player.name}使用策略选择目标: {target.name} (HP:{target.hp}/{target.max_hp})")
    assert target.name == "敌人3", "玩家策略应集火最低血量敌人"
    
    # 测试反应
    reaction = player.strategy.reaction(player, enemies[0])
    print(f"   {player.name}对攻击的反应: {reaction}")
    assert reaction == "dodge", "玩家策略应优先闪避"
    
    reaction = enemies[0].strategy.reaction(enemies[0], player)
    print(f"   {enemies[0].name}对攻击的反应: {reaction}")
    assert reaction == "dodge", "敌人对远程攻击应闪避"
    
    print("\n✓ 策略使用测试通过")


if __name__ == "__main__":
    test_unit_with_strategy()
    test_unit_from_dict_with_strategy()
    test_unit_from_dict_override_strategy()
    test_strategy_usage()
    
    print("\n" + "="*50)
    print("所有测试通过! ✓")
    print("="*50)
