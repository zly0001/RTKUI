import numpy as np
from func_time_convert import gpst2time
from func_tools import read_rtkpos, ecef2enu, ecef2llh, getPE95, read_rtpos, analysis_result, rt_pos
import matplotlib as plt
import math
from openpyxl import Workbook, load_workbook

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

epoch_valid = 0
overHPL = []

def epoch2hms(epoch):
    hour = epoch // 3600
    tmp = epoch - hour * 3600
    min = tmp // 60
    tmp = tmp - min * 60
    sec = tmp
    return hour, min, sec

def get_ws_row(flag, ws_row, user_rtpos_sec, enu_sec, time_check, time_start, tow_check, unix_check):
    ws_row[0] = time_check - time_start
    ws_row[1] = time_check
    ws_row[2], ws_row[3], ws_row[4] = epoch2hms(time_check)
    if tow_check == '':
        ws_row[5] = ''
    else:
        ws_row[5] = time_check - time_start + tow_check
    if unix_check == '':
        ws_row[33] = ''
    else:
        ws_row[33] = time_check - time_start + unix_check

    if flag == -1:
        ws_row[9] = 0
        ws_row[10] = 0

    if flag == 0:
        ws_row[9] = 0
        ws_row[10] = 1

    if flag >= 1:
        ws_row[6] = user_rtpos_sec.llh[0]
        ws_row[7] = user_rtpos_sec.llh[1]
        ws_row[8] = user_rtpos_sec.llh[2]
        ws_row[9] = 1
        ws_row[10] = 0
        if flag >= 2:
            ws_row[10] = 1
        ws_row[11] = user_rtpos_sec.route
        ws_row[12] = user_rtpos_sec.freq
        ws_row[13] = user_rtpos_sec.alg
        ws_row[14] = user_rtpos_sec.satnum[0]
        ws_row[15] = user_rtpos_sec.satnum[1]
        ws_row[16] = user_rtpos_sec.satnum[2]
        ws_row[17] = ws_row[14] + ws_row[15] + ws_row[16]
        ws_row[18] = user_rtpos_sec.status
        ws_row[19] = user_rtpos_sec.PDOP
        ws_row[20] = user_rtpos_sec.HDOP
        ws_row[21] = user_rtpos_sec.VDOP
        ws_row[22] = min(user_rtpos_sec.HPL, 999)  # 999:inf
        ws_row[23] = min(user_rtpos_sec.VPL, 999)

    if flag == 2:
        ws_row[24] = math.sqrt(enu_sec[0] ** 2 + enu_sec[1] ** 2)
        ws_row[25] = abs(enu_sec[2])
        ws_row[26] = enu_sec[0]
        ws_row[27] = enu_sec[1]
        ws_row[28] = enu_sec[2]
        ws_row[29] = 0
        ws_row[30] = 0
        ws_row[31] = 0
        ws_row[32] = 0
        if ws_row[22] < HPL < ws_row[24]:
            ws_row[30] = 1
        elif ws_row[24] > ws_row[22]:
            ws_row[29] = 1
        if ws_row[23] < HPL < ws_row[25]:
            ws_row[32] = 1
        elif ws_row[25] > ws_row[23]:
            ws_row[31] = 1

