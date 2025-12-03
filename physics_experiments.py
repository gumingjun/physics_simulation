import numpy as np
import scipy.integrate as integrate
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import pandas as pd
import streamlit as st

class Pendulum:
    def __init__(self, length=1.0, mass=1.0, initial_angle=np.pi/4, initial_angular_velocity=0.0, g=9.81):
        self.length = length
        self.mass = mass
        self.initial_angle = initial_angle
        self.initial_angular_velocity = initial_angular_velocity
        self.g = g
        self.trajectory = None
        self.time = None
    
    def equations_of_motion(self, y, t):
        theta, omega = y
        dydt = [omega, -(self.g/self.length) * np.sin(theta)]
        return dydt
    
    def simulate(self, time_max=10.0, num_points=500):
        self.time = np.linspace(0, time_max, num_points)
        initial_conditions = [self.initial_angle, self.initial_angular_velocity]
        solution = integrate.odeint(self.equations_of_motion, initial_conditions, self.time)
        self.trajectory = {
            'theta': solution[:, 0],
            'omega': solution[:, 1],
            'x': self.length * np.sin(solution[:, 0]),
            'y': -self.length * np.cos(solution[:, 0]),
            'velocity': self.length * solution[:, 1],
            'acceleration': -self.g * np.sin(solution[:, 0]),
            'potential_energy': self.mass * self.g * (self.length + self.length * np.cos(solution[:, 0])),
            'kinetic_energy': 0.5 * self.mass * (self.length * solution[:, 1])**2
        }
        return self.time, self.trajectory
    
    def calculate_period(self):
        if self.trajectory is None:
            self.simulate()
        # Find zero crossings (when pendulum passes through equilibrium)
        crossings = np.where(np.diff(np.sign(self.trajectory['theta'])))[0]
        if len(crossings) >= 4:
            # Calculate period as average time between every other crossing (full oscillation)
            periods = np.diff(self.time[crossings[::2]])
            return np.mean(periods)
        else:
            # Use small angle approximation for period
            return 2 * np.pi * np.sqrt(self.length / self.g)

class FreeFall:
    def __init__(self, initial_height=10.0, initial_velocity=0.0, mass=1.0, g=9.81, air_resistance=False, drag_coefficient=0.1):
        self.initial_height = initial_height
        self.initial_velocity = initial_velocity
        self.mass = mass
        self.g = g
        self.air_resistance = air_resistance
        self.drag_coefficient = drag_coefficient
        self.trajectory = None
        self.time = None
    
    def equations_of_motion(self, y, t):
        height, velocity = y
        if height <= 0:
            return [0, 0]  # Stop when hitting the ground
        
        drag_force = 0
        if self.air_resistance:
            drag_force = -self.drag_coefficient * velocity * abs(velocity)
        
        acceleration = -self.g + drag_force / self.mass
        return [velocity, acceleration]
    
    def simulate(self, time_max=5.0, num_points=500):
        self.time = np.linspace(0, time_max, num_points)
        initial_conditions = [self.initial_height, self.initial_velocity]
        solution = integrate.odeint(self.equations_of_motion, initial_conditions, self.time)
        
        # Stop simulation when hitting the ground
        ground_hit = np.where(solution[:, 0] <= 0)[0]
        if len(ground_hit) > 0:
            stop_idx = ground_hit[0] + 1
            self.time = self.time[:stop_idx]
            solution = solution[:stop_idx]
        
        self.trajectory = {
            'height': solution[:, 0],
            'velocity': solution[:, 1],
            'acceleration': np.gradient(solution[:, 1], self.time)
        }
        return self.time, self.trajectory

class InclinedPlane:
    def __init__(self, angle=np.pi/6, mass=1.0, initial_velocity=0.0, friction_coefficient=0.0, g=9.81):
        self.angle = angle
        self.mass = mass
        self.initial_velocity = initial_velocity
        self.friction_coefficient = friction_coefficient
        self.g = g
        self.trajectory = None
        self.time = None
    
    def equations_of_motion(self, y, t):
        position, velocity = y
        # Calculate forces
        gravity_force = self.mass * self.g * np.sin(self.angle)
        friction_force = self.friction_coefficient * self.mass * self.g * np.cos(self.angle)
        net_force = gravity_force - friction_force
        acceleration = net_force / self.mass
        return [velocity, acceleration]
    
    def simulate(self, time_max=10.0, num_points=500):
        self.time = np.linspace(0, time_max, num_points)
        initial_conditions = [0, self.initial_velocity]  # Start from position 0
        solution = integrate.odeint(self.equations_of_motion, initial_conditions, self.time)
        
        self.trajectory = {
            'position': solution[:, 0],
            'velocity': solution[:, 1],
            'acceleration': np.gradient(solution[:, 1], self.time)
        }
        return self.time, self.trajectory

