import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib as plt
from settings import save_flag, save_headpath, time_valid_pucheng1, time_valid_pucheng11
from func_time_convert import gpst2time, time2epoch
from pylab import *
from func_tools import UTC2SEC, llh2ecef

# 设置字体，替换为包含全角冒号的字体文件路径
plt.rcParams['font.sans-serif'] = ['SimHei']  # 示例：使用中文字体“宋体”
plt.rcParams['axes.unicode_minus'] = False  # 用于处理负号显示的问题

s = 1
linewidth = 1.5
labelsize = 25

time_limit = time_valid_pucheng11
num = np.zeros(86400)

class igp_class():
    def __init__(self):
        self.UTC = 0
        self.block = 0
        self.band = 0

if __name__ == "__main__":
    path = r"D:\\zly\\deskdop\\RT_Data\\igp\\igp.txt"
    fig_path = r"D:\\zly\\deskdop\\RT_Data\\igp"

    user_igp = [igp_class() for _ in range(86400)]

    band_kind = []
    block_kind = []
    with open(path, "r") as file:
        while True:
            line = file.readline()
            if not line:
                break
            UNIX_time = int(line[5: 16])
            epoch_time = time2epoch(UNIX_time)
            UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]

            band = int(line[21: 22])
            block = int(line[29: 30])

            user_igp[UTC].UTC = UTC
            user_igp[UTC].band = band
            user_igp[UTC].block = block

            if block not in block_kind:
                block_kind.append(block)
            if band not in band_kind:
                band_kind.append(band)

    user_igp_new = user_igp
    # user_igp_new = [user_igp[i] for i in time_limit]

    time_plot = time_limit
    time_count = 0
    for block in block_kind:
        for band in band_kind:
            timeover = np.full(len(user_igp_new), np.nan)
            for i in range(len(user_igp_new)):
                if user_igp_new[i].block == block and user_igp_new[i].band == band:
                    timeover[i] = 0
                else:
                    if i != 0 and ~np.isnan(timeover[i - 1]):
                        timeover[i] = timeover[i - 1] + 1
                if ~np.isnan(timeover[i]) and timeover[i] >= 240:
                    print("UTC: ", i, " Band: ", band, " block: ", block, " timeover: ", timeover[i])

            plt.figure(figsize=(16, 9))
            ax = plt.gca()
            ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
            ax.spines['left'].set_linewidth(2)
            ax.spines['top'].set_linewidth(2)
            ax.spines['right'].set_linewidth(2)

            timeover = [timeover[i] for i in time_limit]
            plt.plot(time_plot, timeover, linewidth=linewidth)
            plt.xlabel('时间/s', fontsize=labelsize)
            plt.ylabel('距离上一次更新时间/s', fontsize=labelsize)
            plt.title("band " + str(band) + " block " + str(block) + " 更新情况", fontsize=labelsize)
            plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
            plt.legend(loc='upper right', fontsize=13)
            plt.xlim([6000, 7000])
            plt.tight_layout()
            plt.axhline(y=240, linewidth=0.8, color='red', ls="--")
            # plt.show()

            sat_fig_path = fig_path + "\\" + "band" + str(band) + "block" + str(block)
            plt.savefig(sat_fig_path, dpi=450, bbox_inches='tight')

