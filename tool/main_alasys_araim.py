import numpy as np
import math
import matplotlib.pyplot as plt
from pylab import *
from matplotlib.figure import Figure
from func_tools import read_rtkpos, ecef2enu, ecef2llh, UTC2SEC, llh2ecef

# 设置字体，替换为包含全角冒号的字体文件路径
plt.rcParams['font.sans-serif'] = ['SimHei']  # 示例：使用中文字体“宋体”
plt.rcParams['axes.unicode_minus'] = False  # 用于处理负号显示的问题

class rt_pos():
    def __init__(self):
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.route = None # 0=NPA；1=APV-I；2=LPV-200
        self.freq = None
        self.alg = None  # S:SF BDSBAS R:RAIM D:DFMC BDSBAS A:ARAIM P:SPP
        self.satnum = None
        self.HPL = None
        self.VPL = None
        self.status = None  # S（安全）、C（完好性不可用）、U（导航告警）、V（导航状态无效）
        self.HDOP = None
        self.VDOP = None
        self.PDOP = None
        self.sat_exclude = []
        self.satlist = []

def plot_cep(e, n, u, s, labelsize, font1):
    accuracy_level_95 = 95
    accuracy_level_999 = 99.9
    accuracy_level_99999 = 99.999

    h = np.sqrt(e ** 2 + n ** 2)
    h0 = h[~np.isnan(h)]  # 消除NAN
    h_index = np.argsort(h0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
    h_sorted = h0[h_index]  # 从小到大排列
    h_sorted.sort()
    idx95 = int(len(h0) * float(accuracy_level_95) / 100)
    idx999 = int(len(h0) * float(accuracy_level_999) / 100)
    idx99999 = int(len(h0) * float(accuracy_level_99999) / 100)
    HPE95 = h_sorted[idx95]
    HPE999 = h_sorted[idx999]
    HPE99999 = h_sorted[idx99999]
    print('*HPE95：', HPE95)
    print('*HPE99.9：', HPE999)
    print('*HPE99.999：', HPE99999)
    print('*HPEmax', np.max(h_sorted))

    v = np.sqrt(e ** 2 + n ** 2 + u ** 2)
    v0 = v[~np.isnan(v)]  # 消除NAN
    v_index = np.argsort(v0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
    v_sorted = v0[v_index]  # 从小到大排列
    v_sorted.sort()
    idxv95 = int(len(v0) * float(accuracy_level_95) / 100)
    idxv999 = int(len(h0) * float(accuracy_level_999) / 100)
    idxv99999 = int(len(h0) * float(accuracy_level_99999) / 100)
    VPE95 = v_sorted[idxv95]
    VPE999 = v_sorted[idxv999]
    VPE99999 = v_sorted[idxv99999]
    print('*VPE95：', VPE95)
    print('*VPE99.9：', VPE999)
    print('*VPE99.999：', VPE99999)
    print('*VPEmax', np.max(v_sorted))

    u0 = u[~np.isnan(u)]  # 消除NAN
    u0 = np.sqrt(u0 ** 2)
    u_index = np.argsort(u0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
    u_sorted = u0[u_index]  # 从小到大排列
    u_sorted.sort()
    idxu95 = int(len(u0) * float(accuracy_level_95) / 100)
    idxu999 = int(len(u0) * float(accuracy_level_999) / 100)
    idxu99999 = int(len(u0) * float(accuracy_level_99999) / 100)
    UPE95 = u_sorted[idxu95]
    UPE999 = u_sorted[idxu999]
    UPE99999 = u_sorted[idxu99999]
    print('*UPE95：', UPE95)
    print('*UPE99.9：', UPE999)
    print('*UPE99.999：', UPE99999)
    print('*UPEmax', np.max(u_sorted))

    plt.figure(figsize=(6, 6))
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.scatter(e, n, s=s)
    plt.xlim(-5, 5)
    plt.ylim(-5, 5)
    plt.xlabel('东向误差/m', fontsize=labelsize)
    plt.ylabel('北向误差/m', fontsize=labelsize)

    delta_e = delta_n = np.arange(-HPE95 - 1, HPE95 + 1, HPE95 * 0.1)
    delta_E, delta_N = np.meshgrid(delta_e, delta_n)
    contour = plt.contour(delta_E, delta_N, sqrt(delta_E ** 2 + delta_N ** 2), [HPE95],
                          colors='r')  # x**2 + y**2 = HPE**2 的圆形
    plt.clabel(contour, fontsize=10, colors='r', inline=True, fmt="%.3f")
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.grid()
    plt.tight_layout()
    plt.show()


def plot_enu_pos(e, n, u, epoch, day_num, linewidth, labelsize):
    plt.figure(3, figsize=(16, 9))
    ax1 = plt.subplot(2, 2, 1)
    ax2 = plt.subplot(2, 2, 2)
    ax3 = plt.subplot(2, 2, 3)
    ax4 = plt.subplot(2, 2, 4)

    plt.sca(ax1)
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, e, label='东向定位误差', linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(epoch, n, label='北向定位误差', linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(epoch, u, label='天向定位误差', linewidth=linewidth, linestyle='None', marker='o')

    plt.title('接收机东北天定位误差', fontsize=labelsize)
    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('定位误差/m', fontsize=labelsize)
    plt.xlim([46000, 48000])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-10, 10)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax2)
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, u, 'g', label='天向定位误差', linewidth=linewidth)

    plt.title('天向定位误差', fontsize=labelsize)

    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('天向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-5, 5)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax3)
    # ax = plt.gca()
    # ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    # ax.spines['left'].set_linewidth(2)
    # ax.spines['top'].set_linewidth(2)
    # ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, e, label='东向定位误差', linewidth=linewidth)

    plt.title('东向定位误差', fontsize=labelsize)

    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('东向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-5, 5)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax4)
    # ax = plt.gca()
    # ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    # ax.spines['left'].set_linewidth(2)
    # ax.spines['top'].set_linewidth(2)
    # ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, n, 'orange', label='北向定位误差', linewidth=linewidth)

    plt.title('北向定位误差', fontsize=labelsize)

    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('北向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-5, 5)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)
    plt.tight_layout()
    plt.show()

def read_rtpos(RT_relpath):
    index = 0
    user_rtpos = [rt_pos() for _ in range(172800)]
    with open(RT_relpath, 'r') as file:
        while True:
            line = file.readline()
            if not line:
                break
            parts = re.split(r'[,*]', line)
            if parts[0] == '$PBH1':
                user_rtpos[index].UTC = UTC2SEC(int(float(parts[1])))
                lat_flag = 1 if parts[3] == 'N' else -1
                if parts[3] != 'N':
                    print(parts[3])
                lat = lat_flag * int(parts[2][0:2]) + float(parts[2][2:10]) / 60
                lon_flag = 1 if parts[5] == 'E' else -1
                lon = lon_flag * int(parts[4][0:3]) + float(parts[4][3:11]) / 60
                Height = float(parts[6])

                user_rtpos[index].llh = [lat, lon, Height]
                user_rtpos[index].xyz = llh2ecef([lat, lon, Height])
            elif parts[0] == '$PBH2':
                UTC2 = UTC2SEC(int(float(parts[1])))
                if UTC2 != user_rtpos[index].UTC:
                    user_rtpos[index].UTC = UTC2
                if UTC2 < 42900:
                    continue
                user_rtpos[index].route = int(parts[8]) # 0=NPA；1=APV-I；2=LPV-200
                user_rtpos[index].freq = parts[9][0]
                user_rtpos[index].alg = parts[9][1]
                numbers = re.findall(r'\d+', parts[10])
                user_rtpos[index].satnum = [int(numbers[i]) for i in range(3)]
                user_rtpos[index].HPL = float(parts[11])
                user_rtpos[index].VPL = float(parts[13])
                user_rtpos[index].status = parts[15]
                user_rtpos[index].PDOP = float(parts[16])
                user_rtpos[index].HDOP = float(parts[17])
                user_rtpos[index].VDOP = float(parts[18])
                # 读取所有可见卫星
                current_position = file.tell()  # 记录当前文件指针位置
                line = file.readline()  # 读取一行
                line = file.readline()
                parts = re.split(r'\s+', line)  # 按空格将字符串分割成多个部分
                if parts and parts[0] and parts[0][0].isdigit():
                    for part in parts:
                        if part.isdigit():
                            user_rtpos[index].satlist.append(int(part))
                else:
                    # 需要退回时
                    file.seek(current_position)  # 返回到之前记录的位置
                # 读取是否排除卫星
                current_position = file.tell()  # 记录当前文件指针位置
                line = file.readline()  # 读取一行
                line = file.readline()
                parts = re.split(r'\s+', line)  # 按空格将字符串分割成多个部分
                if parts and parts[0] and parts[0][0].isdigit():
                    for part in parts:
                        if part.isdigit():
                            user_rtpos[index].sat_exclude.append(int(part))
                else:
                    # 需要退回时
                    file.seek(current_position)  # 返回到之前记录的位置

                index += 1
            else:
                pass
        return user_rtpos[0:index], index

pos_hkcl = [-2392740.9396, 5397563.0493, 2404757.8653]
pos_hknp = [-2392360.2537, 5400226.2534, 2400094.4576]
pos_hksl = [-2393382.4175, 5393861.1745, 2412592.4105]
pos_hksc = [-2414266.9197, 5386768.9868, 2407460.0314]
pos_hzsz = [-2195022.2175, 4389741.4363, 4059881.9394]
pos_thhy = [-2172168.648, 4386003.414, 4076150.969]
pos_12_24_base = [-2188244.49280000,4394580.31070000,4058223.28940000]

if __name__ == '__main__':
    # 用真值评估结果
    # root = r'D:\RTK\results-slnp.pos'
    # root_spp = r'D:\RTK\results.pos'
    # root_rtk = r'D:\zly\deskdop\RTKLib\lab\Project1\Project1\result.pos'
    '运行参数设置'
    root_rtk = r'D:\zly\deskdop\RTKUI\result\20241224\RTK_result_3_前向（优）.pos'
    # root_rt_python = r"E:\receiver_bin\BD_SBAS_win\RT_Position_AIR20\data\post\SPP.gga"
    root_rt_python = r"D:\zly\deskdop\RT_Data\rover\result\result\2025\063\dfsbas_pos_datatest.txt"
    root_rt_C = r"E:\receiver_bin\BD_SBAS_win-02-21\RT_Position_AIR20\data\post\0304跑车DFSBAS新.gga"
    # root_rt_C = r"E:\receiver_bin\BD_SBAS_win\RT_Position_AIR20\data\post\ARAIM.gga"
    # root_rtk = r'D:\zly\deskdop\RTKUI\result\20241224\RTK_result.pos'
    station_flag = 0  # 1:使用已知位置真值 0:用定位均值作为真值

    interval = 1

    # user_rtkpos, epoch_num = read_rtkpos(root_rtk)
    user_rtpos1, epoch_num1 = read_rtpos(root_rt_python)
    user_rtpos2, epoch_num2 = read_rtpos(root_rt_C)

    # 首先筛选有效定位历元
    i = 0
    j = 0
    index1 = []
    index2 = []
    index1_ex = []
    index2_ex = []
    # error_enu = np.zeros([epoch_num, 3])
    difference_satlist_epoch = []

    for i in range(epoch_num1) :
        if user_rtpos1[i].status != 'V' and user_rtpos1[i].llh[0] != 0:
            index1.append(i)
        else:
            index1_ex.append(user_rtpos1[i].UTC)
    user_rtpos1 = [user_rtpos1[i] for i in index1]
    epoch_num1 = len(user_rtpos1)

    for j in range(epoch_num2) :
        # if user_rtpos2[j].status != 'V' and user_rtpos2[j].PDOP <= 6:
        if user_rtpos2[j].status != 'V':
            index2.append(j)
        else :
            index2_ex.append(user_rtpos2[j].UTC)
    user_rtpos2 = [user_rtpos2[j] for j in index2]
    epoch_num2 = len(user_rtpos2)

    # 首先检查可见卫星是否完全相同
    i = 0
    j = 0
    index = 0
    difference_satlist_epoch = []
    while i < epoch_num1 and j < epoch_num2:
        if user_rtpos1[i].UTC == user_rtpos2[j].UTC and user_rtpos1[i].satlist:
            sat_all_1 = user_rtpos1[i].satlist + user_rtpos1[i].sat_exclude
            sat_all_2 = user_rtpos2[j].satlist + user_rtpos2[j].sat_exclude
            sat_all_1.sort()
            sat_all_2.sort()
            if sat_all_1 != sat_all_2:
                print("时间UTC:", user_rtpos1[i].UTC, "可见卫星：", sat_all_1,
                      "--", sat_all_2)
                difference_satlist_epoch.append(user_rtpos1[i].UTC)
                index = index + 1
            i += 1
            j += 1
        elif user_rtpos1[i].UTC < user_rtpos2[j].UTC:
            i += 1
        else:
            j += 1

    # 检查排除故障卫星是否完全相同
    i = 0
    j = 0
    index = 0
    difference_satex_epoch = []
    while i < epoch_num1 and j < epoch_num2:
        if user_rtpos1[i].UTC == user_rtpos2[j].UTC and user_rtpos1[i].sat_exclude:
            if user_rtpos1[i].sat_exclude != user_rtpos2[j].sat_exclude:
                print("时间UTC:", user_rtpos1[i].UTC, "排除故障卫星：", user_rtpos1[i].sat_exclude, "--", user_rtpos2[j].sat_exclude)
                difference_satex_epoch.append(user_rtpos1[i].UTC)
                index = index + 1
            i += 1
            j += 1
        elif user_rtpos1[i].UTC < user_rtpos2[j].UTC:
            i += 1
        else:
            j += 1

    # 检查定位结果是否完全相同
    i = 0
    j = 0
    index = 0
    difference_pos_epoch = []
    while i < epoch_num1 and j < epoch_num2:
        if user_rtpos1[i].UTC == user_rtpos2[j].UTC :
            if user_rtpos1[i].llh != user_rtpos2[j].llh:
                print("时间UTC:", user_rtpos1[i].UTC, "定位结果：", user_rtpos1[i].llh, "--", user_rtpos2[j].llh)
                difference_pos_epoch.append(user_rtpos1[i].UTC)
                index = index + 1
            i += 1
            j += 1
        elif user_rtpos1[i].UTC < user_rtpos2[j].UTC:
            i += 1
        else:
            j += 1

    # 检查保护级是否完全相同
    i = 0
    j = 0
    index = 0
    difference_pl_epoch = []
    while i < epoch_num1 and j < epoch_num2:
        if user_rtpos1[i].UTC == user_rtpos2[j].UTC:
            if user_rtpos1[i].HPL != user_rtpos2[j].HPL or user_rtpos1[i].VPL != user_rtpos2[j].VPL:
                print("时间UTC:", user_rtpos1[i].UTC, "水平保护级：", user_rtpos1[i].HPL, "--",
                      user_rtpos2[j].HPL, "垂直保护级", user_rtpos1[i].VPL, "--", user_rtpos2[j].VPL)
                difference_pl_epoch.append(user_rtpos1[i].UTC)
                index = index + 1
            i += 1
            j += 1
        elif user_rtpos1[i].UTC < user_rtpos2[j].UTC:
            i += 1
        else:
            j += 1

    # 检查DOP是否完全相同
    i = 0
    j = 0
    index = 0
    difference_DOP_epoch = []
    while i < epoch_num1 and j < epoch_num2:
        if user_rtpos1[i].UTC == user_rtpos2[j].UTC:
            if user_rtpos1[i].HDOP != user_rtpos2[j].HDOP or user_rtpos1[i].VDOP != user_rtpos2[j].VDOP:
                print("时间UTC:", user_rtpos1[i].UTC, "HDOP：", user_rtpos1[i].HDOP, "--",
                      user_rtpos2[j].HDOP, "VDOP", user_rtpos1[i].VDOP, "--", user_rtpos2[j].VDOP)
                difference_DOP_epoch.append(user_rtpos1[i].UTC)
                index = index + 1
            i += 1
            j += 1
        elif user_rtpos1[i].UTC < user_rtpos2[j].UTC:
            i += 1
        else:
            j += 1
    pass





