import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 直接使用绝对路径启动Streamlit应用
app_dir = os.path.dirname(os.path.abspath(__file__))
streamlit_exe = os.path.join(app_dir, '.venv', 'Scripts', 'streamlit.exe')
app_py = os.path.join(app_dir, 'app.py')
command = f'"{streamlit_exe}" run "{app_py}" --server.headless=true'
os.system(command)
