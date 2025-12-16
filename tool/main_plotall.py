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


if __name__ == '__main__':
    # RAIM
    RAIM_FLAG = 0  # 0不做RAIM，1做RAIM
    # ARAIM，二者不能同时开启
    ARAIM_FLAG = 0  # 0不做ARAIM，1做ARAIM
    # SBAS
    SBAS_FLAG = 0  # 0不做SBAS，1做SBAS
    NPA_APV_FLAG = 1  # 0 is npa, 1 is apv
    #  数据根目录
    obs_root = r'D:\zly\deskdop\RT_Data\RT_result'  # 北京亦庄合众思壮

    """---------修改参数部分---------"""
    #  修改年和年积日
    year = 2024  # 选择年份
    # doy = 1  # 选择年积日
    doy = 293
    EpochInterval = 1
    # end_doy = 335
    # end_doy = start_doy + 1

    sat_type_list = ['G', 'E', 'C']  # DFMC
    # sat_type_list = ['G', 'E', '']
    # sat_type_list = ['G', '', 'C']
    # sat_type_list = ['', 'E', 'C']
    # sat_type_list = ['G', '', '']  # SF
    # sat_type_list = ['', 'E', '']
    # sat_type_list = ['', '', 'C']
    sat_types = ''
    const_num = 0  # 星座数量
    for sat_type_tmp in sat_type_list:
        if sat_type_tmp:
            sat_types += sat_type_tmp
            const_num += 1
    # 定位使用频点,['L1L5', 'L1L5', 'L1L5']表示使用GPS(L1 L5)+Galileo(E1 E5a)+BDS-3(B1C B2a)
    freq_type_list = ['L1L5', 'L1L5', 'L1L5']  # DFMC
    # freq_type_list = ['L1', 'L1', 'L1']  # SF

    """---------修改参数部分完毕---------"""
    '''计算卫星仰角'''
    user_pos_path = r'D:\zly\deskdop\RT_Data\RT_result\result\2024\293_test\293.GEC.L1L5.pos.pkl'
    sat_pos_path = r'D:\zly\deskdop\RT_Data\RT_result\result\2024\293_test\293.GEC.L1L5.satpos.pkl'
    snr_path = r'D:\zly\deskdop\RT_Data\RT_result\result\2024\293_test\293.GEC.L1L5.snr.pkl'
    with open(user_pos_path, 'rb') as f:
        user_pos_array = pickle.load(f)
    with open(sat_pos_path, 'rb') as f:
        sat_pos_array = pickle.load(f)
    with open(snr_path, 'rb') as f:
        snr_array = pickle.load(f)
    sat_elevation_array = np.zeros([86400, 131])
    list_index = np.where((~np.isnan(user_pos_array[:, 1])) & (user_pos_array[:, 1] != 0))[0]
    for i in list_index:
        for j in range(131):
            sat_elevation = np.nan
            sat_pos = sat_pos_array[i, j * 4:j * 4 + 3]
            if sat_pos[0] != 0:
                pos_sat_enu = ecef2enu(user_pos_array[i, 1:4], sat_pos[0:3])
                sat_elevation = np.arctan(pos_sat_enu[2] / math.sqrt(pos_sat_enu[0] ** 2 + pos_sat_enu[1] ** 2))
                sat_elevation = np.degrees(sat_elevation)
            sat_elevation_array[i, j] = sat_elevation

    # for i in range(0,100):
    for i in range(32, 68):
        sat_sys = sat2sys(i)
        sat_elevation_plot = sat_elevation_array[list_index, i]
        plot_index = np.where(~np.isnan(sat_elevation_plot))[0] # 排除nan值
        if len(plot_index) == 0:
            print('无'+sat_sys[0]+str(sat_sys[1])+'卫星观测值')
            # exit()
            if i == 31:
                exit()
            continue
        else:
            break

    plt.figure(1, figsize=(16, 6))
    ax = plt.gca()  # 获取边框
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)


    plt.plot(list_index, sat_elevation_array[list_index, i], label='卫星仰角')
    # plt.plot(list_index[plot_index], sat_elevation_plot[plot_index], label='卫星仰角')
    plt.ylim([0, 90])
    plt.xlim([list_index[plot_index[0]], list_index[plot_index[-1]]])
    plt.xlabel('历元/s', fontsize=15)
    plt.ylabel('卫星仰角/度', fontsize=15)
    # plt.title('{0}号卫星仰角随时间变化'.format(i + 1), fontsize=20)
    plt.title(sat_sys[0]+str(sat_sys[1])+'号卫星仰角随时间变化', fontsize=20)
    plt.legend(loc='upper right', fontsize=15)
    plt.show()

    # plt.sca(ax2)
    plt.figure(1, figsize=(16, 6))
    ax = plt.gca()  # 获取边框
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(list_index, snr_array[list_index, i * 2 + 1], label='L1频点载噪比', zorder=2, alpha=0.7)
    plt.plot(list_index, snr_array[list_index, i * 2 + 2], label='L5频点载噪比', zorder=1, alpha=0.7)
    plt.ylim([0, 60])
    plt.xlim([list_index[plot_index[0]], list_index[plot_index[-1]]])
    plt.xlabel('历元/s', fontsize=15)
    plt.ylabel('卫星载噪比/dB', fontsize=15)
    plt.title(sat_sys[0]+str(sat_sys[1])+'卫星仰角随时间变化'.format(i + 1), fontsize=20)
    plt.legend(loc='upper right', fontsize=15)
    plt.show()
    pass
    # ECEF_to_ENU_pkl(obs_root, year, doy, sat_types, 1, RAIM_FLAG, ARAIM_FLAG, SBAS_FLAG, freq_type_list,
    #                 NPA_APV_FLAG)  # 0用rinex站点，1用定位结果
