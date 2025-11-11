# COC 7e 战斗模拟器

基于《克苏鲁的呼唤》第7版规则的战斗模拟器。支持完整战斗规则、弹药系统、AI策略、批量模拟和统计分析。适用于规则验证、战斗平衡性测试和团战胜率分析。

## 使用方法

运行演示（执行1000次模拟并生成统计报告）：

```bash
python demo_simulator.py
```

基本使用：

```python
from unit import Unit, Attributes
from weapon import Weapon
from battle import Battle
from strategy import PlayerStrategy, EnemyStrategy
from enums import Team

# 创建玩家单位
player = Unit(
    name="调查员",
    attributes=Attributes(STR=65, CON=60, SIZ=60, DEX=70),
    hp=12,
    max_hp=12,
    skills={"fighting": 70, "firearms": 60},
    weapon=Weapon("手枪", "firearm", "1d10", magazine=7),
    strategy=PlayerStrategy(),
    team=Team.PLAYER
)

# 创建敌人单位
enemy = Unit(
    name="邪教徒",
    attributes=Attributes(STR=60, CON=55, SIZ=55, DEX=55),
    hp=11,
    max_hp=11,
    skills={"fighting": 60},
    weapon=Weapon("短刀", "melee", "1d4+DB"),
    strategy=EnemyStrategy(),
    team=Team.ENEMY
)

# 开始战斗
battle = Battle([player], [enemy], verbose=True)
winner = battle.fight(max_rounds=10)
print(f"胜者: {winner}")
```

批量模拟：

```python
from simulator import BattleSimulator

simulator = BattleSimulator(
    player_factory=create_players,
    enemy_factory=create_enemies,
    max_rounds=50
)

stats = simulator.simulate(num_battles=1000, show_progress=True)
simulator.print_statistics(stats)
simulator.export_results("results.json")
```

## 测试

```bash
pytest tests/ -v                                    # 运行所有测试
pytest tests/ --cov=src --cov-report=html          # 生成覆盖率报告
```

测试统计：94个测试，100%通过，79%代码覆盖率。

## 许可

MIT License
