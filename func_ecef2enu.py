import numpy as np
import os
import pickle
import datetime
from func_basic_calculation import ecef2enu


def ECEE2ENU_1_pkl(fi, fo):
    start_time = datetime.datetime.now()
    if os.path.exists(fi):
        print('**********pos.pkl文件存在', fi)
        with open(fi, 'rb') as f:
            xyz = pickle.load(f)
    else:
        print('**********pos.pkl文件不存在', fi)
    x = np.sort(xyz[:, 1])
    y = np.sort(xyz[:, 2])
    z = np.sort(xyz[:, 3])

    x = x[np.where(x != 0)]
    y = y[np.where(y != 0)]
    z = z[np.where(z != 0)]

    x = x[~np.isnan(x)]  # 消除NAN
    y = y[~np.isnan(y)]  # 消除NAN
    z = z[~np.isnan(z)]  # 消除NAN
    len_data = len(x)
    station_pos_x = np.mean(x[round(0.10 * len_data):round(0.90 * len_data)])
    station_pos_y = np.mean(y[round(0.10 * len_data):round(0.90 * len_data)])
    station_pos_z = np.mean(z[round(0.10 * len_data):round(0.90 * len_data)])
    station_pos = [station_pos_x, station_pos_y, station_pos_z]
    station_xyz = [float(station_pos[0]), float(station_pos[1]), float(station_pos[2])]
    # station_xyz = [float(-2279828.737735441), float(5004705.773194702), float(3219777.317386877)]  # urum真值
    # station_xyz = [float(193030.42179428495), float(4606850.858407263), float(4393310.655879619)]

    # station_xyz = [float(-2195022.2175), float(4389741.4363), float(4059881.9394)]  # bjyz真值(平滑、ED-259A) 20230528
    # station_xyz = [float(-2195016.881944884), float(4389739.422195252), float(4059887.9667522386)]
    # station_xyz = [float(-2195022.169655438), float(4389742.070392397), float(4059883.202069784)]  # bjyz真值(平滑未消周跳)
    # station_xyz = [float(-2195022.208711269), float(4389742.144846667), float(4059883.2058864464)]  # bjyz真值(平滑、后处理高次差消周跳)
    print(station_xyz)
    enu = []
    enu_nan = [np.nan, np.nan, np.nan]
    for i in range(len(xyz)):
        if xyz[i][1] != 0:
            enu.append(ecef2enu(station_xyz, xyz[i, 1:]))
        else:
            enu.append(enu_nan)

    '''保存数据到pos.enu.pkl文件中'''
    if os.path.exists(fo):
        os.remove(fo)
    with open(fo, 'wb') as fid:
        pickle.dump(np.array(enu), fid)

    end_time = datetime.datetime.now()
    print('ECEF转ENU完成，使用时间:', end_time - start_time)
    print('*ENU输出路径：', fo)


def ECEF2ENU_pkl(fi, fo, station):
    start_time = datetime.datetime.now()
    if os.path.exists(fi):
        print('**********pos.pkl文件存在', fi)
        with open(fi, 'rb') as f:
            xyz = pickle.load(f)
            epoch = pickle.load(f)
    else:
        print('**********pos.pkl文件不存在', fi)

    if os.path.exists(station):
        print('**********pos.pkl文件存在', station)
        with open(station, 'rb') as f:
            station_pos = pickle.load(f)
    else:
        print('**********pos.pkl文件不存在', station)

    print(station_pos)
    if station_pos[0]:
        station_xyz = [float(station_pos[1]), float(station_pos[2]), float(station_pos[3])]

    enu = []
    enu_nan = [np.nan, np.nan, np.nan]
    for i in range(len(xyz)):
        if xyz[i][1] != 0:
            enu.append(ecef2enu(station_xyz, xyz[i]))
        else:
            enu.append(enu_nan)

    '''保存数据到pos.enu.pkl文件中'''
    if os.path.exists(fo):
        os.remove(fo)
    with open(fo, 'wb') as fid:
        pickle.dump(np.array(enu), fid)
        pickle.dump(epoch, fid)

    end_time = datetime.datetime.now()
    print('ECEF转ENU完成，使用时间:', end_time - start_time)
    print('*ENU输出路径：', fo)


def ECEF_to_ENU_pkl(root, year, doy, sat_types, choose, RAIM_FLAG, ARAIM_FLAG, SBAS_FLAG, freq_type_list, NPA_APV_FLAG):
    if freq_type_list[0] == 'L1':
        freq_type = 'L1'
    elif freq_type_list[0] == 'L5':
        freq_type = 'L5'
    elif freq_type_list[0] == 'L1L5':
        freq_type = 'L1L5'
    else:
        freq_type = 'non'

    if NPA_APV_FLAG == 0:
        npa_type = 'npa'
    else:
        npa_type = 'apv'

    user_pos_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
    user_pos_enu_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos.enu.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
    if RAIM_FLAG == 1:
        user_pos_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos_raim.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
        user_pos_enu_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos.enu_raim.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
    if ARAIM_FLAG == 1:
        user_pos_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos_araim.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
        user_pos_enu_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.pos.enu_araim.pkl'.format(root, 'result', year, doy, doy, sat_types, freq_type)
    if SBAS_FLAG == 1:
        user_pos_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.{7:}_pos_sbas.pkl'.format(root, 'result', year, doy,
                                                                                           doy, sat_types, freq_type, npa_type)
        user_pos_enu_path = r'{0:}\{1:}\{2:}\{3:0>3d}_test\{4:0>3d}.{5:}.{6:}.{7:}_pos.enu_sbas.pkl'.format(root, 'result', year,
                                                                                                   doy, doy, sat_types,
                                                                                                   freq_type, npa_type)

    # if gl.get_value('RAIM_TEST_FLAG'):
    #     user_pos_path = r'{0:}\{1:}\{2:}\{3:0>3d}\{4:0>3d}.{5:}.{6:}.{7:}.{8:}.pos.pkl'.format(root, 'result', year, doy, doy, sat_types)
    #     user_pos_enu_path = r'{0:}\{1:}\{2:}\{3:0>3d}\{4:0>3d}.{5:}.{6:}.{7:}.{8:}.pos.enu.pkl'.format(root, 'result', year, doy, doy, sat_types)
    station_position_path = r'{0:}\{1:}\{2:}\{3:0>3d}\stationPosition.pkl'.format(root, 'obs', year, doy)

    fi = user_pos_path
    fo = user_pos_enu_path
    if choose == 0:
        ECEF2ENU_pkl(fi, fo, station_position_path)
    else:
        ECEE2ENU_1_pkl(fi, fo)
