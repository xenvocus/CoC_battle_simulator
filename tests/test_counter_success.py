"""
专门测试反击成功的场景
"""

import sys
sys.path.insert(0, 'src')

from unit import Unit, Attributes
from weapon import Weapon
from attack import Attack, AttackOutcome
from strategy import EnemyStrategy


def test_counter_success():
    """测试反击成功场景"""
    print("=== 反击成功场景测试 ===\n")
    
    # 弱攻击者（技能低）
    weak_attacker = Unit(
        name="新手",
        attributes=Attributes(STR=50, CON=50, SIZ=50, DEX=50),
        hp=10,
        max_hp=10,
        skills={"fighting": 30},  # 低技能
        weapon=Weapon("木棍", "melee", "1d6+DB"),
        armor=0
    )
    
    # 强防御者（高反击技能）
    strong_defender = Unit(
        name="高手",
        attributes=Attributes(STR=75, CON=70, SIZ=70, DEX=60),
        hp=14,
        max_hp=14,
        skills={"fighting": 80},  # 高技能
        weapon=Weapon("精钢剑", "melee", "1d10+2+DB", impale=True),
        armor=2,
        can_counter=True,
        counter_skill="fighting",
        strategy=EnemyStrategy()
    )
    
    print(f"攻击者: {weak_attacker.name} (格斗30, {weak_attacker.weapon.name})")
    print(f"防御者: {strong_defender.name} (格斗80, {strong_defender.weapon.name})")
    print(f"防御者DB: {strong_defender.damage_bonus}\n")
    
    # 多次攻击直到看到反击成功
    for i in range(15):
        print(f"--- 第{i+1}次攻击 ---")
        attack = Attack(weak_attacker, strong_defender)
        result = attack.execute()
        
        if result.outcome == AttackOutcome.COUNTERED:
            print(f"\n>>> 反击成功！{strong_defender.name} 造成了 {result.final_damage} 点反击伤害！")
            print(f">>> 反击伤害详情: {result.damage_detail}\n")
            weak_attacker.take_damage(result.final_damage)
            print(f"{weak_attacker.name} 剩余HP: {weak_attacker.hp}/{weak_attacker.max_hp}\n")
            
            if not weak_attacker.is_alive():
                print(f"{weak_attacker.name} 被反击击倒！")
                break
        elif result.outcome == AttackOutcome.HIT:
            print(f"  攻击命中，造成{result.final_damage}点伤害\n")
        else:
            print(f"  {result.outcome.value}，无伤害\n")
    
    print("[OK] 测试完成")


if __name__ == "__main__":
    test_counter_success()