# class var_class():
#     def __init__(self):
#         self.UTC = 0
#         self.sat = []
#         self.HPL = np.inf
#         self.VPL = np.inf
#         self.var_all = np.zeros(40)
#         self.var_flt = np.zeros(40)
#         self.var_ion = np.zeros(40)
#         self.var_trop = np.zeros(40)
#         self. var_air = np.zeros(40)
#
# if __name__ == "__main__":
#     path = r"D:\\zly\\deskdop\\RT_Data\\var_PL\\var.txt"
#     fig_path = r"D:\\zly\\deskdop\\RT_Data\\var_PL"
#     user_var = [var_class() for _ in range(86400)]
#     index = -1
#     with open(path, "r") as file:
#         while True:
#             line = file.readline()
#             if not line:
#                 break
#             if line[0 : 4] == "time":
#                 UNIX_time = int(line[6: 17])
#                 epoch_time = time2epoch(UNIX_time)
#                 UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]
#
#                 index += 1
#                 user_var[UTC].UTC = UTC
#                 user_var[UTC].HPL = float(line[17:22])
#                 user_var[UTC].VPL = float(line[23:28])
#             elif '0' <= line[0] <= '9':
#                 sat = int(line[0:2])
#                 user_var[UTC].sat.append(sat)
#                 user_var[UTC].var_all[sat] = (float(line[3:11]))
#                 user_var[UTC].var_flt[sat] = (float(line[12:20]))
#                 user_var[UTC].var_ion[sat] = (float(line[21:29]))
#                 user_var[UTC].var_trop[sat] = (float(line[30:38]))
#                 user_var[UTC].var_air[sat] = (float(line[39:47]))
#
#     user_var_new = [user_var[i] for i in time_limit]
#     time_plot = time_limit
#     for sat in range(1, 33):
#         # sat = 5
#         HPL = [var.HPL for var in user_var_new]
#         VPL = [var.VPL for var in user_var_new]
#         var_all = [var.var_all[sat] for var in user_var_new]
#         var_flt = [var.var_flt[sat]for var in user_var_new]
#         var_ion = [var.var_ion[sat] for var in user_var_new]
#         var_trop = [var.var_trop[sat] for var in user_var_new]
#         var_air = [var.var_air[sat] for var in user_var_new]
#
#         # if var_all[0] == 0:
#         #     continue
#
#         plt.figure(figsize=(16, 9))
#         ax = plt.gca()
#         ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
#         ax.spines['left'].set_linewidth(2)
#         ax.spines['top'].set_linewidth(2)
#         ax.spines['right'].set_linewidth(2)
#
#         plt.plot(time_plot, HPL, label="水平保护级", linewidth=linewidth)
#         plt.plot(time_plot, VPL, label="垂直保护级", linewidth=linewidth)
#         plt.plot(time_plot, var_all, label="G" + str(sat) + "卫星权重和", linewidth=linewidth)
#         plt.plot(time_plot, var_flt, label="SBAS差分距离改正方差", linewidth=linewidth)
#         plt.plot(time_plot, var_ion, label="SBAS电离层改正方差", linewidth=linewidth)
#         plt.plot(time_plot, var_trop, label="对流层改正方差", linewidth=linewidth)
#         plt.plot(time_plot, var_air, label="SBAS接收机误差方差", linewidth=linewidth)
#
#         # plt.plot(time_plot, var_all, label="G" + str(sat) + "卫星权重和", linewidth=linewidth, linestyle='None', marker='o')
#         # plt.plot(time_plot, var_flt, label="SBAS差分距离修正残差方差", linewidth=linewidth, linestyle='None', marker='o')
#         # plt.plot(time_plot, var_ion, label="SBAS电离层修正残差方差", linewidth=linewidth, linestyle='None', marker='o')
#         # plt.plot(time_plot, var_trop, label="对流层修正残差方差", linewidth=linewidth, linestyle='None', marker='o')
#         # plt.plot(time_plot, var_air, label="SBAS接收机误差方差", linewidth=linewidth, linestyle='None', marker='o')
#         plt.xlabel('时间/s', fontsize=labelsize)
#         plt.ylabel('保护级/m 方差/m^2', fontsize=labelsize)
#         plt.title("G" + str(sat) + "卫星权重参数及各分量变化情况", fontsize=labelsize)
#         plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
#         plt.legend(loc='upper right', fontsize=13)
#         plt.xlim([6000, 7000])
#         plt.tight_layout()
#         # plt.show()
#
#         sat_fig_path = fig_path + "\\" + "G" + str(sat)
#         plt.savefig(sat_fig_path, dpi=450, bbox_inches='tight')