if __name__ == '__main__':
    # 参数配置
    posmode = 0  # 0:RTK结果
    rtpos_root = r'D:\zly\deskdop\RT_Data\rover\20250818-蒲城第四次试飞\rtpos.gga'
    rtkpos_root = r'D:\zly\deskdop\RTKUI\result\RTK_result_蒲城第四次试飞_0818.pos'

    xlsx_path = r"D:\zly\deskdop\RT_Data\RT_result\figure\蒲城第四次试飞.xlsx"
    # 加载现有的 Excel 文件
    try:
        wb = load_workbook(xlsx_path)
    except FileNotFoundError:
        wb = Workbook()

    # 选择默认的工作表
    sheet_name = 'origin'
    for sheet_name in wb.sheetnames:
        del wb[sheet_name]
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]
    ws = wb.create_sheet(sheet_name)
    # 给工作表命名
    ws.append(['序号', 'UTC天内秒', 'UTC时', 'UTC分', 'UTC秒', 'tow',  # 6 0-5
                '经度', '纬度', '高度', '有接收机运行结果', '有RTK运行结果', '航路阶段', '单双频',  # 7 6-12
               '完好性监测模式', 'GPS', 'Galileo', 'BDS', '可见星总数', '导航状态', 'PDOP', 'HDOP', 'VDOP',  # 9 13-21
               'HPL', 'VPL', 'HPE', 'VPE', 'E_error', 'N_error', 'U_error',  # 7 22-28
               'H_MI', 'H_HMI', 'V_MI', 'V_HMI', 'UNIX_time'])  # 5 29-33

    #
    user_rtpos, epoch_rt = read_rtpos(rtpos_root)
    print("总历元数目：", epoch_rt)
    time_start = user_rtpos[0].UTC
    epoch_valid = 0
    status = {"V": 0, "S": 0, "C": 0, "U": 0}
    for item in user_rtpos:
        if item.status != "V":
            epoch_valid += 1
        status[item.status] += 1
    print("有效接收历元数目：", epoch_valid, "S:", status["S"], status["S"] / epoch_valid,
          "C", status["C"], status["C"] / epoch_valid, "U", status["U"], status["U"] / epoch_valid,
          "V", status["V"], status["V"] / epoch_valid, sep=' ')

    flag = 0
    enu_sec = []
    user_rtpos_sec = rt_pos()
    if posmode == 0:
        user_rtkpos, epoch_rtk = read_rtkpos(rtkpos_root)
        epoch = min(epoch_rt, epoch_rtk)
        error_enu = np.zeros([epoch, 3])
        epoch_comrt = np.zeros(epoch, dtype=int)
        epoch_comrtk = np.zeros(epoch, dtype=int)
        i, j, index, time_count = 0, 0, 0, 0
        # 二者时间序列均递增
        if user_rtpos[0].UTC >= user_rtkpos[0].UTC:
            time_check = user_rtpos[0].UTC
            tow_check = user_rtkpos[0].gpstsec + user_rtpos[0].UTC - user_rtkpos[0].UTC
            unix_check = gpst2time(user_rtkpos[0].gpstweek, user_rtkpos[0].gpstsec) + user_rtpos[0].UTC - user_rtkpos[0].UTC + 18
        else:
            time_check = user_rtkpos[0].UTC
            tow_check = user_rtkpos[0].gpstsec
            unix_check = gpst2time(user_rtkpos[0].gpstweek, user_rtkpos[0].gpstsec) + 18
        time_start = time_check

        error_max = []
        no_user_rtpos = []
        no_base_rtkpos = []
        while i < epoch_rt and j < epoch_rtk and time_check < 86400:
            # if time_check < 21175 or (23464 <= time_check <= 24026) or (26813 <= time_check <= 26909) or time_check > 27660:  # 20250415
            #     time_check += 1
            #     continue
            # if time_check < 39700 or (40505 <= time_check <= 40538) or (42604 <= time_check <= 42607) or (43566 <= time_check <= 43576) or time_check > 45800:  # 20250423
            #     time_check += 1
            #     continue
            if user_rtpos[i].UTC < time_check or user_rtkpos[j].UTC < time_check:
                while i < epoch_rt and user_rtpos[i].UTC < time_check:
                    i += 1
                while j < epoch_rtk and user_rtkpos[j].UTC < time_check:
                    j += 1
            flag = 0 # -1:都没有 0:无接收机结果 1:无RTK结果 2:都有,且能分析定位误差 3:都有，但是接收机结果为V
            ws_row = ['' for i in range(34)]
            if user_rtpos[i].UTC == time_check and user_rtkpos[j].UTC == time_check:
                user_rtpos_sec = user_rtpos[i]
                if user_rtpos[i].status != 'V':
                    flag = 2
                    # if user_rtpos[i].status == 'S':
                    error_enu[index, :] = ecef2enu(user_rtpos[i].xyz, user_rtkpos[j].xyz)
                    epoch_comrt[index] = i
                    epoch_comrtk[index] = j
                    enu_sec = error_enu[index, :]
                    index += 1
                else:
                    flag = 3
                    no_user_rtpos.append(time_check)
                i += 1
                j += 1
            elif user_rtpos[i].UTC > time_check and user_rtkpos[j].UTC > time_check:
                flag = -1
                no_base_rtkpos.append(time_check)
                no_user_rtpos.append(time_check)
            elif user_rtpos[i].UTC > time_check and user_rtkpos[j].UTC == time_check:
                flag = 0
                no_user_rtpos.append(time_check)
                j += 1
            elif user_rtpos[i].UTC == time_check and user_rtkpos[j].UTC > time_check:
                flag = 1
                user_rtpos_sec = user_rtpos[i]
                if user_rtpos[i].status == 'V' and user_rtpos[i].UTC not in no_user_rtpos:
                    no_user_rtpos.append(time_check)
                no_base_rtkpos.append(time_check)
                i += 1
            else:
                print("请检查是否存在有效比对历元")
                break
            get_ws_row(flag, ws_row, user_rtpos_sec, enu_sec, time_check, time_start, tow_check, unix_check)
            ws.append(ws_row)
            time_check += 1
            time_count += 1
        time_end = time_check - 1
        print("起始历元:", time_start, "终止历元:", time_end, "应比对历元数目", time_count, "有效比对历元数目：", index)
        print("无接收机运行结果数目：", len(no_user_rtpos), "具体历元：", no_user_rtpos)
        print("无RTK结果数目：", len(no_base_rtkpos), "具体历元：", no_base_rtkpos)
        print("error max: ", error_max)
        error_enu = error_enu[0:index, :]
        epoch_comrt = epoch_comrt[0:index]
        epoch_comrtk = epoch_comrtk[0:index]
        HPE95, UPE95 = getPE95(error_enu[:, 0], error_enu[:, 1], error_enu[:, 2])

        wb.save(xlsx_path)
    elif posmode == 1:
        # station_pos = [-2587703.7524, 4455911.0816, 3746306.5475]
        station_pos = [-2587703.4824108123, 4455910.462712698, 3746306.315108755]
        epoch = epoch_rt
        epoch_comrt = np.zeros(epoch, dtype=int)
        error_enu = np.zeros([epoch, 3])
        i, index = 0, 0

        time_check = user_rtpos[0].UTC
        time_start = time_check
        while i < epoch_rt:
            # skip_flag = 1
            # if (21175 <= time_check <= 23463) or (24027 <= time_check <= 26812) or (26910 <= time_check <= 27660):
            # # if (21175 <= time_check <= 23463) or (24027 <= time_check <= 27660):
            #     skip_flag = 0
            # if skip_flag:
            #     time_check += 1
            #     continue
            if user_rtpos[i].UTC < time_check:
                while i < epoch_rt and user_rtpos[i].UTC < time_check:
                    i += 1
            flag = 0
            ws_row = ['' for i in range(34)]
            if user_rtpos[i].UTC == time_check:
                user_rtpos_sec = user_rtpos[i]
                flag = 1
                if user_rtpos[i].status != 'V':
                    flag = 2
                    error_enu[index, :] = ecef2enu(station_pos, user_rtpos[i].xyz)
                    epoch_comrt[index] = i
                    enu_sec = error_enu[index, :]
                    index = index + 1
                i += 1
            else:
                pass
            time_check += 1
            get_ws_row(flag, ws_row, user_rtpos_sec, enu_sec, time_check, time_start, '', '')
            ws.append(ws_row)
        print("有效比对历元数目：", index)
        error_enu = error_enu[0:index, :]
        epoch_comrt = epoch_comrt[0:index]
        HPE95, UPE95 = getPE95(error_enu[:, 0], error_enu[:, 1], error_enu[:, 2])
        wb.save(xlsx_path)
