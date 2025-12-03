# 测试依赖是否安装成功
import sys
print("Python 搜索路径:")
for i, path in enumerate(sys.path):
    print(f"  {i}: {path}")

print("\n尝试导入numpy并查看路径:")
try:
    import numpy
    print(f"✅ numpy 已安装，版本: {numpy.__version__}")
    print(f"   安装路径: {numpy.__file__}")
except ImportError as e:
    print(f"❌ numpy 未安装，错误: {e}")
    import traceback
    traceback.print_exc()

try:
    import scipy
    print("✅ scipy 已安装")
except ImportError:
    print("❌ scipy 未安装")

try:
    import matplotlib
    print("✅ matplotlib 已安装")
except ImportError:
    print("❌ matplotlib 未安装")

try:
    import streamlit
    print(f"✅ streamlit 已安装，版本: {streamlit.__version__}")
except ImportError:
    print("❌ streamlit 未安装")

try:
    import pandas
    print(f"✅ pandas 已安装，版本: {pandas.__version__}")
except ImportError:
    print("❌ pandas 未安装")

try:
    import ipywidgets
    print("✅ ipywidgets 已安装")
except ImportError:
    print("❌ ipywidgets 未安装")

print("\n依赖检查完成！")
