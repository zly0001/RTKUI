from pylab import *
from func_tools import ecef2enu, ecef2llh, read_rtpos
from func_time_convert import gpst2time, time2epoch
from tool.main_readrtkpos import plot_enu_pos, plot_cep

s = 1
linewidth = 1.5
labelsize = 20

class rtk_pos():
    def __init__(self):
        self.gpstweek = None
        self.gpstsec = None
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.Q = None
        self.roll = None
        self.pitch = None
        self.head = None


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

                user_rtkpos[index].Q = 0

                index += 1
    return user_rtkpos[0:index], index


def read_gnss(root):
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
                tow = int(float(line[11:17]))
                UNIX_time = gpst2time(week, tow)
                epoch_time = time2epoch(UNIX_time)
                UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]

                if UTC == 0:
                    cnt += 1
                UTC += cnt * 86400
                user_rtkpos[index].gpstweek = week
                user_rtkpos[index].gpstsec = tow
                user_rtkpos[index].UTC = UTC
                user_rtkpos[index].xyz[0] = (float(line[62:74]))
                user_rtkpos[index].xyz[1] = (float(line[76:87]))
                user_rtkpos[index].xyz[2] = (float(line[89:100]))
                user_rtkpos[index].llh = ecef2llh(user_rtkpos[index].xyz)
                user_rtkpos[index].llh[0] = user_rtkpos[index].llh[0] * 180 / pi
                user_rtkpos[index].llh[1] = user_rtkpos[index].llh[1] * 180 / pi

                user_rtkpos[index].Q = 0

                index += 1
    return user_rtkpos[0:index], index

def read_ins(root):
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
                tow = float(line[11:20])
                if tow - int(tow) > 1e-3:
                    continue
                tow = int(tow)
                UNIX_time = gpst2time(week, tow)
                epoch_time = time2epoch(UNIX_time)
                UTC = epoch_time[3] * 3600 + epoch_time[4] * 60 + epoch_time[5]


                if UTC == 0:
                    cnt += 1
                UTC += cnt * 86400
                user_rtkpos[index].gpstweek = week
                user_rtkpos[index].gpstsec = tow
                user_rtkpos[index].UTC = UTC
                user_rtkpos[index].xyz[0] = (float(line[62:74]))
                user_rtkpos[index].xyz[1] = (float(line[76:87]))
                user_rtkpos[index].xyz[2] = (float(line[89:100]))
                user_rtkpos[index].llh = ecef2llh(user_rtkpos[index].xyz)
                user_rtkpos[index].llh[0] = user_rtkpos[index].llh[0] * 180 / pi
                user_rtkpos[index].llh[1] = user_rtkpos[index].llh[1] * 180 / pi

                user_rtkpos[index].roll = float(line[131:145])
                user_rtkpos[index].pitch = float(line[146:160])
                user_rtkpos[index].head = float(line[160:175])
                user_rtkpos[index].Q = 0

                index += 1
    return user_rtkpos[0:index], index

if __name__ == '__main__':
    '运行参数设置'
    root_rtk = r'D:\zly\deskdop\RTKUI\result\20250722-蒲城第二次试飞\RTK_result_虚拟站.pos'
    root_gnss = r'D:\zly\deskdop\RT_Data\rover\20250722-蒲城第二次试飞\flight0722_RTK_zly.txt'
    root_comb = r'D:\zly\deskdop\RT_Data\rover\20250722-蒲城第二次试飞\flight0722_INS_PPP.txt'
    root_user = r'D:\zly\deskdop\RT_Data\rover\20250715\rtpos.gga'

    user_rtkpos, rtk_num = read_rtkpos(root_rtk)
    user_gnsspos, gnss_num = read_gnss(root_gnss)
    user_combpos, comb_num = read_ins(root_comb)
    user_userpos, user_num = read_rtpos(root_user)

    ins_flag = 1 # 1:读取姿态信息 0：不读取 此时ins结果应作为用户站

    base_pos = user_rtkpos
    base_num = rtk_num
    rover_pos = user_combpos
    rover_num = comb_num

    time_start = rover_pos[0].UTC
    time_check = time_start
    epoch = min(base_num, rover_num)
    epoch_max = max(base_num, rover_num)
    # error_enu = np.zeros([epoch, 3])
    time_index = np.full(epoch_max, np.nan)
    error_e = np.full(epoch_max, np.nan)
    error_n = np.full(epoch_max, np.nan)
    error_u = np.full(epoch_max, np.nan)
    lat = np.full(epoch_max, 0)
    roll = np.full(epoch_max, 0)
    pitch = np.full(epoch_max, 0)
    # lat = np.full(epoch_max, np.nan)
    # roll = np.full(epoch_max, np.nan)
    # pitch = np.full(epoch_max, np.nan)
    i, j, index, time_count = 0, 0, 0, 0
    valid = []
    while i < rover_num and j < base_num and time_check <= 86400:
        while i < rover_num and rover_pos[i].UTC < time_check:
            time_index[index] = time_check
            index += 1
            i += 1
        while j < base_num and base_pos[j].UTC < time_check:
            j += 1
        if rover_pos[i].UTC == time_check and base_pos[j].UTC == time_check:
            enu = ecef2enu(rover_pos[i].xyz, base_pos[j].xyz)
            valid.append(index)
            time_index[index] = time_check
            error_e[index] = enu[0]
            error_n[index] = enu[1]
            error_u[index] = enu[2]
            if ins_flag == 1:
                roll[index] = rover_pos[i].roll
                pitch[index] = rover_pos[i].pitch
                lat[index] = rover_pos[i].llh[0]
            index += 1
            i += 1
            j += 1
        elif rover_pos[i].UTC > time_check and base_pos[j].UTC > time_check:
            pass
        elif rover_pos[i].UTC > time_check:
            time_index[index] = time_check
            index += 1
            j += 1
        elif base_pos[j].UTC > time_check:
            i += 1
        else:
            print("请检查是否存在有效比对历元")
            break
        time_check += 1
        time_count += 1
        # if time_check == 86400:
        #     time_check = time_check % 86400
    time_end = time_check
    print("起始历元:", time_start, "终止历元:", time_end, "应比对历元数目", time_count, "有效比对历元数目：", index)

    plot_enu_pos(error_e, error_n, error_u, time_index, 1, 1.5, 20)
    plot_cep(error_e[valid], error_n[valid], error_u[valid], 1, 20, 10)

    time_plot = range(time_start, time_end)
    plt.figure(figsize=(16, 9))
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(time_index, roll, label="roll", linewidth=linewidth)
    plt.plot(time_index, lat, label="lat", linewidth=linewidth)
    plt.xlabel('时间/s', fontsize=labelsize)
    plt.ylabel('', fontsize=labelsize)
    plt.title("横滚角变化情况", fontsize=labelsize)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.tight_layout()
    plt.show()