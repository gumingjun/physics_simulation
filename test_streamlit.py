# 测试streamlit导入

try:
    import streamlit
    print("✅ streamlit 导入成功")
    print(f"   版本: {streamlit.__version__}")
except Exception as e:
    print(f"❌ streamlit 导入失败，错误: {e}")
    import traceback
    traceback.print_exc()
