import numpy as np
import math
import matplotlib.pyplot as plt
from pylab import *
from matplotlib.figure import Figure
from func_tools import ecef2enu, ecef2llh
from func_time_convert import gpst2time, time2epoch

# 设置字体，替换为包含全角冒号的字体文件路径
plt.rcParams['font.sans-serif'] = ['SimHei']  # 示例：使用中文字体“宋体”
plt.rcParams['axes.unicode_minus'] = False  # 用于处理负号显示的问题


class rtk_pos():
    def __init__(self):
        self.gpstweek = None
        self.gpstsec = None
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.Q = None


def read_rtkpos(root):
    index = 0
    user_rtkpos = [rtk_pos() for _ in range(172800)]
    cnt = 0
    with (open(root, 'rb') as file):
        while True:
            line = file.readline()
            if not line:
                break
            if line[0] <= 57 and line[0] >= 48:
                week = int(line[0:4])
                tow = int(float(line[5:15]))
                # Q = int(line[74:75])  # for PPP
                # Q = int(line[63:64])  # for RTK
                Q = 0
                UNIX_time = gpst2time(week, tow)
                epoch_time = time2epoch(UNIX_time)
                UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]

                if UTC == 0:
                    cnt += 1
                UTC += cnt * 86400
                user_rtkpos[index].gpstweek = week
                user_rtkpos[index].gpstsec = tow
                user_rtkpos[index].UTC = UTC
                user_rtkpos[index].xyz[0] = (float(line[17:30]))
                user_rtkpos[index].xyz[1] = (float(line[33:45]))
                user_rtkpos[index].xyz[2] = (float(line[48:60]))
                user_rtkpos[index].llh = ecef2llh(user_rtkpos[index].xyz)
                user_rtkpos[index].llh[0] = user_rtkpos[index].llh[0] * 180 / pi
                user_rtkpos[index].llh[1] = user_rtkpos[index].llh[1] * 180 / pi

                user_rtkpos[index].Q = Q

                index += 1
    return user_rtkpos[0:index], index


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
    plt.xlim(-0.5, 0.5)
    plt.ylim(-0.5, 0.5)
    plt.xlabel('东向误差/m', fontsize=labelsize)
    plt.ylabel('北向误差/m', fontsize=labelsize)

    delta_e = delta_n = np.arange(-HPE95 - 0.5, HPE95 + 0.5, HPE95 * 0.1)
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

    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('接收机东北天定位误差', fontsize=labelsize)
    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('定位误差/m', fontsize=labelsize)
    # plt.xlim([46000, 48000])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-30, 30)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax2)
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, u, 'g', label='天向定位误差', linewidth=linewidth)
    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('天向定位误差', fontsize=labelsize)
    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('天向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-30, 30)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax3)
    # ax = plt.gca()
    # ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    # ax.spines['left'].set_linewidth(2)
    # ax.spines['top'].set_linewidth(2)
    # ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, e, label='东向定位误差', linewidth=linewidth)
    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('东向定位误差', fontsize=labelsize)

    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('东向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-30, 30)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.sca(ax4)
    # ax = plt.gca()
    # ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    # ax.spines['left'].set_linewidth(2)
    # ax.spines['top'].set_linewidth(2)
    # ax.spines['right'].set_linewidth(2)

    plt.plot(epoch, n, 'orange', label='北向定位误差', linewidth=linewidth)
    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('北向定位误差', fontsize=labelsize)

    plt.xlabel('历元/s', fontsize=labelsize)
    plt.ylabel('北向误差/m', fontsize=labelsize)
    # plt.xlim([0, 3600])
    # plt.xticks(range(0, 3600, 600))
    plt.ylim(-30, 30)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)
    plt.tight_layout()
    plt.show()


def judge_conv(bool_conv, window, cur_time):
    res = True
    for i in range(window):
        if cur_time + i >= len(bool_conv):
            return False
        res = res and bool_conv[cur_time + i]
        if res == False:
            break
    return res


pos_hkcl = [-2392740.9396, 5397563.0493, 2404757.8653]
pos_hknp = [-2392360.2537, 5400226.2534, 2400094.4576]
pos_hksl = [-2393382.4175, 5393861.1745, 2412592.4105]
pos_hksc = [-2414266.9197, 5386768.9868, 2407460.0314]
pos_hzsz = [-2195022.2175, 4389741.4363, 4059881.9394]
pos_thhy = [-2172168.648, 4386003.414, 4076150.969]  # 唯实坐标
pos_12_24 = [-2188244.49280000, 4394580.31070000, 4058223.28940000]
pos_bhws1 = [-2172168.4088, 4386003.2130, 4076150.9375]  # 唯实静态ppp结果
pos_bhws2 = [-2172168.4295, 4386003.2235, 4076150.9453]
pos_xian = [-1757372.4996, 4937774.6432, 3623062.3090]
pos_sfzx = [-1754370.6396, 4939441.8589, 3622287.6665]  # 试飞中心
# pos_sfzx_base = [-1753094.2237, 4940203.1565, 3621855.7953]  # -1753094.1625   4940203.1056   3621855.7540
pos_sfzx_basePPP = [-1753094.0341, 4940202.9494, 3621855.6522]
pos_sfzx_basertk = [-1753093.2649, 4940203.0194, 3621855.7883]
# pos_sfzx_roverPPP = [-1753207.8123, 4939966.1434, 3622095.0604] # -1753207.8910, 4939972.4642, 3622094.8681
# pos_sfzx_roverrtk = [-1753209.6474, 4939972.1638, 3622095.4818]

if __name__ == '__main__':
    '运行参数设置'
    root_rtk = r'D:\zly\deskdop\RT_Data\BG_S_PPP_DF_results.pos'
    # root_rtk = r'D:\zly\deskdop\RT_Data\base\20250610\BG_S_PPP_DF_results.pos'
    # root_rtk = r'D:\zly\deskdop\RT_Data\hzsz\RTK_result\中长基线\rover2_kin_ins_0.pos'
    # root_rtk = r'D:\zly\deskdop\RT_Data\hzsz\RTK_result\0基线\base2_kin_ins_0.pos'
    station_flag = 1  # 1:使用已知位置真值 0:用定位均值作为真值
    station = pos_sfzx_basertk
    iter = 1 if station_flag == 1 else 5

    start = -1
    end = -1
    valid = []
    valid_flag = 0

    interval = 1
    user_rtkpos, epoch_num = read_rtkpos(root_rtk)
    user_rtk = [user_rtkpos[i].xyz for i in range(epoch_num)]
    user_rtk = np.array(user_rtk)
    epoch_Q_rtk = [user_rtkpos[i].Q for i in range(epoch_num)]
    epoch_Q_rtk = np.array(epoch_Q_rtk)
    time_index = np.full(epoch_num, np.nan)
    error_e = np.zeros(epoch_num)
    error_n = np.zeros(epoch_num)
    error_u = np.zeros(epoch_num)
    sph = np.zeros(epoch_num)
    cep = np.zeros(epoch_num)
    epoch = range(0, epoch_num * interval, interval)
    epoch_conv = range(epoch_num)
    thre_conv = 0.3
    window = 300
    bool_conv = np.full(epoch_num, False)

    # print('总历元数', epoch_num, '历元开始', time_index[0], '历元结束', time_index[-1])
    for i in range(iter):
        if station_flag == 0:
            station = [mean(user_rtk[epoch_conv, 0]), mean(user_rtk[epoch_conv, 1]), mean(user_rtk[epoch_conv, 2])]
        print(station)
        print(epoch_conv)
        epoch_conv = []
        for index in range(epoch_num):
            # enu = ecef2enu([user_x_rtk[index], user_y_rtk[index], user_z_rtk[index]],
            #                [user_x_spp[index], user_y_spp[index], user_z_spp[index]])
            # if user_rtkpos[index].UTC < 49620:
            #     continue
            # if user_rtkpos[index].UTC > 57500:
            #     pass
            if user_rtkpos[index].xyz[0] != 0:
                valid.append(index)
                if start == -1 or start > user_rtkpos[index].UTC:
                    start = user_rtkpos[index].UTC  # 起始时间
                if user_rtkpos[index].UTC > end:
                    end = user_rtkpos[index].UTC  # 结束时间
                enu = ecef2enu(station, user_rtkpos[index].xyz)

                if fabs(enu[0]) < thre_conv and fabs(enu[1]) < thre_conv and fabs(enu[2]) < thre_conv:
                    bool_conv[index] = True
                    epoch_conv.append(index)

                time_index[index] = user_rtkpos[index].UTC
                error_e[index] = (enu[0])
                error_n[index] = (enu[1])
                error_u[index] = (enu[2])

        for index in range(epoch_num):
            if judge_conv(bool_conv, window, index):
                time_conv = user_rtkpos[index].UTC  # 收敛时刻
                break

        index = 0
        for e, n, u, Q2 in zip(error_e, error_n, error_u, epoch_Q_rtk):
            cep[index] = (math.sqrt(e ** 2 + n ** 2))
            index += 1
        # plt.plot(time_index, cep)
        # plt.title('水平定位误差/m')
        # plt.ylim([0,1.2])
        # plt.show()

        plt.plot(time_index, epoch_Q_rtk)
        plt.title('固定情况，1：固定解，2：浮点解，0：无法定位')
        plt.show()

        # plot_cep(error_e[valid], error_n[valid], error_u[valid], 1, 20, 10)
        plot_enu_pos(error_e, error_n, error_u, time_index, 1, 1.5, 20)

        # 95%定位精度
        cep_sort = sorted(cep[valid])
        v_sort = sorted(np.fabs(error_u[valid]))
        pos_h95 = cep_sort[int(len(cep_sort) * 0.95)]
        pos_v95 = v_sort[int(len(v_sort) * 0.95)]
        print('95%水平定位精度', pos_h95)
        print('95%垂直定位精度', pos_v95)

        error_e_conv = error_e[epoch_conv]
        error_n_conv = error_n[epoch_conv]
        error_u_conv = error_u[epoch_conv]
        # error_h_conv = [sqrt(error_e[i]**2 + error_n[i]**2) for i in epoch_conv]
        # plot_cep(error_e_conv, error_n_conv, error_u_conv, 5, 20, 10)

        num = len(epoch_conv)

        evar = sum([x ** 2 for x in error_e_conv]) / (num - 1)
        nvar = sum([x ** 2 for x in error_n_conv]) / (num - 1)
        # hvar = sum([x**2 for x in error_h_conv])/(num - 1)
        vvar = sum([x ** 2 for x in error_u_conv]) / (num - 1)

        estd = sqrt(evar)
        nstd = sqrt(nvar)
        vstd = sqrt(vvar)

        print("起始时间：", start, "结束时间：", end, "持续时间", end - start + 1, "有效定位结果个数", len(valid))
        print("收敛耗时：", time_conv - start)
        if len(epoch_conv) > 0:
            print('定位误差小于0.3米历元个数', num)
            print('初次收敛时间', time_conv)
            print('收敛后东向定位标准差', estd)
            print('收敛后北向定位标准差', nstd)
            # print('水平定位标准差', hstd)
            print('收敛后垂直定位标准差', vstd)

    # 固定率
    # rate = len(np.where(epoch_Q_rtk == 1)[0]) / len(np.where(epoch_Q_rtk != 0)[0])
    # print('固定率', rate)
