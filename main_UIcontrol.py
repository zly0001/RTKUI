import pickle
import sys
import os
import subprocess
import numpy as np
import tkinter as tk
from tkinter import messagebox
from PyQt5 import QtWidgets, QtCore
from func_tools import read_rtkpos, ecef2enu, ecef2llh, getPE95, read_rtpos, analysis_result, read_gnss
from PyQt5.QtWidgets import QApplication, QMainWindow, QFileDialog, QGridLayout
from PyQT_Form import Ui_Form
from func_figure import MyFigure, overHPL
from settings import time_valid, default_gga, default_rtkpos
import matplotlib as plt
import re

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
cnt = 0


class MyPyQT_Form(QtWidgets.QWidget, Ui_Form):
    def __init__(self):
        super(MyPyQT_Form, self).__init__()
        self.setupUi(self)

        # 连接QPushButton的点击事件到自定义的选择文件方法
        self.pushButton_7.clicked.connect(self.select_rtkfile)
        self.pushButton_4.clicked.connect(self.cal_error)
        self.pushButton_3.clicked.connect(self.select_file)
        self.pushButton_2.clicked.connect(self.run_plot)
        self.pushButton.clicked.connect(self.run_exe)
        self.pushButton_5.clicked.connect(self.sel_convbin)
        self.pushButton_6.clicked.connect(self.convbin)
        self.radioButton.toggled.connect(self.posmode_choose)
        self.radioButton_2.toggled.connect(self.posmode_choose)
        self.lineEdit.textEdited.connect(self.choose_flie)
        self.lineEdit_5.textEdited.connect(self.choose_station_pos)
        self.lineEdit_6.textEdited.connect(self.choose_rtkfile)
        self.comboBox.currentTextChanged.connect(self.plotChanged)

        # 定义MyFigure类的一个实例
        self.F = MyFigure(width=5, height=3, dpi=100)
        # 在GUI的groupBox中创建一个布局，用于添加MyFigure类的实例（即图形）后其他部件。
        self.gridlayout = QGridLayout(self.groupBox)  # 继承容器groupBox
        self.gridlayout.setContentsMargins(0, 0, 0, 0)
        self.gridlayout.setSpacing(0)  # 设置布局间距为 0
        self.gridlayout.addWidget(self.F.canvas)

        # 定义类中需要的参数
        self.plotchoice = '绘制东北天定位误差'
        self.filechoice = default_gga
        self.fileconvbin = ''
        self.rtkfile = ''
        self.current_directory = os.getcwd()
        self.result = analysis_result()
        self.posmode = -1  # 0:rtk 1:calibration
        self.station_pos = [-1753209.6474, 4939972.1638, 3622095.4818]

    def select_rtkfile(self):
        options_c = QFileDialog.Options()
        options_c |= QFileDialog.ReadOnly
        fileName_c, _ = QFileDialog.getOpenFileName(self, "选择文件", "", "所有文件 (*);;Python 文件 (*.py)",
                                                    options=options_c)
        if fileName_c:
            self.rtkfile = fileName_c
            self.lineEdit_6.setText(fileName_c)

    def choose_rtkfile(self):
        self.rtkfile = self.lineEdit_6.text()
        print(self.rtkfile)

    def choose_flie(self):
        self.filechoice = self.lineEdit.text()
        print(self.filechoice)

    def choose_station_pos(self):
        txt = self.lineEdit_5.text()
        part = re.split(r'[,*]', txt)
        try:
            x = float(part[0])
            y = float(part[1])
            z = float(part[2])
            self.station_pos = [x, y, z]
            print(self.station_pos)
        except:
            return -1

    def posmode_choose(self):
        selected_radio = self.sender()  # 获取触发信号的 RadioButton
        if selected_radio.isChecked():
            if selected_radio.text() == '使用RTK基准':
                self.posmode = 0
            elif selected_radio.text() == '使用标定真值（ECEF）':
                self.posmode = 1
            else:
                pass

    def convbin(self):
        Convbin_exe_Path = self.current_directory + r'\convbin.exe'
        # 创建一个简单的Tkinter窗口用于显示弹窗
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口

        if not os.path.isfile(Convbin_exe_Path):
            messagebox.showerror("错误", Convbin_exe_Path + "文件不存在！")
            return
        if os.path.isfile(self.fileconvbin):
            try:
                command = [Convbin_exe_Path, '-r', 'hemis', '-v', '3.04', self.fileconvbin]
                # command = [Convbin_exe_Path, '-r', 'rtcm3', '-v', '3.04', self.fileconvbin]
                process = subprocess.run(command, creationflags=subprocess.CREATE_NEW_CONSOLE)
                if process.returncode == 0:
                    messagebox.showinfo("任务完成", "文件格式转换完成！")
                else:
                    messagebox.showinfo("错误", "选择hemis格式的接收数据")
            except Exception as e:
                messagebox.showerror("错误", f"程序执行超时：{e}")
        else:
            messagebox.showerror("错误", f"请选择需要转换格式的文件")
        root.destroy()  # 销毁主窗口

    def sel_convbin(self):
        options_c = QFileDialog.Options()
        options_c |= QFileDialog.ReadOnly
        fileName_c, _ = QFileDialog.getOpenFileName(self, "选择文件", "", "所有文件 (*);;Python 文件 (*.py)",
                                                    options=options_c)
        if fileName_c:
            self.fileconvbin = fileName_c
            self.lineEdit_4.setText(fileName_c)

    def select_file(self):
        options = QFileDialog.Options()
        options |= QFileDialog.ReadOnly
        fileName, _ = QFileDialog.getOpenFileName(self, "选择文件", "", "所有文件 (*);;Python 文件 (*.py)",
                                                  options=options)
        if fileName:
            self.filechoice = fileName
            self.lineEdit.setText(fileName)

    def run_exe(self):
        # 获取当前工作目录
        RTK_exe_Path = self.current_directory + r'\Project1.exe'
        # 创建一个简单的Tkinter窗口用于显示弹窗
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口

        if not os.path.isfile(RTK_exe_Path):
            messagebox.showerror("错误", RTK_exe_Path + "文件不存在！")
            return
        if os.path.isfile(self.current_directory + r'\RTK_result.pos'):
            if messagebox.askyesno("确认", "RTK计算结果已经存在是否再次运行？"):
                try:
                    process = subprocess.run(RTK_exe_Path, creationflags=subprocess.CREATE_NEW_CONSOLE)
                    # process.wait(timeout=300)
                    if process.returncode == 0:
                        messagebox.showinfo("任务完成", "RTK计算完成！")
                    else:
                        messagebox.showinfo("错误", "检查RTK配置文件rtkcfg.ini和FileName.txt")
                except Exception as e:
                    messagebox.showerror("错误", f"程序执行超时：{e}")
            else:
                print("用户取消了操作")

        root.destroy()  # 销毁主窗口

    def plotChanged(self):
        self.plotchoice = self.comboBox.currentText()

    def cal_error(self):
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        # self.remove_widget()
        self.F.fig.clf()
        if self.rtkfile == '':
            if default_rtkpos != '':
                rtkpos_root = default_rtkpos
            else:
                rtkpos_root = self.current_directory + r'\RTK_result.pos'
        else:
            rtkpos_root = self.rtkfile
        if self.posmode == 0:
            if not os.path.isfile(rtkpos_root):
                messagebox.showerror("错误", "请获得RTK定位结果！")
                return
        elif self.posmode == 1:
            if self.station_pos[0] == -1:
                messagebox.showerror("错误", "请填写标定位置真值！")
                return
        else:
            messagebox.showerror("错误", "请选择一种分析模式！")
            return
        if not self.filechoice or not os.path.exists(self.filechoice):
            messagebox.showerror("错误", "请选择接收机定位结果！")
            return

        user_rtpos, epoch_rt = read_rtpos(self.filechoice)
        print("总历元数目：", epoch_rt)
        if len(user_rtpos) == 0:
            print("请检查选择的定位结果文件是否正确")
            return
        time_start = user_rtpos[0].UTC if time_valid == [] else time_valid[0]
        status = {"V": 0, "S": 0, "C": 0, "U": 0}

        if epoch_rt == 0:
            messagebox.showerror("错误", "未读取到定位信息！")
            return
        if self.posmode == 0:
            try:
                user_rtkpos, epoch_rtk = read_rtkpos(rtkpos_root)
            except:
                user_rtkpos, epoch_rtk = read_gnss(rtkpos_root)
            if len(user_rtkpos) == 0:
                print("请检查选择的RTK文件是否正确")
                return
            epoch = min(epoch_rt, epoch_rtk)
            error_enu = np.zeros([epoch, 3])
            epoch_comrt = np.zeros(epoch, dtype=int)
            epoch_comrtk = np.zeros(epoch, dtype=int)
            i, j, index, time_count = 0, 0, 0, 0
            # 二者时间序列均递增
            time_check = time_start
            no_user_rtpos = []
            no_base_rtkpos = []
            # error_pkl = []
            while i < epoch_rt and j < epoch_rtk and time_check <= 86400:
                if time_valid != [] and time_check not in time_valid:
                    time_check += 1
                    continue
                # if time_check < 7000: # 0717滑行
                #     time_check += 1
                #     continue
                while i < epoch_rt and user_rtpos[i].UTC < time_check:
                    i += 1
                while j < epoch_rtk and user_rtkpos[j].UTC < time_check:
                    j += 1
                if user_rtpos[i].UTC == time_check and user_rtkpos[j].UTC == time_check:
                    status[user_rtpos[i].status] += 1
                    # if user_rtpos[i].status == 'S':
                    if user_rtpos[i].status != 'V':
                        error_enu[index, :] = ecef2enu(user_rtpos[i].xyz, user_rtkpos[j].xyz)
                        # error_pkl.append([time_check,
                        #                   user_rtpos[i].xyz[0], user_rtpos[i].xyz[1], user_rtpos[i].xyz[2],
                        #                   user_rtkpos[j].xyz[0], user_rtkpos[j].xyz[1], user_rtkpos[j].xyz[2],
                        #                   error_enu[index, 0], error_enu[index, 1], error_enu[index, 2]])
                        epoch_comrt[index] = i
                        epoch_comrtk[index] = j
                        index += 1
                    else:
                        no_user_rtpos.append(time_check)
                    i += 1
                    j += 1
                elif user_rtpos[i].UTC > time_check and user_rtkpos[j].UTC > time_check:
                    no_base_rtkpos.append(time_check)
                    no_user_rtpos.append(time_check)
                elif user_rtpos[i].UTC > time_check:
                    no_user_rtpos.append(time_check)
                    j += 1
                elif user_rtkpos[j].UTC > time_check:
                    status[user_rtpos[i].status] += 1
                    if user_rtpos[i].status == 'V':
                        no_user_rtpos.append(time_check)
                    no_base_rtkpos.append(time_check)
                    i += 1
                else:
                    print("请检查是否存在有效比对历元")
                    break
                time_check += 1
                time_count += 1
                # if time_check == 86400:
                #     time_check = time_check % 86400
            # with open("result.pkl", 'wb') as f:
            #     pickle.dump(error_pkl, f)
            if index == 0:
                print("请检查定位结果和RTK结果是否匹配")
                return
            time_end = time_check if time_valid == [] else time_valid[-1]
            print("起始历元:", time_start, "终止历元:", time_end - 1, "应比对历元数目", time_count, "有效比对历元数目：", index)
            print("S:", status["S"], status["S"] / time_count, "C", status["C"], status["C"] / time_count,
                  "U", status["U"], status["U"] / time_count, "V", status["V"], status["V"] / time_count,
                  '缺失电文数目', time_count - status["S"] - status["C"] - status["U"] - status["V"],
                  (time_count - status["S"] - status["C"] - status["U"] - status["V"]) / time_count, sep=' ')
            print("无接收机运行结果数目：", len(no_user_rtpos), "具体历元：", no_user_rtpos)
            print("无RTK结果数目：", len(no_base_rtkpos), "具体历元：", no_base_rtkpos)
            # 专门处理后向滤波序列
            # j = epoch_rtk - 1
            # while i < epoch_rt and j >= 0:
            #     if user_rtpos[i].UTC == user_rtkpos[j].UTC and user_rtpos[i].status != 'V':
            #         error_enu[index, :] = ecef2enu(user_rtpos[i].xyz, user_rtkpos[j].xyz)
            #         epoch_comrt[index] = i
            #         epoch_comrtk[index] = j
            #         index = index + 1
            #         i += 1
            #         j -= 1
            #     elif user_rtpos[i].UTC < user_rtkpos[j].UTC:
            #         i += 1
            #     else:
            #         j -= 1
            # if index == 0:
            #     messagebox.showerror("错误", "RTK定位结果与接收机定位结果无公共历元")
            #     return
            error_enu = error_enu[0:index, :]
            epoch_comrt = epoch_comrt[0:index]
            epoch_comrtk = epoch_comrtk[0:index]
            HPE95, UPE95 = getPE95(error_enu[:, 0], error_enu[:, 1], error_enu[:, 2])

            self.lineEdit_2.setText(format(HPE95, '.4f'))
            self.lineEdit_3.setText(format(UPE95, '.4f'))

            self.result.error_enu = error_enu
            self.result.epoch_rt = epoch_rt
            self.result.epoch_rtk = epoch_rtk
            self.result.epoch_comrt = epoch_comrt
            self.result.epoch_comrtk = epoch_comrtk
            self.result.user_rtpos = user_rtpos
            self.result.user_rtkpos = user_rtkpos
        elif self.posmode == 1:
            station_pos = self.station_pos
            print('基准站位置', station_pos)
            epoch = epoch_rt
            epoch_comrt = np.zeros(epoch, dtype=int)
            error_enu = np.zeros([epoch, 3])
            i, index, time_count = 0, 0, 0
            time_start = user_rtpos[0].UTC
            time_check = time_start
            no_user_rtpos = []
            while i < epoch_rt and time_check < 86400:
                # if user_rtpos[i].UTC < 49620:  # 0528 RTK测试
                #     i += 1
                #     continue
                # if user_rtpos[i].UTC >= 10000:  # 0624
                #     i += 1
                #     continue
                if time_check <= 10705:
                    time_check += 1
                    continue
                while i < epoch_rt and user_rtpos[i].UTC < time_check:
                    i += 1
                if user_rtpos[i].UTC == time_check:
                    if user_rtpos[i].status != 'V':
                        error_enu[index, :] = ecef2enu(station_pos, user_rtpos[i].xyz)
                        epoch_comrt[index] = i
                        index = index + 1
                    else:
                        no_user_rtpos.append(time_check)
                        pass
                    i += 1
                else:
                    no_user_rtpos.append(time_check)
                time_check += 1
                time_count += 1
            time_end = time_check
            error_enu = error_enu[0:index, :]
            epoch_comrt = epoch_comrt[0:index]

            # print("有效比对历元数目：", index)
            print("起始历元:", time_start, "终止历元:", time_end, "应比对历元数目", time_count, "有效比对历元数目：", index)
            print("无接收机运行结果数目：", len(no_user_rtpos), "具体历元：", no_user_rtpos)
            HPE95, UPE95 = getPE95(error_enu[:, 0], error_enu[:, 1], error_enu[:, 2])
            self.lineEdit_2.setText(format(HPE95, '.4f'))
            self.lineEdit_3.setText(format(UPE95, '.4f'))
            self.result.error_enu = error_enu
            self.result.epoch_rt = epoch_rt
            self.result.epoch_comrt = epoch_comrt
            self.result.user_rtpos = user_rtpos
        else:
            pass
        root.destroy()

    def run_plot(self):
        # 创建一个简单的Tkinter窗口用于显示弹窗
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口
        if self.result.error_enu is not None:
            if self.posmode == 0:  # 使用rtk作为定位真值
                error_enu = self.result.error_enu
                epoch_rt = self.result.epoch_rt  # 实时定位结果历元数目
                epoch_rtk = self.result.epoch_rtk
                epoch_comrt = self.result.epoch_comrt  # 公共历元在rt列表中的序号
                epoch_comrtk = self.result.epoch_comrtk  # 公共历元在rtk列表中的序号
                user_rtpos = self.result.user_rtpos
                user_rtkpos = self.result.user_rtkpos
                epoch_comUTC = [user_rtpos[i].UTC for i in epoch_comrt]  # 公共历元的UTC时间
                user_rtUTC = [user_rtpos[i].UTC for i in range(epoch_rt) if user_rtpos[i].status != 'V']
                user_rtkUTC = [user_rtkpos[i].UTC for i in range(epoch_rtk)]
            elif self.posmode == 1:
                error_enu = self.result.error_enu
                epoch_rt = self.result.epoch_rt
                epoch_comrt = self.result.epoch_comrt  # 公共历元在rt列表中的序号
                user_rtpos = self.result.user_rtpos
                epoch_comUTC = [user_rtpos[i].UTC for i in epoch_comrt]  # 公共历元的UTC时间
                user_rtUTC = epoch_comUTC
                user_rtkUTC = epoch_comUTC
                station_llh = ecef2llh(self.station_pos)
                station_llh[0] = station_llh[0] * 180 / pi
                station_llh[1] = station_llh[1] * 180 / pi
            else:
                messagebox.showerror("错误", "请选择一种分析模式！")
                return

            # 画图所需
            len_plot = epoch_comUTC[-1] - epoch_comUTC[0] + 1
            epoch_plot = range(epoch_comUTC[0], epoch_comUTC[-1] + 1, 1)
            error_e = np.full(len_plot, np.nan)
            error_n = np.full(len_plot, np.nan)
            error_u = np.full(len_plot, np.nan)
            user_satnum = np.full(len_plot, np.nan)
            user_rtHDOP = np.full(len_plot, np.nan)
            user_rtVDOP = np.full(len_plot, np.nan)
            user_rtPDOP = np.full(len_plot, np.nan)
            user_pl_alg = np.full(len_plot, '')
            HPL = np.full(len_plot, np.nan)
            VPL = np.full(len_plot, np.nan)
            user_route = np.full(len_plot, np.nan)
            user_rtkllh = [np.full(3, np.nan) for _ in range(len_plot)]
            user_rtllh = [np.full(3, np.nan) for _ in range(len_plot)]
            for i in range(len(epoch_comUTC)):
                t = epoch_comUTC[i] - epoch_comUTC[0]
                ind_rt = epoch_comrt[i]
                error_e[t] = error_enu[i, 0]
                error_n[t] = error_enu[i, 1]
                error_u[t] = error_enu[i, 2]
                user_satnum[t] = sum(user_rtpos[ind_rt].satnum)
                user_rtHDOP[t] = user_rtpos[ind_rt].HDOP
                user_rtVDOP[t] = user_rtpos[ind_rt].VDOP
                user_rtPDOP[t] = user_rtpos[ind_rt].PDOP
                user_pl_alg[t] = user_rtpos[ind_rt].alg
                HPL[t] = user_rtpos[ind_rt].HPL
                VPL[t] = user_rtpos[ind_rt].VPL
                user_route[t] = user_rtpos[ind_rt].route
                user_rtllh[t] = user_rtpos[ind_rt].llh
                if self.posmode == 0:
                    ind_rtk = epoch_comrtk[i]
                    user_rtkllh[t] = user_rtkpos[ind_rtk].llh
                else:
                    user_rtkllh[t] = station_llh
            user_rtllh = np.array(user_rtllh)
            user_rtkllh = np.array(user_rtkllh)
        else:
            messagebox.showerror("错误", "请先进行定位误差分析！")
            return

        if self.plotchoice == '绘制东北天定位误差':
            self.F.plot_enu_pos(error_e, error_n, error_u, epoch_plot)
        elif self.plotchoice == '绘制水平定位误差':
            self.F.plot_cep(error_e, error_n)
        elif self.plotchoice == '绘制可见星数目':
            self.F.plot_sat_visible(user_satnum, epoch_plot)
        elif self.plotchoice == '绘制DOP图':
            self.F.plot_dop(user_rtHDOP, user_rtVDOP, user_rtPDOP, epoch_plot)
        elif self.plotchoice == '绘制保护级与定位误差':
            self.F.plot_pl(error_e, error_n, error_u, epoch_plot, HPL, VPL, user_route[0], user_pl_alg)
        elif self.plotchoice == '绘制水平斯坦福图':
            error_hor = np.sqrt(error_e[:] ** 2 + error_n[:] ** 2)
            self.F.stf_heatmap(error_hor, HPL, user_route[0], 0)
        elif self.plotchoice == '绘制垂直斯坦福图':
            error_ver = abs(error_u)
            self.F.stf_heatmap(error_ver, VPL, user_route[0], 1)
        elif self.plotchoice == '绘制水平运动轨迹':
            user_rtllh_overHPL = None
            global cnt
            cnt += 1
            if overHPL != [] and cnt > 3:
                user_rtllh = [user_rtpos[i].llh for i in epoch_comrt if user_rtpos[i].UTC not in overHPL]
                user_rtllh = np.array(user_rtllh)
                user_rtllh_overHPL = [user_rtpos[i].llh for i in epoch_comrt if user_rtpos[i].UTC in overHPL]
                user_rtllh_overHPL = np.array(user_rtllh_overHPL)
            self.F.plot_track_horizon(user_rtkllh, user_rtllh, user_rtllh_overHPL, self.posmode)
        elif self.plotchoice == '绘制垂直运动轨迹':
            self.F.plot_track_vertical(user_rtkllh, user_rtllh, epoch_plot, epoch_plot, self.posmode)
        elif self.plotchoice == '绘制完好性监测模式':
            self.F.plot_alg(user_pl_alg, epoch_plot)
        else:
            pass
        self.F.refresh()
        root.destroy()

    def remove_widget(self):
        # 从布局中移除 self.F
        self.gridlayout.removeWidget(self.F)
        self.F.setParent(None)  # 将控件从父级窗口中分离，确保释放内存


if __name__ == '__main__':
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)
    # 启用高DPI支持
    # print(QtCore.QT_VERSION_STR)
    # QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)
    # QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps)

    app = QtWidgets.QApplication(sys.argv)
    my_pyqt_form = MyPyQT_Form()
    my_pyqt_form.show()
    sys.exit(app.exec_())
