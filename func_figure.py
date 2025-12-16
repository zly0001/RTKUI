import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib as plt
from settings import save_flag, save_headpath

plt.use("Qt5Agg")  # 声明使用QT5
# 设置font字典为 SimSun（宋体），大小为12（默认为10）
font = {'family': 'SimHei',
        'size': '10'}
# 设置 字体
plt.rc('font', **font)
# 解决中文字体下坐标轴负数的负号显示问题
plt.rc('axes', unicode_minus=False)

pi = 3.1415926536
HPL = 40
VPL_APV = 50
VPL_LPV = 35

overHPL = []
cnt = 0

dpi = 450
# save_headpath = r'D:\zly\deskdop\RT_Data\RT_result\figure\20241107-上海跑车\ARAIM'


class MyFigure(FigureCanvas):
    def __init__(self, width=5, height=4, dpi=100):
        # 第一步：创建一个创建Figure
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.fig.subplots_adjust(left=0.05)
        self.canvas = FigureCanvas(self.fig)

        # 第二步：在父类中激活Figure窗口
        super(MyFigure, self).__init__(self.fig)  # 此句必不可少，否则不能显示图形
        # 第三步：创建一个子图，用于绘制图形用，111表示子图编号，如matlab的subplot(1,1,1)

    # 第四步：就是画图，【可以在此类中画，也可以在其它类中画】
    def plot_sat_visible(self, user_satnum, epoch):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_title('可见卫星变化情况')
        ax.plot(epoch, user_satnum)
        ax.set_xlabel('历元/s')
        ax.set_ylabel('可见卫星数目/颗')
        ax.set_xlim([min(epoch), max(epoch)])
        ax.tick_params()  # 刻度线标签的字体大小
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\可见星数目'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        user_satnum_nonan = user_satnum[~np.isnan(user_satnum)]
        satnum_mean = np.mean(user_satnum_nonan)
        print("平均可见卫星数目", satnum_mean)

    def plot_alg(self, user_rtalg, epoch):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        epoch_num = len(epoch)
        SFBDSBAS = np.full(epoch_num, np.inf)
        RAIM = np.full(epoch_num, np.inf)
        ARAIM = np.full(epoch_num, np.inf)
        DFBDSBAS = np.full(epoch_num, np.inf)
        SPP = np.full(epoch_num, np.inf)
        NotPos = np.full(epoch_num, np.inf)
        cnt = np.zeros(6)
        for i in range(epoch_num):
            if user_rtalg[i] == 'S':
                SFBDSBAS[i] = 1
                cnt[0] += 1
            elif user_rtalg[i] == 'R':
                RAIM[i] = 2
                cnt[1] += 1
            elif user_rtalg[i] == 'D':
                DFBDSBAS[i] = 3
                cnt[2] += 1
            elif user_rtalg[i] == 'A':
                ARAIM[i] = 4
                cnt[3] += 1
            elif user_rtalg[i] == 'P':
                SPP[i] = 5
                cnt[4] += 1
            elif user_rtalg[i] == 'N':
                NotPos[i] = 0
                cnt[5] += 1
        all_cnt = sum(cnt[:])
        print("SFSBAS:", cnt[0], cnt[0] / all_cnt, "RAIM:", cnt[1], cnt[1] / all_cnt,
              "DFSBAS:", cnt[2], cnt[2] / all_cnt, "ARAIM:", cnt[3], cnt[3] / all_cnt,
              "SPP:", cnt[4], cnt[4] / all_cnt, "NotPos:", cnt[5], cnt[5] / all_cnt)

        ax.set_title('完好性监测情况')
        ax.plot(epoch, SFBDSBAS, 'o', linestyle='None', markersize=3)
        ax.plot(epoch, RAIM, 'o', linestyle='None', markersize=3)
        ax.plot(epoch, DFBDSBAS, 'o', linestyle='None', markersize=3)
        ax.plot(epoch, ARAIM, 'o', linestyle='None', markersize=3)
        ax.plot(epoch, SPP, 'o', linestyle='None', markersize=3)
        ax.plot(epoch, NotPos, 'o', linestyle='None', markersize=3)
        ax.set_xlabel('历元/s')
        ax.set_xlim([min(epoch), max(epoch)])
        ax.set_ylim([-0.2, 5.2])
        ax.set_yticks([0, 1, 2, 3, 4, 5], ['NotPos', 'SF BDSBAS', 'RAIM', 'DF BDSBAS', 'ARAIM', 'SPP'])
        ax.tick_params()  # 刻度线标签的字体大小
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\完好性监测模式'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_dop(self, HDOP, VDOP, PDOP, epoch):
        HDOP_mean = np.mean(HDOP[~np.isnan(HDOP)])
        VDOP_mean = np.mean(VDOP[~np.isnan(HDOP)])
        PDOP_mean = np.mean(PDOP[~np.isnan(HDOP)])
        print("HDOP均值", HDOP_mean)
        print("VDOP均值", VDOP_mean)
        print("PDOP均值", PDOP_mean)

        self.fig.clear()
        ax1 = self.fig.add_subplot(211)
        ax1.plot(epoch, HDOP, label='HDOP', color='b', linewidth=1)
        ax1.set_title('HDOP变化情况')
        ax1.set_xlabel('历元/s')
        ax1.set_ylabel('DOP值')
        ax1.set_xlim([min(epoch), max(epoch)])
        ax1.set_ylim(0, 8)
        ax1.tick_params()  # 刻度线标签的字体大小
        ax1.legend(loc='upper right')

        ax2 = self.fig.add_subplot(212)
        ax2.plot(epoch, VDOP, label='VDOP', color='g', linewidth=1)
        ax2.set_title('VDOP变化情况')
        ax2.set_xlabel('历元/s')
        ax2.set_ylabel('DOP值')
        ax2.set_xlim([min(epoch), max(epoch)])
        ax2.set_ylim(0, 8)
        ax2.tick_params()  # 刻度线标签的字体大小
        ax2.legend(loc='upper right')
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\DOP变化情况'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    # route:航路阶段
    # mod：0 水平斯坦福图 1 垂直斯坦福图
    def stf_heatmap(self, PE, PL, route, mod):
        self.fig.clear()
        if mod == 0:
            AL = 556 if route == '0' else 40 if route == 1 or route == 2 else np.nan
        elif mod == 1:
            AL = np.nan if route == '0' else 50 if route == 1 else 35 if route == 2 else np.nan
        else:
            AL = 40
        level = 'NPA等级' if route == '0' else 'APV-I等级' if route == 1 else 'LPV-200等级' if route == 2 else '请确认服务等级'
        bound = 60
        interval = 1
        # 数据预处理
        bounds = [0, 0, bound, bound]
        xbins = np.arange(0, bound, interval)  # PE范围 横轴
        ybins = np.arange(0, bound, interval)  # PL范围 纵轴
        X, Y = np.meshgrid(xbins, ybins)
        x_numbin = len(xbins)
        y_numbin = len(ybins)
        Z = np.zeros((y_numbin, x_numbin))
        for i in range(len(PE)):
            if PE[i] < bound and PL[i] < bound:
                xindex = int(PE[i] / interval)
                yindex = int(PL[i] / interval)
                Z[yindex, xindex] = Z[yindex, xindex] + 1

        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_aspect(1)
        levels = np.linspace(0.99, np.max(Z), 256)
        cmap = plt.colors.LinearSegmentedColormap.from_list('cmap',
                                                            ['#00008B', '#00FFFF', '#FFFE03', '#FFD700',
                                                             '#F7941D', '#E9420E', '#FF0000', '#8B0000'],
                                                            256)
        # 绘制热力图
        h = ax.contourf(X, Y, Z, levels=levels, cmap=cmap, origin='lower')
        ax.axhline(y=AL, linewidth=0.8, color='red', ls="--")
        ax.axvline(x=AL, linewidth=0.8, color='red', ls="--")
        ax.plot(np.arange(0, bound, interval), np.arange(0, bound, interval), linewidth=0.8, color='red', ls="--")
        # plt.axis('off')
        ax.set_xlim(bounds[0], bounds[2])
        ax.set_ylim(bounds[1], bounds[3])
        ax.set_xlabel('定位误差/m')
        ax.set_ylabel('保护级/m')
        if mod == 0:
            title = '水平方向LPV-200等级定位误差和保护级二维分布图' if route == 2 else '水平方向APV-I等级定位误差和保护级二维分布图' if route == 1 else '水平方向NPA等级定位误差和保护级二维分布图' if route == 0 else '水平方向无告警门限'
        elif mod == 1:
            title = '垂直方向LPV-200等级定位误差和保护级二维分布图' if route == 2 else '垂直方向APV-I等级定位误差和保护级二维分布图' if route == 1 else '垂直方向NPA等级定位误差和保护级二维分布图' if route == 0 else '垂直方向无告警门限'
        else:
            title = ''
        ax.set_title(title)
        ax.grid()
        # 色带
        cbar_ax = self.fig.add_axes((0.88, 0.15, 0.03, 0.72))
        cb = self.fig.colorbar(h, cax=cbar_ax)
        tik = cb.get_ticks()
        tik = tik.round(0)
        cb.set_ticks(tik)
        self.fig.subplots_adjust(left=0.1, right=0.88, top=0.9, bottom=0.1)  # 调整图形的边距

        if save_flag == 1:
            if mod == 0:
                save_path = save_headpath + r'\水平斯坦福图'
                self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
            if mod == 1:
                save_path = save_headpath + r'\垂直斯坦福图'
                self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_pl(self, e, n, u, epoch, HPL, VPL, route, alg):
        self.fig.clear()
        HAL = 556 if route == 0 else 40 if route == 1 or route == 2 else np.nan
        VAL = np.nan if route == 0 else 50 if route == 1 else 35 if route == 2 else np.nan
        level = 'NPA等级' if route == 0 else 'APV-I等级' if route == 1 else 'LPV-200等级' if route == 2 else '请确认服务等级'
        h = np.sqrt(e ** 2 + n ** 2)
        u = abs(u)

        HPL_detail = [[] for _ in range(6)]
        epoch_valid = len(e[~np.isnan(e)])
        epoch_num = len(epoch)
        for i in range(epoch_num):
            if h[i] < HPL[i] < HAL and HPL[i] != 0:
                HPL_detail[0].append([epoch[i], alg[i], h[i], HPL[i]])
            elif HPL[i] < HAL < h[i] and HPL[i] != 0:  # HMI
                HPL_detail[4].append([epoch[i], alg[i], h[i], HPL[i]])
            elif HPL[i] < h[i] < HAL and HPL[i] != 0:  # MI
                HPL_detail[5].append([epoch[i], alg[i], h[i], HPL[i]])
            else:
                overHPL.append(epoch[i])
                if h[i] < HAL < HPL[i] and HPL[i] != 0:
                    HPL_detail[1].append([epoch[i], alg[i], h[i], HPL[i]])
                elif HAL < h[i] < HPL[i] and HPL[i] != 0:
                    HPL_detail[2].append([epoch[i], alg[i], h[i], HPL[i]])
                elif HAL < HPL[i] < h[i] and HPL[i] != 0:  # MI
                    HPL_detail[3].append([epoch[i], alg[i], h[i], HPL[i]])
        if epoch_valid != 0:
            print("水平方向斯坦福图分布", "I:", len(HPL_detail[0]), f"{len(HPL_detail[0]) / epoch_valid * 100:.3f}",
                  "II:", len(HPL_detail[1]), f"{len(HPL_detail[1]) / epoch_valid * 100:.3f}",
                  "III", len(HPL_detail[2]), f"{len(HPL_detail[2]) / epoch_valid * 100:.3f}",
                  "IV", len(HPL_detail[5]), f"{len(HPL_detail[5]) / epoch_valid * 100:.3f}",
                  "V", len(HPL_detail[3]), f"{len(HPL_detail[3]) / epoch_valid * 100:.3f}",
                  "VI", len(HPL_detail[4]), f"{len(HPL_detail[4]) / epoch_valid * 100:.3f}")

            num1 = len(HPL_detail[1]) + len(HPL_detail[2]) + len(HPL_detail[3])
            num2 = len(HPL_detail[4])
            num3 = len(HPL_detail[5]) + len(HPL_detail[3])
            print("水平保护级超限情况 ", "总数:", num1, f"{num1 / epoch_valid * 100:.3f}", "详细情况:", HPL_detail[1], HPL_detail[2], HPL_detail[3])
            print("水平方向HMI事件数：", num2, f"{num2 / epoch_valid * 100:.3f}", "具体情况：", HPL_detail[4])
            print("水平方向MI事件数", num3, f"{num3 / epoch_valid * 100:.3f}", "具体情况：", HPL_detail[5], HPL_detail[3])
        VPL_detail = [[] for _ in range(6)]
        for i in range(epoch_num):
            if u[i] < VPL[i] < VAL and VPL[i] != 0:
                VPL_detail[0].append([epoch[i], alg[i], u[i], VPL[i]])
            elif u[i] < VAL < VPL[i] and VPL[i] != 0:
                VPL_detail[1].append([epoch[i], alg[i], u[i], VPL[i]])
            elif VAL < u[i] < VPL[i] and VPL[i] != 0:
                VPL_detail[2].append([epoch[i], alg[i], u[i], VPL[i]])
            elif VAL < VPL[i] < u[i] and VPL[i] != 0:
                VPL_detail[3].append([epoch[i], alg[i], u[i], VPL[i]])
            elif VPL[i] < VAL < u[i] and VPL[i] != 0:
                VPL_detail[4].append([epoch[i], alg[i], u[i], VPL[i]])
            elif VPL[i] < u[i] < VAL and VPL[i] != 0:
                VPL_detail[5].append([epoch[i], alg[i], u[i], VPL[i]])
        if epoch_valid != 0:
            print("垂直方向斯坦福图分布", "I:", len(VPL_detail[0]), f"{len(VPL_detail[0]) / epoch_valid * 100:.3f}",
                  "II:", len(VPL_detail[1]), f"{len(VPL_detail[1]) / epoch_valid * 100:.3f}",
                  "III", len(VPL_detail[2]), f"{len(VPL_detail[2]) / epoch_valid * 100:.3f}",
                  "IV", len(VPL_detail[5]), f"{len(VPL_detail[5]) / epoch_valid * 100:.3f}",
                  "V", len(VPL_detail[3]), f"{len(VPL_detail[3]) / epoch_valid * 100:.3f}",
                  "VI", len(VPL_detail[4]), f"{len(VPL_detail[4]) / epoch_valid * 100:.3f}")
            num1 = len(VPL_detail[1]) + len(VPL_detail[2]) + len(VPL_detail[3])
            num2 = len(VPL_detail[4])
            num3 = len(VPL_detail[5]) + len(HPL_detail[3])
            print("垂直保护级超限情况 ", "总数:", num1, f"{num1 / epoch_valid * 100:.3f}"
                  "详细情况:", VPL_detail[1], VPL_detail[2], VPL_detail[3])
            print("垂直方向HMI事件数：", num2, f"{num2 / epoch_valid * 100:.3f}", "具体情况：", VPL_detail[4])
            print("垂直方向MI事件数", num3, f"{num3 / epoch_valid * 100:.3f}", "具体情况：", VPL_detail[5], VPL_detail[3])

        ax1 = self.fig.add_subplot(211)
        ax1.plot(epoch, h, color='b', label='水平定位误差', linewidth=1)
        ax1.plot(epoch, HPL, color='r', label='水平保护级', linewidth=1)
        ax1.axhline(y=HAL, color='k', label='{}水平告警门限'.format(level))
        ax1.legend(fontsize=5)
        ax1.set_xlim([min(epoch), max(epoch)])
        ymax = ax1.get_ylim()[1]
        ax1.set_ylim([0, HAL + 5])
        ax1.legend(loc='upper right', fontsize=8)
        ax1.set_title('接收机水平定位误差和水平保护级')
        ax1.set_xlabel('历元/s')
        ax1.set_ylabel('定位误差/m')

        ax2 = self.fig.add_subplot(212)
        abs_u = abs(u)
        ax2.plot(epoch, abs_u, color='b', label='|垂直定位误差|')
        ax2.plot(epoch, VPL, color='r', label='垂直保护级')
        ax2.axhline(y=VAL, color='k', label='{}垂直告警门限'.format(level))
        ax2.legend(fontsize=5)
        ax2.set_xlim([min(epoch), max(epoch)])
        ymax = ax2.get_ylim()[1]
        if route == 0:
            ax2.set_ylim([0, 15])
        else:
            ax2.set_ylim([0, VAL + 5])
        ax2.legend(loc='upper right', fontsize=8)
        ax2.set_title('接收机垂直定位误差和垂直保护级')
        ax2.set_xlabel('历元/s')
        ax2.set_ylabel('定位误差/m')
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\保护级和定位误差变化情况'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_track_horizon(self, user_rtk_llh, user_spp_llh, user_rtllh_overHPL, posmode):
        self.fig.clear()
        label_txt = 'RTK计算结果' if posmode == 0 else '标定真值'
        # 滤去经纬度为0的异常输出
        user_spp_lat = user_spp_llh[:, 0]  # 维度
        user_spp_lon = user_spp_llh[:, 1]  # 维度
        mask = (user_spp_lat != 0) | (user_spp_lon != 0)
        user_spp_lat_filter = user_spp_lat[mask]  # 维度
        user_spp_lon_filter = user_spp_lon[mask]  # 维度

        ax = self.fig.add_subplot(111)
        if user_rtllh_overHPL is not None:
            ax.plot(user_spp_lon_filter, user_spp_lat_filter, label='水平保护级正常轨迹', color='b', zorder=1,
                    linestyle='None', marker='o', markersize=0.3, alpha=1)
            ax.plot(user_rtllh_overHPL[:, 1], user_rtllh_overHPL[:, 0], label='水平保护级超限轨迹', color='r', zorder=1,
                    linestyle='None', marker='o', markersize=0.4, alpha=1)
        else:
            ax.plot(user_spp_lon_filter, user_spp_lat_filter, label='接收机计算结果', color='b', zorder=1,
                    linestyle='None', marker='o', markersize=0.3, alpha=1)
            ax.plot(user_rtk_llh[:, 1], user_rtk_llh[:, 0], label=label_txt, color='r', zorder=2, linestyle='None',
                    marker='o', markersize=0.1, alpha=1)
        ax.set_xlabel('经度°')
        ax.set_ylabel('纬度°')
        ax.set_title('接收机水平运动轨迹')
        ax.legend(loc='lower right')
        ax.axis('equal')
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\水平运动轨迹'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_track_vertical(self, user_rtk_llh, user_rt_llh, epoch_rtk, epoch_rt, posmode):
        self.fig.clear()
        label_txt = 'RTK计算结果' if posmode == 0 else '标定真值'
        ax = self.fig.add_subplot(111)
        ax.plot(epoch_rtk, user_rtk_llh[:, 2], label=label_txt, color='r', zorder=2, alpha=0.5)
        ax.plot(epoch_rt, user_rt_llh[:, 2], label='接收机计算结果', color='b', zorder=1, alpha=0.5)
        # ax.set_ylim([-80,200])
        ax.set_xlabel('历元/s')
        ax.set_ylabel('高度/m')
        ax.set_title('接收机垂直运动轨迹')
        ax.legend(loc='lower right')
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\垂直运动轨迹'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_cep(self, e, n):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        accuracy_level_95 = 95

        h = np.sqrt(e ** 2 + n ** 2)
        h0 = h[~np.isnan(h)]  # 消除NAN
        h_index = np.argsort(h0)  # 将h0中的元素从小到大排列，提取其对应的index(索引)，然后输出到h_index
        h_sorted = h0[h_index]  # 从小到大排列
        idx95 = int(len(h0) * float(accuracy_level_95) / 100)
        HPE95 = h_sorted[idx95]

        ax.scatter(e, n, s=5)
        ax.set_xlim([-5, 5])
        ax.set_ylim([-5, 5])
        # ax.set_xlim([-20, 20])
        # ax.set_ylim([-20, 20])
        ax.set_title('接收机水平定位误差')
        ax.set_xlabel('东向误差/m')
        ax.set_ylabel('北向误差/m')
        ax.set_aspect('equal', 'box')
        delta_e = delta_n = np.arange(-HPE95 - 1, HPE95 + 1, HPE95 * 0.1)
        delta_E, delta_N = np.meshgrid(delta_e, delta_n)
        contour = ax.contour(delta_E, delta_N, np.sqrt(delta_E ** 2 + delta_N ** 2), [HPE95],
                             colors='r')  # x**2 + y**2 = HPE**2 的圆形
        ax.clabel(contour, fontsize=20, colors='r')
        ax.tick_params()  # 刻度线标签的字体大小
        ax.grid()
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\水平定位误差'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def plot_enu_pos(self, e, n, u, epoch):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.plot(epoch, e, label='东向定位误差')
        ax.plot(epoch, n, label='北向定位误差')
        ax.plot(epoch, u, label='天向定位误差')
        ax.set_title('接收机东北天定位误差')
        ax.set_xlabel('历元/s')
        ax.set_ylabel('定位误差/m')
        ax.set_xlim([min(epoch), max(epoch)])
        ax.set_ylim(-15, 15)
        ax.tick_params()  # 刻度线标签的字体大小
        ax.legend(loc='upper right')
        self.fig.tight_layout()

        if save_flag == 1:
            save_path = save_headpath + r'\东北天定位误差'
            self.fig.savefig(save_path, dpi=dpi, bbox_inches='tight')

    def refresh(self, width=5, height=4, dpi=100):
        self.canvas.draw()