import sys
import os
import subprocess
import numpy as np
import tkinter as tk
from tkinter import messagebox
from PyQt5 import QtWidgets, QtCore
from func_tools import read_rtkpos, ecef2enu, ecef2llh, getPE95, read_rtpos
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QGridLayout
from PyQT_Form import Ui_Form
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import re
import math
import pickle
from matplotlib.ticker import MultipleLocator
from func_ecef2enu import ECEF_to_ENU_pkl

# 设置字体，替换为包含全角冒号的字体文件路径
plt.rcParams['font.sans-serif'] = ['SimHei']  # 示例：使用中文字体“宋体”
plt.rcParams['axes.unicode_minus'] = False  # 用于处理负号显示的问题


def sat2sys(sat_index):
    if sat_index < 32:
        return ['G', sat_index + 1]
    elif sat_index >= 32 and sat_index < 68:
        return ['E', sat_index - 31]
    elif sat_index >= 68 and sat_index < 131:
        return ['C', sat_index - 67]


f1 = 1575.42e6  # L1
f2 = 1176.45e6  # L5
c = 2.99792458e8
wave_length1 = c / f1  # L1
wave_length2 = c / f2  # L5
gamma = (f1 * f1) / (f2 * f2)

if __name__ == '__main__':
    #  数据根目录''
    obs_path = r'D:\zly\deskdop\RT_Data\base\result\result\2025\175_only_test\175.GEC.L1L5.obs.pkl'
    out_path_SF = r"D:\zly\deskdop\RT_Data\hzsz\伪距差\20250624\单频"
    out_path_DF = r"D:\zly\deskdop\RT_Data\hzsz\伪距差\20250624\双频"

    with open(obs_path, 'rb') as f:
        obs_array = pickle.load(f)
    # obs_array = obs_array[np.where(obs_array[:, 0] != 0)[0], :]

    mod = 0  # 0: L1 1：组合
    if mod == 0:
        if not os.path.exists(out_path_SF):
            os.makedirs(out_path_SF)
    else:
        if not os.path.exists(out_path_SF):
            os.makedirs(out_path_SF)
    plot = 1

    length = len(obs_array)
    time = np.full(length, np.nan)
    obs_L1 = np.zeros([131, length])
    obs_L5 = np.zeros([131, length])
    obs_c = np.zeros([131, length])  # pc = (gamma * obs1 - obs2) / (gamma - 1.0)
    sat_visible = []

    num_L1 = 0
    num_L5 = 0
    num_Lc = 0

    diff_obs_L1 = np.full((131, length), np.nan)
    diff_obs_L5 = np.full((131, length), np.nan)
    diff_obs_c = np.full((131, length), np.nan)

    start = -1
    end = -1
    valid = 0
    valid_flag = 0

    # 数据可用率

    sat_sys = [[] for _ in range(131)]
    for i in range(131):
        res = sat2sys(i)
        sat_sys[i] = res

    for i in range(length):
        # if i < 49620 or i > 70000:
        #     continue
        for j in range(131):
            if mod == 1:
                if obs_array[i][j * 6 + 3] != 0 and obs_array[i][j * 6 + 4] != 0:
                    if valid_flag == 0:
                        valid_flag = 1
                        valid += 1
                        if start == -1 or i < start:
                            start = i
                        if i > end:
                            end = i

                    if j not in sat_visible:
                        sat_visible.append(j)
                    time[i] = i
                    obs_L1[j][i] = obs_array[i][j * 6 + 3]
                    obs_L5[j][i] = obs_array[i][j * 6 + 4]
                    obs_c[j][i] = (gamma * obs_array[i][j * 6 + 3] - obs_array[i][j * 6 + 4]) / (gamma - 1.0)

                    if i >= 1 and obs_L1[j][i - 1] != 0 and obs_L5[j][i - 1] != 0:
                        diff_obs_L1[j][i] = obs_L1[j][i] - obs_L1[j][i - 1]
                        diff_obs_L5[j][i] = obs_L5[j][i] - obs_L5[j][i - 1]
                        diff_obs_c[j][i] = obs_c[j][i] - obs_c[j][i - 1]
            elif mod == 0:
                if obs_array[i][j * 6 + 3] != 0:
                    if valid_flag == 0:
                        valid_flag = 1
                        valid += 1
                        if start == -1 or i < start:
                            start = i
                        if i > end:
                            end = i

                    if j not in sat_visible:
                        sat_visible.append(j)
                    time[i] = i
                    obs_L1[j][i] = obs_array[i][j * 6 + 3]
                    if i >= 1 and obs_L1[j][i - 1] != 0:
                        diff_obs_L1[j][i] = obs_L1[j][i] - obs_L1[j][i - 1]
        valid_flag = 0
    print("起始时间：", start, "结束时间：", end, "持续时间", end - start + 1)
    print("obs有效历元个数", valid)

    if plot == 0:
        sys.exit()

    for i in sat_visible:
        if mod == 0:
            if sat_sys[i][0] == "E":
                continue
            plt.plot(time, diff_obs_L1[i, :], label='L1频点伪距差', marker='o', markersize=1)
            # plt.plot(list_index[plot_index], sat_elevation_plot[plot_index], label='卫星仰角')
            # plt.ylim([-200, 200])
            plt.xlim([start, end])
            plt.xlabel('历元/s', fontsize=10)
            # plt.gca().yaxis.set_major_locator(MultipleLocator(100))
            plt.ylabel('伪距差/m', fontsize=10)
            plt.title(sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L1频点伪距差', fontsize=15)
            plt.legend(loc='upper right', fontsize=10)
            plt.savefig(out_path_SF + "\\" + sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L1频点伪距差');
            plt.clf()

        elif mod == 1:
            if sat_sys[i][0] == "E":
                continue
            # plt.plot(time, diff_obs_L1[i, :], label='L1频点伪距差', marker='o', markersize=1)
            # # plt.plot(list_index[plot_index], sat_elevation_plot[plot_index], label='卫星仰角')
            # # plt.ylim([-200, 200])
            # plt.xlim([start, end])
            # plt.xlabel('历元/s', fontsize=10)
            # plt.ylabel('伪距差/m', fontsize=10)
            # plt.title(sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L1频点伪距差', fontsize=15)
            # plt.legend(loc='upper right', fontsize=10)
            # plt.savefig(
            #     r"D:\zly\deskdop\RT_Data\hzsz\伪距差\20250528\双频" + "\\" + sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L1频点伪距差');
            # plt.clf()

            plt.plot(time, diff_obs_L5[i, :], label='L5频点伪距差', marker='o', markersize=1)
            plt.xlabel('历元/s', fontsize=10)
            plt.ylabel('伪距差/m', fontsize=10)
            # plt.gca().yaxis.set_major_locator(MultipleLocator(100))
            plt.xlim([start, end])
            plt.title(sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L5频点伪距差', fontsize=15)
            plt.legend(loc='upper right', fontsize=10)
            plt.savefig(out_path_DF + "\\" + sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星L5频点伪距差');
            plt.clf()
            #  plt.show()

            # plt.plot(time, diff_obs_c[i, :], label='组合频点伪距差', marker='o', markersize=1)
            # plt.xlabel('历元/s', fontsize=10)
            # plt.ylabel('伪距差/m', fontsize=10)
            # # plt.gca().yaxis.set_major_locator(MultipleLocator(100))
            # plt.xlim([start, end])
            # plt.title(sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星组合频点伪距差', fontsize=15)
            # plt.legend(loc='upper right', fontsize=10)
            # plt.savefig(
            #     r"D:\zly\deskdop\RT_Data\hzsz\伪距差\20250528\双频" + "\\" + sat_sys[i][0] + str(sat_sys[i][1]) + '号卫星组合频点伪距差');
            # plt.clf()