class SpringMass:
    def __init__(self, spring_constant=10.0, mass=1.0, initial_position=0.1, initial_velocity=0.0, damping_coefficient=0.0, g=9.81):
        self.spring_constant = spring_constant
        self.mass = mass
        self.initial_position = initial_position
        self.initial_velocity = initial_velocity
        self.damping_coefficient = damping_coefficient
        self.g = g
        self.trajectory = None
        self.time = None
    
    def equations_of_motion(self, y, t):
        position, velocity = y
        spring_force = -self.spring_constant * position
        damping_force = -self.damping_coefficient * velocity
        net_force = spring_force + damping_force
        acceleration = net_force / self.mass
        return [velocity, acceleration]
    
    def simulate(self, time_max=10.0, num_points=500):
        self.time = np.linspace(0, time_max, num_points)
        initial_conditions = [self.initial_position, self.initial_velocity]
        solution = integrate.odeint(self.equations_of_motion, initial_conditions, self.time)
        
        self.trajectory = {
            'position': solution[:, 0],
            'velocity': solution[:, 1],
            'acceleration': np.gradient(solution[:, 1], self.time),
            'potential_energy': 0.5 * self.spring_constant * solution[:, 0]**2,
            'kinetic_energy': 0.5 * self.mass * solution[:, 1]**2
        }
        return self.time, self.trajectory
    
    def calculate_period(self):
        if self.trajectory is None:
            self.simulate()
        # Find zero crossings
        crossings = np.where(np.diff(np.sign(self.trajectory['position'])))[0]
        if len(crossings) >= 4:
            periods = np.diff(self.time[crossings[::2]])
            return np.mean(periods)
        else:
            # Use theoretical period for undamped spring
            return 2 * np.pi * np.sqrt(self.mass / self.spring_constant)

class ProjectileMotion:
    def __init__(self, initial_velocity=10.0, angle=np.pi/4, initial_height=0.0, mass=1.0, air_resistance=False, drag_coefficient=0.1, g=9.81):
        self.initial_velocity = initial_velocity
        self.angle = angle
        self.initial_height = initial_height
        self.mass = mass
        self.air_resistance = air_resistance
        self.drag_coefficient = drag_coefficient
        self.g = g
        self.trajectory = None
        self.time = None
    
    def equations_of_motion(self, y, t):
        x, vx, y_pos, vy = y
        
        if self.air_resistance:
            # Calculate drag force
            speed = np.sqrt(vx**2 + vy**2)
            drag = self.drag_coefficient * speed
            ax = -drag * vx / self.mass
            ay = -self.g - (drag * vy / self.mass)
        else:
            ax = 0
            ay = -self.g
        
        return [vx, ax, vy, ay]
    
    def simulate(self, time_max=10.0, num_points=500):
        self.time = np.linspace(0, time_max, num_points)
        vx0 = self.initial_velocity * np.cos(self.angle)
        vy0 = self.initial_velocity * np.sin(self.angle)
        initial_conditions = [0, vx0, self.initial_height, vy0]
        
        solution = integrate.odeint(self.equations_of_motion, initial_conditions, self.time)
        
        # Stop simulation when hitting the ground
        ground_hit = np.where(solution[:, 2] <= 0)[0]
        if len(ground_hit) > 0:
            stop_idx = ground_hit[0] + 1
            self.time = self.time[:stop_idx]
            solution = solution[:stop_idx]
        
        self.trajectory = {
            'x': solution[:, 0],
            'y': solution[:, 2],
            'vx': solution[:, 1],
            'vy': solution[:, 3],
            'speed': np.sqrt(solution[:, 1]**2 + solution[:, 3]**2)
        }
        return self.time, self.trajectory

class DataExporter:
    @staticmethod
    def export_to_csv(experiment, filename="experiment_data.csv"):
        if experiment.trajectory is None:
            experiment.simulate()
        
        data = {"time": experiment.time}
        data.update(experiment.trajectory)
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        return df

class DataAnalyzer:
    @staticmethod
    def fit_data(time, y, model="linear"):
        if model == "linear":
            coefficients = np.polyfit(time, y, 1)
            fit_func = np.poly1d(coefficients)
        elif model == "quadratic":
            coefficients = np.polyfit(time, y, 2)
            fit_func = np.poly1d(coefficients)
        elif model == "sine":
            # Fit sine wave: A*sin(wt + phi) + C
            # First estimate frequency from data
            fft = np.fft.fft(y)
            frequencies = np.fft.fftfreq(len(time), time[1]-time[0])
            idx = np.argmax(np.abs(fft[1:])) + 1
            w = 2 * np.pi * abs(frequencies[idx])
            
            # Use least squares to fit amplitude, phase, and offset
            def sine_func(t, A, phi, C):
                return A * np.sin(w * t + phi) + C
            
            from scipy.optimize import curve_fit
            initial_guess = [np.max(y) - np.min(y), 0, np.mean(y)]
            coefficients, _ = curve_fit(sine_func, time, y, p0=initial_guess)
            fit_func = lambda t: sine_func(t, *coefficients)
        else:
            raise ValueError(f"Unknown model: {model}")
        
        return fit_func, coefficients
    
    @staticmethod
    def calculate_error(y_true, y_pred):
        mse = np.mean((y_true - y_pred)**2)
        rmse = np.sqrt(mse)
        mae = np.mean(np.abs(y_true - y_pred))
        r2 = 1 - (np.sum((y_true - y_pred)**2) / np.sum((y_true - np.mean(y_true))**2))
        
        return {
            "mse": mse,
            "rmse": rmse,
            "mae": mae,
            "r2": r2
        }
