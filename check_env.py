import sys
import os

print("Python 版本:", sys.version)
print("Python 可执行文件路径:", sys.executable)
print("\nPython 模块搜索路径:")
for path in sys.path:
    print(f"  - {path}")

# 检查当前目录
print("\n当前工作目录:", os.getcwd())

# 检查虚拟环境是否激活
print("\n虚拟环境信息:")
env_path = sys.executable.replace('\\Scripts\\python.exe', '')
if 'venv' in env_path or '.venv' in env_path:
    print(f"  ✅ 在虚拟环境中: {env_path}")
else:
    print("  ❌ 不在虚拟环境中")

# 检查site-packages目录
lib_path = os.path.join(env_path, 'Lib', 'site-packages')
print("\nsite-packages目录:", lib_path)
print("目录是否存在:", os.path.exists(lib_path))
if os.path.exists(lib_path):
    print("\nsite-packages中的文件:")
    files = os.listdir(lib_path)
    for i, file in enumerate(files):
        if i < 20:  # 只显示前20个文件
            print(f"  - {file}")
    if len(files) > 20:
        print(f"  ... 还有 {len(files) - 20} 个文件")
