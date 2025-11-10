"""修复 strategy.py 文件"""
import re

with open('src/strategy.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 找到 EnemyStrategy 类的 reaction 方法中最后一个 return "dodge"
# 保留到那一行为止
lines = content.split('\n')
output_lines = []
found_enemy_class = False
found_reaction = False

for i, line in enumerate(lines):
    if 'class EnemyStrategy' in line:
        found_enemy_class = True
    
    if found_enemy_class and 'def reaction' in line:
        found_reaction = True
    
    # 添加这一行
    output_lines.append(line)
    
    # 如果找到了 reaction 方法中的 return "dodge"
    if found_reaction and 'return "dodge"' in line:
        # 检查下一行
        if i + 1 < len(lines):
            next_line = lines[i + 1]
            # 如果下一行不是正常的方法定义或注释，就停止
            if next_line.strip() and not next_line.strip().startswith(('def ', '#', 'class ')):
                # 这可能是测试代码的开始，停止
                break

# 写回文件
with open('src/strategy.py', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print(f"已修复 strategy.py，保留了 {len(output_lines)} 行")
