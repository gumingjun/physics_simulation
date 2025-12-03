import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO
from matplotlib.animation import FuncAnimation
from physics_experiments import Pendulum, FreeFall, ProjectileMotion, SpringMass, InclinedPlane, DataExporter, DataAnalyzer
import pandas as pd
import io
import base64

# 设置页面配置
st.set_page_config(
    page_title="交互式物理实验模拟器",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 创建动画生成辅助函数
def create_animation(experiment, experiment_type):
    """创建实验动画并返回HTML5视频"""
    # 获取模拟数据
    if experiment.trajectory is None:
        time, trajectory = experiment.simulate()
    else:
        time = experiment.time
        trajectory = experiment.trajectory
    
    # 创建图形
    fig, ax = plt.subplots(figsize=(8, 6))
    
    if experiment_type == "单摆周期测量":
        # 单摆动画
        ax.set_xlim(-experiment.length*1.2, experiment.length*1.2)
        ax.set_ylim(-experiment.length*1.2, experiment.length*0.2)
        ax.set_aspect('equal')
        ax.grid(True)
        ax.set_title("单摆运动动画")
        
        # 初始化摆线和摆球
        line, = ax.plot([], [], 'o-', lw=2, markersize=10)
        pivot, = ax.plot([0], [0], 'go', markersize=8)
        
        def init():
            line.set_data([], [])
            return line,
        
        def animate(i):
            x = trajectory['x'][i]
            y = trajectory['y'][i]
            line.set_data([0, x], [0, y])
            return line,
    
    elif experiment_type == "抛体运动":
        # 抛体运动动画
        max_x = max(trajectory['x'])
        max_y = max(trajectory['y'])
        ax.set_xlim(-max_x*0.1, max_x*1.1)
        ax.set_ylim(-max_y*0.1, max_y*1.2)
        ax.grid(True)
        ax.set_title("抛体运动动画")
        ax.set_xlabel("水平距离 (m)")
        ax.set_ylabel("高度 (m)")
        
        # 初始化轨迹线和抛体
        trajectory_line, = ax.plot([], [], 'b-', lw=1)
        projectile, = ax.plot([], [], 'ro', markersize=8)
        start_point, = ax.plot([0], [experiment.initial_height], 'go', markersize=8)
        
        def init():
            trajectory_line.set_data([], [])
            projectile.set_data([], [])
            return trajectory_line, projectile,
        
        def animate(i):
            trajectory_line.set_data(trajectory['x'][:i+1], trajectory['y'][:i+1])
            projectile.set_data(trajectory['x'][i], trajectory['y'][i])
            return trajectory_line, projectile,
    
    elif experiment_type == "弹簧振子":
        # 弹簧振子动画
        max_pos = max(abs(np.array(trajectory['position'])))
        ax.set_xlim(-max_pos*1.2, max_pos*1.2)
        ax.set_ylim(-1, 1)
        ax.set_aspect('equal')
        ax.grid(True)
        ax.set_title("弹簧振子动画")
        
        # 初始化弹簧和振子
        spring_line, = ax.plot([], [], 'b-', lw=2)
        mass, = ax.plot([], [], 'ro', markersize=15)
        wall, = ax.plot([-max_pos*1.2], [0], 's', color='gray', markersize=20)
        
        def init():
            spring_line.set_data([], [])
            mass.set_data([], [])
            return spring_line, mass,
        
        def animate(i):
            x = trajectory['position'][i]
            # 绘制弹簧（用多个线段表示）
            spring_x = np.linspace(-max_pos*1.2, x, 20)
            spring_y = 0.1 * np.sin(np.linspace(0, 10*np.pi, 20))
            spring_line.set_data(spring_x, spring_y)
            mass.set_data(x, 0)
            return spring_line, mass,
    
    else:
        # 对于其他实验，创建位置-时间动画
        ax.set_xlim(0, max(time))
        if experiment_type == "自由落体运动":
            ax.set_ylim(min(trajectory['height'])*1.1, max(trajectory['height'])*1.1)
            ax.set_title("自由落体运动动画")
            ax.set_xlabel("时间 (s)")
            ax.set_ylabel("高度 (m)")
            
            line, = ax.plot(time, trajectory['height'], 'b-', lw=1)
            point, = ax.plot([], [], 'ro', markersize=8)
            
            def init():
                point.set_data([], [])
                return point,
            
            def animate(i):
                point.set_data(time[i], trajectory['height'][i])
                return point,
        
        elif experiment_type == "斜面运动":
            ax.set_ylim(0, max(trajectory['position'])*1.1)
            ax.set_title("斜面运动动画")
            ax.set_xlabel("时间 (s)")
            ax.set_ylabel("位置 (m)")
            
            line, = ax.plot(time, trajectory['position'], 'b-', lw=1)
            point, = ax.plot([], [], 'ro', markersize=8)
            
            def init():
                point.set_data([], [])
                return point,
            
            def animate(i):
                point.set_data(time[i], trajectory['position'][i])
                return point,
        
        else:
            return None
    
    # 创建动画
    anim = FuncAnimation(
        fig, animate, init_func=init, frames=len(time), interval=20, blit=True
    )
    
    # 优化：降低动画复杂度，减少计算和渲染开销
    from matplotlib.animation import HTMLWriter
    
    # 降低帧率，减少动画大小和渲染时间
    fps = 15  # 从30fps降低到15fps
    
    # 创建HTMLWriter对象，设置嵌入选项
    writer = HTMLWriter(fps=fps, embed_frames=True)
    
    # 使用tempfile来保存动画，旧版本matplotlib兼容方案
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        temp_filename = f.name
    
    try:
        anim.save(temp_filename, writer=writer)
        with open(temp_filename, 'r') as f:
            html = f.read()
    finally:
        # 清理临时文件
        os.unlink(temp_filename)
    
    plt.close(fig)
    return html

# 页面标题
st.title("🔬 交互式物理实验模拟器")
st.markdown("---")

# 侧边栏 - 实验选择和参数设置
st.sidebar.header("实验设置")

# 选择实验类型
experiment_type = st.sidebar.selectbox(
    "选择物理实验",
    ["单摆周期测量", "自由落体运动", "斜面运动", "弹簧振子", "抛体运动"]
)

# 根据实验类型设置参数
params = {}
if experiment_type == "单摆周期测量":
    st.sidebar.subheader("单摆参数")
    params["length"] = st.sidebar.slider("摆长 (m)", 0.1, 5.0, 1.0, 0.1)
    params["mass"] = st.sidebar.slider("质量 (kg)", 0.1, 5.0, 1.0, 0.1)
    params["initial_angle"] = st.sidebar.slider("初始角度 (度)", 5, 90, 45, 5)
    params["time_max"] = st.sidebar.slider("模拟时间 (s)", 5.0, 30.0, 10.0, 1.0)
    
    # 转换角度为弧度
    params["initial_angle"] = np.deg2rad(params["initial_angle"])
    
    # 创建单摆对象
    pendulum = Pendulum(
        length=params["length"],
        mass=params["mass"],
        initial_angle=params["initial_angle"]
    )
    
    # 模拟实验
    time, trajectory = pendulum.simulate(time_max=params["time_max"])
    
    # 计算理论周期和实际周期
    theoretical_period = 2 * np.pi * np.sqrt(params["length"] / 9.81)
    actual_period = pendulum.calculate_period()
    
    # 主界面展示
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("运动轨迹")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(trajectory["x"], trajectory["y"], label="摆球轨迹")
        ax.plot(trajectory["x"][-1], trajectory["y"][-1], "ro", markersize=10, label="当前位置")
        ax.plot(0, 0, "go", markersize=10, label="悬挂点")
        ax.set_aspect('equal')
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 添加动画
        st.subheader("单摆运动动画")
        html_anim = create_animation(pendulum, "单摆周期测量")
        if html_anim:
            st.components.v1.html(html_anim, height=400)
        
        # 显示周期信息
        st.subheader("周期信息")
        st.write(f"理论周期: {theoretical_period:.3f} s")
        st.write(f"实际周期: {actual_period:.3f} s")
        st.write(f"误差: {abs(theoretical_period - actual_period):.3f} s ({abs((theoretical_period - actual_period)/theoretical_period)*100:.2f}%)")
    
    with col2:
        st.subheader("角度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, np.rad2deg(trajectory["theta"]), label="角度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("角度 (度)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 能量变化
        st.subheader("能量变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["potential_energy"], label="势能")
        ax.plot(time, trajectory["kinetic_energy"], label="动能")
        ax.plot(time, np.array(trajectory["potential_energy"]) + np.array(trajectory["kinetic_energy"]), label="总能量")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("能量 (J)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    # 数据拟合
    st.subheader("数据拟合")
    fit_model = st.selectbox("选择拟合模型", ["sine", "quadratic"])
    fit_func, coefficients = DataAnalyzer.fit_data(time, trajectory["theta"], model=fit_model)
    fit_theta = fit_func(time)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(time, trajectory["theta"], label="原始数据")
    ax.plot(time, fit_theta, label=f"{fit_model}拟合", linestyle="--")
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("角度 (rad)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)
    
    # 数据导出
    if st.button("导出数据为CSV"):
        df = DataExporter.export_to_csv(pendulum, "pendulum_data.csv")
        st.success("数据已导出为 pendulum_data.csv")
        st.dataframe(df.head())
        
    # 显示详细数据
    if st.checkbox("显示详细数据"):
        data = {"time": time}
        data.update(trajectory)
        df = st.dataframe(pd.DataFrame(data))

elif experiment_type == "自由落体运动":
    st.sidebar.subheader("自由落体参数")
    params["initial_height"] = st.sidebar.slider("初始高度 (m)", 5.0, 100.0, 50.0, 5.0)
    params["initial_velocity"] = st.sidebar.slider("初始速度 (m/s)", -10.0, 10.0, 0.0, 0.5)
    params["air_resistance"] = st.sidebar.checkbox("考虑空气阻力")
    if params["air_resistance"]:
        params["drag_coefficient"] = st.sidebar.slider("阻力系数", 0.01, 1.0, 0.1, 0.05)
    params["time_max"] = st.sidebar.slider("模拟时间 (s)", 1.0, 20.0, 10.0, 0.5)
    
    # 创建自由落体对象
    freefall = FreeFall(
        initial_height=params["initial_height"],
        initial_velocity=params["initial_velocity"],
        air_resistance=params["air_resistance"],
        drag_coefficient=params.get("drag_coefficient", 0.1)
    )
    
    # 模拟实验
    time, trajectory = freefall.simulate(time_max=params["time_max"])
    
    # 主界面展示
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("高度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["height"], label="高度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("高度 (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 添加动画
        st.subheader("自由落体动画")
        html_anim = create_animation(freefall, "自由落体运动")
        if html_anim:
            st.components.v1.html(html_anim, height=400)
        
        # 加速度
        st.subheader("加速度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["acceleration"], label="加速度")
        ax.axhline(y=-9.81, color='r', linestyle='--', label="重力加速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("加速度 (m/s²)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    with col2:
        st.subheader("速度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["velocity"], label="速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 高度-速度关系
        st.subheader("高度-速度关系")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(trajectory["height"], trajectory["velocity"], label="高度-速度")
        ax.set_xlabel("高度 (m)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    # 数据拟合
    st.subheader("数据拟合")
    fit_model = st.selectbox("选择拟合模型", ["linear", "quadratic"])
    fit_func, coefficients = DataAnalyzer.fit_data(time, trajectory["height"], model=fit_model)
    fit_height = fit_func(time)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(time, trajectory["height"], label="原始数据")
    ax.plot(time, fit_height, label=f"{fit_model}拟合", linestyle="--")
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("高度 (m)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)
    
    # 数据导出
    if st.button("导出数据为CSV"):
        df = DataExporter.export_to_csv(freefall, "freefall_data.csv")
        st.success("数据已导出为 freefall_data.csv")
        st.dataframe(df.head())

elif experiment_type == "斜面运动":
    st.sidebar.subheader("斜面参数")
    params["angle"] = st.sidebar.slider("斜面角度 (度)", 5, 60, 30, 5)
    params["mass"] = st.sidebar.slider("质量 (kg)", 0.1, 5.0, 1.0, 0.1)
    params["friction_coefficient"] = st.sidebar.slider("摩擦系数", 0.0, 1.0, 0.0, 0.05)
    params["initial_velocity"] = st.sidebar.slider("初始速度 (m/s)", 0.0, 10.0, 0.0, 0.5)
    params["time_max"] = st.sidebar.slider("模拟时间 (s)", 5.0, 30.0, 10.0, 1.0)
    
    # 转换角度为弧度
    params["angle"] = np.deg2rad(params["angle"])
    
    # 创建斜面对象
    inclined_plane = InclinedPlane(
        angle=params["angle"],
        mass=params["mass"],
        friction_coefficient=params["friction_coefficient"],
        initial_velocity=params["initial_velocity"]
    )
    
    # 模拟实验
    time, trajectory = inclined_plane.simulate(time_max=params["time_max"])
    
    # 主界面展示
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("位置随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["position"], label="位置")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("位置 (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 添加动画
        st.subheader("斜面运动动画")
        html_anim = create_animation(inclined_plane, "斜面运动")
        if html_anim:
            st.components.v1.html(html_anim, height=400)
        
        # 加速度
        st.subheader("加速度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["acceleration"], label="加速度")
        ax.axhline(y=9.81*np.sin(params["angle"]) - 9.81*params["friction_coefficient"]*np.cos(params["angle"]), 
                  color='r', linestyle='--', label="理论加速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("加速度 (m/s²)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    with col2:
        st.subheader("速度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["velocity"], label="速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 位置-速度关系
        st.subheader("位置-速度关系")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(trajectory["position"], trajectory["velocity"], label="位置-速度")
        ax.set_xlabel("位置 (m)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    # 数据拟合
    st.subheader("数据拟合")
    fit_model = st.selectbox("选择拟合模型", ["linear", "quadratic"])
    fit_func, coefficients = DataAnalyzer.fit_data(time, trajectory["position"], model=fit_model)
    fit_position = fit_func(time)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(time, trajectory["position"], label="原始数据")
    ax.plot(time, fit_position, label=f"{fit_model}拟合", linestyle="--")
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("位置 (m)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)
    
    # 数据导出
    if st.button("导出数据为CSV"):
        df = DataExporter.export_to_csv(inclined_plane, "inclined_plane_data.csv")
        st.success("数据已导出为 inclined_plane_data.csv")
        st.dataframe(df.head())

elif experiment_type == "弹簧振子":
    st.sidebar.subheader("弹簧振子参数")
    params["spring_constant"] = st.sidebar.slider("弹簧劲度系数 (N/m)", 1.0, 50.0, 10.0, 1.0)
    params["mass"] = st.sidebar.slider("质量 (kg)", 0.1, 5.0, 1.0, 0.1)
    params["initial_position"] = st.sidebar.slider("初始位移 (m)", -2.0, 2.0, 0.5, 0.1)
    params["damping_coefficient"] = st.sidebar.slider("阻尼系数", 0.0, 5.0, 0.0, 0.1)
    params["time_max"] = st.sidebar.slider("模拟时间 (s)", 5.0, 30.0, 10.0, 1.0)
    
    # 创建弹簧振子对象
    spring_mass = SpringMass(
        spring_constant=params["spring_constant"],
        mass=params["mass"],
        initial_position=params["initial_position"],
        damping_coefficient=params["damping_coefficient"]
    )
    
    # 模拟实验
    time, trajectory = spring_mass.simulate(time_max=params["time_max"])
    
    # 计算理论周期和实际周期
    theoretical_period = 2 * np.pi * np.sqrt(params["mass"] / params["spring_constant"])
    actual_period = spring_mass.calculate_period()
    
    # 主界面展示
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("位移随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["position"], label="位移")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("位移 (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 添加动画
        st.subheader("弹簧振子动画")
        html_anim = create_animation(spring_mass, "弹簧振子")
        if html_anim:
            st.components.v1.html(html_anim, height=400)
        
        # 周期信息
        st.subheader("周期信息")
        st.write(f"理论周期: {theoretical_period:.3f} s")
        st.write(f"实际周期: {actual_period:.3f} s")
        st.write(f"误差: {abs(theoretical_period - actual_period):.3f} s ({abs((theoretical_period - actual_period)/theoretical_period)*100:.2f}%)")
    
    with col2:
        st.subheader("速度随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["velocity"], label="速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 能量变化
        st.subheader("能量变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["potential_energy"], label="势能")
        ax.plot(time, trajectory["kinetic_energy"], label="动能")
        ax.plot(time, np.array(trajectory["potential_energy"]) + np.array(trajectory["kinetic_energy"]), label="总能量")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("能量 (J)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    # 数据拟合
    st.subheader("数据拟合")
    fit_model = st.selectbox("选择拟合模型", ["sine", "quadratic"])
    fit_func, coefficients = DataAnalyzer.fit_data(time, trajectory["position"], model=fit_model)
    fit_position = fit_func(time)
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(time, trajectory["position"], label="原始数据")
    ax.plot(time, fit_position, label=f"{fit_model}拟合", linestyle="--")
    ax.set_xlabel("时间 (s)")
    ax.set_ylabel("位移 (m)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)
    
    # 数据导出
    if st.button("导出数据为CSV"):
        df = DataExporter.export_to_csv(spring_mass, "spring_mass_data.csv")
        st.success("数据已导出为 spring_mass_data.csv")
        st.dataframe(df.head())

elif experiment_type == "抛体运动":
    st.sidebar.subheader("抛体运动参数")
    params["initial_velocity"] = st.sidebar.slider("初始速度 (m/s)", 5.0, 50.0, 20.0, 1.0)
    params["angle"] = st.sidebar.slider("发射角度 (度)", 5, 85, 45, 5)
    params["initial_height"] = st.sidebar.slider("初始高度 (m)", 0.0, 20.0, 0.0, 1.0)
    params["air_resistance"] = st.sidebar.checkbox("考虑空气阻力")
    if params["air_resistance"]:
        params["drag_coefficient"] = st.sidebar.slider("阻力系数", 0.01, 1.0, 0.1, 0.05)
    params["time_max"] = st.sidebar.slider("模拟时间 (s)", 5.0, 30.0, 10.0, 1.0)
    
    # 转换角度为弧度
    params["angle"] = np.deg2rad(params["angle"])
    
    # 创建抛体对象
    projectile = ProjectileMotion(
        initial_velocity=params["initial_velocity"],
        angle=params["angle"],
        initial_height=params["initial_height"],
        air_resistance=params["air_resistance"],
        drag_coefficient=params.get("drag_coefficient", 0.1)
    )
    
    # 模拟实验
    time, trajectory = projectile.simulate(time_max=params["time_max"])
    
    # 计算射程和最大高度
    max_height = np.max(trajectory["y"])
    range = trajectory["x"][-1]
    
    # 主界面展示
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("运动轨迹")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(trajectory["x"], trajectory["y"], label="轨迹")
        ax.plot(trajectory["x"][-1], trajectory["y"][-1], "ro", markersize=10, label="落地点")
        ax.plot(0, params["initial_height"], "go", markersize=10, label="发射点")
        ax.set_xlabel("水平距离 (m)")
        ax.set_ylabel("高度 (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 添加动画
        st.subheader("抛体运动动画")
        html_anim = create_animation(projectile, "抛体运动")
        if html_anim:
            st.components.v1.html(html_anim, height=400)
        
        # 运动信息
        st.subheader("运动信息")
        st.write(f"最大高度: {max_height:.2f} m")
        st.write(f"射程: {range:.2f} m")
        st.write(f"飞行时间: {time[-1]:.2f} s")
    
    with col2:
        st.subheader("速度分量随时间变化")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(time, trajectory["vx"], label="水平速度")
        ax.plot(time, trajectory["vy"], label="垂直速度")
        ax.plot(time, trajectory["speed"], label="合速度")
        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("速度 (m/s)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
        
        # 高度-水平距离关系
        st.subheader("高度-水平距离关系")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(trajectory["x"], trajectory["y"], label="高度-距离")
        ax.set_xlabel("水平距离 (m)")
        ax.set_ylabel("高度 (m)")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)
    
    # 数据拟合
    st.subheader("数据拟合")
    fit_model = st.selectbox("选择拟合模型", ["quadratic"])
    fit_func, coefficients = DataAnalyzer.fit_data(trajectory["x"], trajectory["y"], model=fit_model)
    fit_y = fit_func(trajectory["x"])
    
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(trajectory["x"], trajectory["y"], label="原始数据")
    ax.plot(trajectory["x"], fit_y, label=f"{fit_model}拟合", linestyle="--")
    ax.set_xlabel("水平距离 (m)")
    ax.set_ylabel("高度 (m)")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)
    
    # 数据导出
    if st.button("导出数据为CSV"):
        df = DataExporter.export_to_csv(projectile, "projectile_data.csv")
        st.success("数据已导出为 projectile_data.csv")
        st.dataframe(df.head())

# 添加项目说明
st.sidebar.markdown("---")
st.sidebar.markdown("## 项目说明")
st.sidebar.markdown("这是一个交互式物理实验模拟平台，支持以下实验：")
st.sidebar.markdown("1. 单摆周期测量")
st.sidebar.markdown("2. 自由落体运动")
st.sidebar.markdown("3. 斜面运动")
st.sidebar.markdown("4. 弹簧振子")
st.sidebar.markdown("5. 抛体运动")
st.sidebar.markdown("")
st.sidebar.markdown("### 功能特点")
st.sidebar.markdown("- 实时调整参数")
st.sidebar.markdown("- 可视化运动轨迹")
st.sidebar.markdown("- 显示物理量变化")
st.sidebar.markdown("- 数据拟合和误差分析")
st.sidebar.markdown("- 支持CSV数据导出")

# 添加页脚
st.markdown("---")
st.markdown("© 2025 交互式物理实验模拟器 | 使用 Python + Streamlit 开发")
