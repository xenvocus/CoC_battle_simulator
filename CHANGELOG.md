# COC 7th 战斗模拟器 - 更新说明

## 本次更新内容

### 1. 修复对抗检定逻辑Bug ✓
**问题**: 当攻击失败时，防御方不会进行检定，导致反击无法触发。

**修复**: 
- 防御方现在无论攻击是否成功都会进行防御检定
- 如果反击成功等级高于攻击成功等级（即使攻击失败），反击者仍可造成伤害
- 闪避和反击都会正确处理攻击失败的情况

**影响文件**: `src/attack.py`

### 2. 格式化输出文本 ✓

#### 2.1 检定输出添加单位名称作为主语
- **之前**: `攻击检定: 18/70 -> HARD`
- **现在**: `调查员 攻击检定: 18/70 -> HARD`
- 同样适用于闪避检定和反击检定

#### 2.2 易读的伤害计算格式
- **之前**: `[1d8+1 DiceResult(rolls=[6], modifier=+1, total=7)]`
- **现在**: `1d8+1 (投出6+1=7)点`
- 多骰子: `1d4+1+1d4 (投出4+2=6+1=7)点`
- 大成功: `大成功(钝器)：1d8+1取最大值 = 9点`
- 极限成功: `极限成功(贯穿武器)：1d8+1取最大值9点 + 1d4额外伤害(投出3)点 = 12点`

#### 2.3 血量显示增强
- 战斗开始时显示双方所有单位的HP/最大HP
- 造成伤害后立即显示受伤害单位的剩余HP/最大HP
- 格式: `调查员 剩余HP: 4/13`

**影响文件**: 
- `src/dice.py` - 添加 `DiceResult.format_readable()` 方法
- `src/attack.py` - 修改所有检定和伤害输出
- `src/battle.py` - 战斗开始和伤害后显示HP

### 3. YAML配置文件支持 ✓

#### 3.1 配置文件结构
创建了 `config/units.yaml`，支持：
- **单位定义**: 预定义玩家和敌方单位
  - 基础属性（STR, DEX, CON, SIZ）
  - 技能列表
  - 武器配置
  - 护甲、每回合行动次数等
  - 团队归属（PLAYER/ENEMY）

- **场景定义**: 预定义战斗场景
  - 场景名称和描述
  - 玩家方单位列表
  - 敌方单位列表

#### 3.2 配置加载器
创建了 `src/config_loader.py`，提供：

**主要类**:
- `ConfigLoader`: 配置文件加载和单位/场景创建
  - `create_unit_from_config()` - 从配置创建单位
  - `create_scenario()` - 创建预定义场景
  - `list_units()` - 列出所有可用单位
  - `list_scenarios()` - 列出所有可用场景

**便捷函数**:
- `load_unit(unit_id)` - 快速加载单个单位
- `load_scenario(scenario_id)` - 快速加载场景

#### 3.3 预定义单位
- `investigator` - 调查员（基础玩家单位）
- `strong_fighter` - 强力战士（高战斗力玩家）
- `deep_one` - 深潜者（基础敌方）
- `ghoul` - 食尸鬼（中等敌方）
- `shoggoth` - 修格斯（Boss级敌方）

#### 3.4 预定义场景
- `basic_fight` - 基础战斗：1名调查员 vs 1只深潜者
- `group_combat` - 团队战斗：3名调查员 vs 3只食尸鬼
- `boss_fight` - Boss战：4名调查员 vs 1只修格斯

#### 3.5 演示脚本
- `run_yaml_battle.py` - 交互式场景选择和战斗
- `quick_yaml_battle.py` - 快速运行指定场景

**影响文件**:
- 新增: `config/units.yaml`
- 新增: `src/config_loader.py`
- 新增: `run_yaml_battle.py`
- 新增: `quick_yaml_battle.py`

## 使用示例

### 1. 使用格式化输出运行战斗
```python
from src.unit import Unit
from src.battle import Battle

# 战斗输出现在更易读
battle = Battle(players, enemies, verbose=True)
result = battle.execute()
```

输出示例:
```
##################################################
战斗开始！
##################################################

玩家方：
  调查员: HP 13/13

敌方：
  深潜者: HP 14/14

调查员 使用 狼牙棒 攻击 深潜者
  调查员 攻击检定: 18/70 -> HARD
  深潜者 选择: counter
  深潜者 反击检定: 10/65 -> EXTREME
  反击成功！对 调查员 造成 7 点伤害
  调查员 剩余HP: 6/13
```

### 2. 从YAML加载单位
```python
from src.config_loader import load_unit, load_scenario

# 加载单个单位
investigator = load_unit('investigator')
deep_one = load_unit('deep_one')

# 加载完整场景
players, enemies = load_scenario('basic_fight')
```

### 3. 快速运行场景
```bash
# 运行基础战斗
python quick_yaml_battle.py basic_fight

# 运行团队战斗
python quick_yaml_battle.py group_combat

# 运行Boss战
python quick_yaml_battle.py boss_fight
```

### 4. 自定义YAML配置
在 `config/units.yaml` 中添加新单位：
```yaml
units:
  my_unit:
    name: "我的单位"
    hp: 15
    attributes:
      STR: 70
      DEX: 65
      CON: 75
      SIZ: 60
    skills:
      fighting: 80
      dodge: 40
    weapon:
      name: "长剑"
      damage: "1d8+1"
      is_melee: true
    armor: 1
    team: "PLAYER"
```

## 技术细节

### 对抗检定修复
- 攻击失败时，防御方仍会投掷防御检定
- 对抗比较: `counter_success > attack_success`
- 即使攻击失败（FAILURE），如果反击达到REGULAR或更高，反击仍可造成伤害
- 这符合COC规则：防御成功等级必须高于攻击成功等级

### 格式化实现
- `DiceResult.format_readable()`: 将骰子结果转换为易读文本
- 检定输出: 在检定结果前添加单位名称
- 伤害输出: 清晰显示骰子投掷过程和最终结果
- HP显示: 在战斗关键节点显示血量状态

### YAML加载
- 使用 `PyYAML` 库解析配置文件
- 自动处理单位命名（同类型多个单位添加编号）
- 支持武器类型自动判断（melee/firearm/ranged）
- 配置验证和错误提示

## 测试状态

✓ 对抗检定逻辑测试通过
✓ 格式化输出测试通过
✓ YAML配置加载测试通过
✓ 场景创建测试通过
✓ 所有原有测试仍然通过

## 依赖

新增依赖:
- `PyYAML` - YAML文件解析

安装方法:
```bash
pip install pyyaml
```
