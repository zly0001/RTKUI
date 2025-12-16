from pylab import *
from func_tools import UTC2SEC, llh2ecef

# 设置字体，替换为包含全角冒号的字体文件路径
plt.rcParams['font.sans-serif'] = ['SimHei']  # 示例：使用中文字体“宋体”
plt.rcParams['axes.unicode_minus'] = False  # 用于处理负号显示的问题

class visnav():
    def __init__(self):
        self.gpstweek = None
        self.gpstsec = None
        self.UTC = None
        self.llh = np.zeros(3)
        self.xyz = np.zeros(3)
        self.satnum = None
        self.Q = None
        self.roll = None
        self.pitch = None
        self.head = None
        self.gps_llh = np.zeros(3)
        self.ins_llh = np.zeros(3)
        self.ins_velocity = np.zeros(3)
        self.roll = None
        self.pitch = None
        self.true_head = None
        self.mag_head = None
        self.Vor_Freq = None
        self.Vor_Bearing = None
        self.DME_1 = {"Range", "Freq", "Station_ID"}
        self.DME_2 = {"Range", "Freq", "Station_ID"}
        self.DME_3 = {"Range", "Freq", "Station_ID"}
        self.Baro_altitude = None  # 气压高度
        self.Radio_altitude = None  # 无线电高度

def read_visnav(RT_relpath):
    index = 0
    cnt = 0
    user_visnav = [visnav() for _ in range(172800)]
    with open(RT_relpath, 'r') as file:
        while True:
            line = file.readline()
            if not line:
                break
            parts = re.split(r'[,*]', line)
            if parts[0] == 'VISNAV':
                user_visnav[index].UTC = UTC2SEC(int(float(parts[1])))
                lat_flag = 1 if parts[4] == 'N' else -1
                if parts[4] != 'N':
                    print(parts[4])
                lat = lat_flag * int(parts[3][0:2]) + float(parts[3][2:10]) / 60
                lon_flag = 1 if parts[6] == 'E' else -1
                lon = lon_flag * int(parts[5][0:3]) + float(parts[5][3:11]) / 60
                Height = float(parts[7])
                user_visnav[index].llh = [lat, lon, Height]
                user_visnav[index].xyz = llh2ecef([lat, lon, Height])
                numbers = re.findall(r'\d+', parts[8])
                user_visnav[index].satnum = [int(numbers[i]) for i in range(3)]

                gps_lat = float(parts[17])
                gps_lat_double = float(parts[18])
                gps_lon = float(parts[19])
                gps_lon_double = float(parts[20])
                gps_altitude = float(parts[21]) * 0.3048
                user_visnav[index].gps_llh = [gps_lat + gps_lat_double, gps_lon + gps_lon_double, gps_altitude]

                ins_lat = float(parts[30])
                ins_lon = float(parts[31])
                ins_altitude = float(parts[32]) * 0.3048
                ins_NS_velocity = float(parts[33]) * 0.514444
                ins_EW_velocity = float(parts[34]) * 0.514444
                ins_V_velocity = float(parts[35]) * 0.3048 / 60
                user_visnav[index].ins_llh = [ins_lat, ins_lon, ins_altitude]
                user_visnav[index].ins_velocity = [ins_NS_velocity, ins_EW_velocity, ins_V_velocity]

                user_visnav[index].roll = float(parts[36])
                user_visnav[index].pitch = float(parts[37])
                user_visnav[index].true_head = float(parts[38])
                user_visnav[index].mag_head = float(parts[39])
                if user_visnav[index].mag_head < 0:
                    user_visnav[index].mag_head += 360

                user_visnav[index].Vor_Freq = float(parts[40])
                user_visnav[index].Vor_Bearing = float(parts[41])

                index += 1
        return user_visnav[0:index], index

s = 1
linewidth = 1.5
labelsize = 20

if __name__ == '__main__':
    # 参数配置
    posmode = 0  # 0:RTK结果
    visnav_root = r'D:\zly\deskdop\RT_Data\rover\20250722-蒲城第二次试飞\send_data_2025_0722_124823.txt'
    user_visnav, num = read_visnav(visnav_root)

    time_start = user_visnav[0].UTC
    time_end = user_visnav[-1].UTC
    period = time_end - time_start + 1
    time_plot = np.full(num, np.nan)
    lon_plot = np.full(num, np.nan)
    lat_plot = np.full(num, np.nan)
    height_plot = np.full(num, np.nan)
    roll_plot = np.full(num, np.nan)
    pitch_plot = np.full(num, np.nan)
    maghead_plot = np.full(num, np.nan)
    satnum_plot = np.full(num, np.nan)
    time_last = time_start
    index = 0
    while index < num:
        if user_visnav[index].UTC - time_last < 1:
            time_plot[index] = time_last + 0.1
        else:
            time_plot[index] = user_visnav[index].UTC
        time_last = int(time_plot[index])
        lon_plot[index] = user_visnav[index].llh[1]
        lat_plot[index] = user_visnav[index].llh[0]
        height_plot[index] = user_visnav[index].llh[2]
        roll_plot[index] = user_visnav[index].roll
        pitch_plot[index] = user_visnav[index].pitch
        maghead_plot[index] = user_visnav[index].mag_head
        satnum_plot[index] = user_visnav[index].satnum[0]

        index += 1


    plt.figure(figsize=(16, 9))
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(time_plot, roll_plot, label="roll", linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(time_plot, lat_plot, label="lat", linewidth=linewidth, linestyle='None', marker='o')
    plt.xlabel('时间/s', fontsize=labelsize)
    plt.ylabel('', fontsize=labelsize)
    plt.title("横滚角变化情况", fontsize=labelsize)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(16, 9))
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(time_plot, pitch_plot, label="pitch", linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(time_plot, lat_plot, label="lat", linewidth=linewidth, linestyle='None', marker='o')
    plt.xlabel('时间/s', fontsize=labelsize)
    plt.ylabel('', fontsize=labelsize)
    plt.title("俯仰角变化情况", fontsize=labelsize)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)

    plt.tight_layout()
    plt.show()

    plt.figure(figsize=(16, 9))
    ax = plt.gca()
    ax.spines['bottom'].set_linewidth(2)  # 边框宽度设置为2
    ax.spines['left'].set_linewidth(2)
    ax.spines['top'].set_linewidth(2)
    ax.spines['right'].set_linewidth(2)

    plt.plot(time_plot, roll_plot, label="roll", linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(time_plot, satnum_plot, label="可见星数目", linewidth=linewidth, linestyle='None', marker='o')
    plt.plot(time_plot, maghead_plot, label="磁航向角", linewidth=linewidth, linestyle='None', marker='o')
    plt.xlabel('时间/s', fontsize=labelsize)
    plt.ylabel('', fontsize=labelsize)
    plt.title("可见星数目变化情况", fontsize=labelsize)
    plt.tick_params(labelsize=labelsize)  # 刻度线标签的字体大小
    plt.legend(loc='lower right', fontsize=labelsize)
    # xlim([25960, 26040])
    plt.tight_layout()
    plt.show()