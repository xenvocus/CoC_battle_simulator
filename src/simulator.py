"""
战斗模拟器模块

提供批量战斗模拟和统计分析功能
"""

from typing import List, Dict, Callable, Optional
from dataclasses import dataclass
import json
import sys
import io

from unit import Unit
from battle import Battle, BattleResult
from enums import Team


@dataclass
class SimulationResult:
    """单次模拟结果"""
    battle_id: int                      # 战斗编号
    result: BattleResult                # 战斗结果
    rounds: int                         # 战斗回合数
    player_survivors: int               # 玩家方存活人数
    enemy_survivors: int                # 敌方存活人数
    player_total_damage: int            # 玩家方总伤害输出
    enemy_total_damage: int             # 敌方总伤害输出
    player_final_state: List[Dict]      # 玩家方最终状态（包含HP和技能）
    enemy_final_state: List[Dict]       # 敌方最终状态（包含HP和技能）
    battle_log: Optional[str] = None    # 战斗过程日志


@dataclass
class SimulationStatistics:
    """模拟统计数据"""
    total_battles: int                    # 总战斗次数
    player_wins: int                      # 玩家方获胜次数
    enemy_wins: int                       # 敌方获胜次数
    draws: int                            # 平局次数
    player_win_rate: float                # 玩家方胜率
    enemy_win_rate: float                 # 敌方胜率
    draw_rate: float                      # 平局率
    avg_rounds: float                     # 平均战斗回合数
    avg_player_survivors_when_win: float  # 玩家获胜时的平均存活人数
    avg_enemy_survivors_when_win: float   # 敌方获胜时的平均存活人数
    max_rounds: int                       # 最长战斗回合数
    min_rounds: int                       # 最短战斗回合数
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "total_battles": self.total_battles,
            "player_wins": self.player_wins,
            "enemy_wins": self.enemy_wins,
            "draws": self.draws,
            "player_win_rate": f"{self.player_win_rate:.2%}",
            "enemy_win_rate": f"{self.enemy_win_rate:.2%}",
            "draw_rate": f"{self.draw_rate:.2%}",
            "avg_rounds": f"{self.avg_rounds:.2f}",
            "avg_player_survivors_when_win": f"{self.avg_player_survivors_when_win:.2f}",
            "avg_enemy_survivors_when_win": f"{self.avg_enemy_survivors_when_win:.2f}",
            "max_rounds": self.max_rounds,
            "min_rounds": self.min_rounds
        }


class BattleSimulator:
    """战斗模拟器"""
    
    def __init__(
        self,
        player_factory: Callable[[], List[Unit]],
        enemy_factory: Callable[[], List[Unit]],
        max_rounds: int = 10,
        verbose: bool = False,
        save_battle_logs: bool = False
    ):
        """
        初始化模拟器
        
        Args:
            player_factory: 玩家方单位工厂函数（每次调用创建新的单位列表）
            enemy_factory: 敌方单位工厂函数（每次调用创建新的单位列表）
            max_rounds: 每场战斗的最大回合数
            verbose: 是否在屏幕打印详细战斗过程
            save_battle_logs: 是否保存每场战斗的详细日志
        """
        self.player_factory = player_factory
        self.enemy_factory = enemy_factory
        self.max_rounds = max_rounds
        self.verbose = verbose
        self.save_battle_logs = save_battle_logs
        
        # 模拟结果
        self.results: List[SimulationResult] = []
    
    def simulate_single(self, battle_id: int) -> SimulationResult:
        """
        执行单次战斗模拟
        
        Args:
            battle_id: 战斗编号
            
        Returns:
            模拟结果
        """
        # 创建新的单位
        players = self.player_factory()
        enemies = self.enemy_factory()
        
        # 确保单位设置了正确的阵营
        for player in players:
            player.team = Team.PLAYER
        for enemy in enemies:
            enemy.team = Team.ENEMY
        
        # 执行战斗
        battle_log = None
        
        if self.verbose:
            # 打印到屏幕
            battle = Battle(players, enemies, max_rounds=self.max_rounds, verbose=True)
            result = battle.execute()
        elif self.save_battle_logs:
            # 捕获输出到字符串
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            try:
                battle = Battle(players, enemies, max_rounds=self.max_rounds, verbose=True)
                result = battle.execute()
                battle_log = sys.stdout.getvalue()
            finally:
                sys.stdout = old_stdout
        else:
            # 完全静默
            battle = Battle(players, enemies, max_rounds=self.max_rounds, verbose=False)
            result = battle.execute()
        
        # 统计存活人数
        player_survivors = sum(1 for u in players if u.is_alive())
        enemy_survivors = sum(1 for u in enemies if u.is_alive())
        
        # 获取最终状态（包含血量和技能）
        player_final_state = [
            {
                "name": u.name,
                "alive": u.is_alive(),
                "hp": u.hp,
                "max_hp": u.max_hp,
                "skills": u.skills.copy(),
                "attributes": {
                    "STR": u.attributes.STR,
                    "CON": u.attributes.CON,
                    "SIZ": u.attributes.SIZ,
                    "DEX": u.attributes.DEX
                }
            }
            for u in players
        ]
        
        enemy_final_state = [
            {
                "name": u.name,
                "alive": u.is_alive(),
                "hp": u.hp,
                "max_hp": u.max_hp,
                "skills": u.skills.copy(),
                "attributes": {
                    "STR": u.attributes.STR,
                    "CON": u.attributes.CON,
                    "SIZ": u.attributes.SIZ,
                    "DEX": u.attributes.DEX
                }
            }
            for u in enemies
        ]
        
        # TODO: 统计伤害输出（需要在Battle类中记录）
        player_total_damage = 0
        enemy_total_damage = 0
        
        return SimulationResult(
            battle_id=battle_id,
            result=result,
            rounds=battle.current_round,
            player_survivors=player_survivors,
            enemy_survivors=enemy_survivors,
            player_total_damage=player_total_damage,
            enemy_total_damage=enemy_total_damage,
            player_final_state=player_final_state,
            enemy_final_state=enemy_final_state,
            battle_log=battle_log
        )
    
    def simulate(self, num_battles: int, show_progress: bool = True) -> SimulationStatistics:
        """
        执行批量战斗模拟
        
        Args:
            num_battles: 模拟战斗次数
            show_progress: 是否显示进度
            
        Returns:
            统计数据
        """
        self.results = []
        
        for i in range(num_battles):
            if show_progress and (i + 1) % max(1, num_battles // 10) == 0:
                print(f"进度: {i + 1}/{num_battles} ({(i + 1) / num_battles * 100:.0f}%)")
            
            result = self.simulate_single(i + 1)
            self.results.append(result)
        
        return self.calculate_statistics()
    
    def calculate_statistics(self) -> SimulationStatistics:
        """
        计算统计数据
        
        Returns:
            统计数据
        """
        if not self.results:
            raise ValueError("没有模拟结果，请先执行模拟")
        
        total = len(self.results)
        player_wins = sum(1 for r in self.results if r.result == BattleResult.PLAYER_WIN)
        enemy_wins = sum(1 for r in self.results if r.result == BattleResult.ENEMY_WIN)
        draws = sum(1 for r in self.results if r.result == BattleResult.DRAW)
        
        avg_rounds = sum(r.rounds for r in self.results) / total
        
        # 分别计算获胜方的平均存活数（只统计获胜的战斗）
        if player_wins > 0:
            avg_player_survivors_when_win = sum(
                r.player_survivors for r in self.results 
                if r.result == BattleResult.PLAYER_WIN
            ) / player_wins
        else:
            avg_player_survivors_when_win = 0.0
        
        if enemy_wins > 0:
            avg_enemy_survivors_when_win = sum(
                r.enemy_survivors for r in self.results 
                if r.result == BattleResult.ENEMY_WIN
            ) / enemy_wins
        else:
            avg_enemy_survivors_when_win = 0.0
        
        max_rounds = max(r.rounds for r in self.results)
        min_rounds = min(r.rounds for r in self.results)
        
        return SimulationStatistics(
            total_battles=total,
            player_wins=player_wins,
            enemy_wins=enemy_wins,
            draws=draws,
            player_win_rate=player_wins / total,
            enemy_win_rate=enemy_wins / total,
            draw_rate=draws / total,
            avg_rounds=avg_rounds,
            avg_player_survivors_when_win=avg_player_survivors_when_win,
            avg_enemy_survivors_when_win=avg_enemy_survivors_when_win,
            max_rounds=max_rounds,
            min_rounds=min_rounds
        )
    
    def print_statistics(self, stats: Optional[SimulationStatistics] = None):
        """
        打印统计信息
        
        Args:
            stats: 统计数据（如果不提供则使用最新的模拟结果）
        """
        if stats is None:
            stats = self.calculate_statistics()
        
        print("\n" + "="*60)
        print("战斗模拟统计")
        print("="*60)
        print(f"总战斗次数: {stats.total_battles}")
        print(f"\n战斗结果:")
        print(f"  玩家方获胜: {stats.player_wins} ({stats.player_win_rate:.2%})")
        print(f"  敌方获胜:   {stats.enemy_wins} ({stats.enemy_win_rate:.2%})")
        print(f"  平局:       {stats.draws} ({stats.draw_rate:.2%})")
        print(f"\n战斗回合数:")
        print(f"  平均: {stats.avg_rounds:.2f}")
        print(f"  最长: {stats.max_rounds}")
        print(f"  最短: {stats.min_rounds}")
        print(f"\n获胜时平均存活人数:")
        print(f"  玩家方获胜时: {stats.avg_player_survivors_when_win:.2f}")
        print(f"  敌方获胜时:   {stats.avg_enemy_survivors_when_win:.2f}")
        print("="*60)
    
    def export_results(self, filepath: str, include_logs: bool = False):
        """
        导出结果到JSON文件
        
        Args:
            filepath: 文件路径
            include_logs: 是否包含战斗日志（会增大文件体积）
        """
        stats = self.calculate_statistics()
        
        details = []
        for r in self.results:
            detail = {
                "battle_id": r.battle_id,
                "result": r.result.name,
                "rounds": r.rounds,
                "player_survivors": r.player_survivors,
                "enemy_survivors": r.enemy_survivors,
                "player_final_state": r.player_final_state,
                "enemy_final_state": r.enemy_final_state,
            }
            if include_logs and r.battle_log:
                detail["battle_log"] = r.battle_log
            details.append(detail)
        
        data = {
            "statistics": stats.to_dict(),
            "details": details
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n结果已导出到: {filepath}")
    
    def save_battle_logs_to_file(self, filepath: str):
        """
        将所有战斗日志保存到文本文件
        
        Args:
            filepath: 文件路径
        """
        if not self.save_battle_logs:
            print("警告：未启用 save_battle_logs，没有日志可保存")
            return
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for r in self.results:
                if r.battle_log:
                    f.write(f"\n{'='*80}\n")
                    f.write(f"战斗 #{r.battle_id} - 结果: {r.result.name} - 回合数: {r.rounds}\n")
                    f.write(f"{'='*80}\n")
                    f.write(r.battle_log)
                    f.write("\n")
        
        print(f"\n战斗日志已保存到: {filepath}")
