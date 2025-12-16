import itertools

save_flag = 0  # 0:不画图 1：保存画图结果
save_headpath = r'D:\zly\deskdop\RT_Data\RT_result\figure'  # 画图结果路径

default_gga = r'D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\通航试飞数据\二进制原始数据\移动站实时运行结果.gga'
default_rtkpos = r'D:\zly\deskdop\项目进展\可视化导航项目\试飞报告\通航试飞数据\RTK_result2.pos'

time_valid_shanghai = range(23960, 27561)
time_valid_beijing = range(48302, 55083)
time_valid_qingdao = list(itertools.chain(range(21175, 23464), range(24027, 26813), range(26910, 27661)))
time_valid_shenyang = list(itertools.chain(range(39700, 40505), range(40539, 42604), range(42608, 43566), range(43577, 45801)))
time_valid_chengdu = list(itertools.chain(range(7300, 9091), range(9251, 11150), range(11204, 13161), range(13210, 15000)))
time_valid_weinan = range(8640, 18660)
time_valid_pucheng1 = range(5848, 18762)
time_valid_pucheng11 = range(6000, 7000)

time_valid_faku_1 = range(6265, 6828)  # 静止
time_valid_faku_2 = range(10918, 14309)  # 上午
time_valid_faku_3 = range(24900, 27099)

time_valid = []  # 是否启用时间段选择 ****注意配置
# time_valid = range(16000, 87000)
time_valid = time_valid_faku_3

# if time_check < 23960 or time_check > 27560: # 20241107 上海
#     time_check += 1
#     continue
# if time_check < 48302 or time_check > 55082: # 20241224 北京南海子公园
#     time_check += 1
#     continue
# if (time_check < 21175 or (23464 <= time_check <= 24026)
#         or (26813 <= time_check <= 26909) or time_check > 27660):  # 20250415 青岛
#     time_check += 1
#     continue
# if (time_check < 39700 or (40505 <= time_check <= 40538)
#         or (42604 <= time_check <= 42607) or (43566 <= time_check <= 43576) or time_check > 45800):  # 20250423沈阳
#     time_check += 1
#     continue
# if time_check < 49620:  # 0528 RTK测试
#     time_check += 1
#     continue
# if (time_check < 7300 or (9090 < time_check < 9250) or (11149 < time_check < 11204)
#         or (13160 < time_check < 13210) or time_check >= 15000):  # 0606 成都跑车（上午）
#     time_check += 1
#     continue
# if (time_check < 24896 or (26145 < time_check < 26154) or (28160 < time_check < 28163)  # 0606 成都跑车（下午）
#         or (27969 < time_check < 28041) or (29960 < time_check < 30048) or (31899 < time_check < 31960) # 三个高架
#         or (26240 < time_check < 26250) or (28115 < time_check < 28125) or (29215 < time_check < 29226)
#         or (29900 < time_check < 29910) or (30162 < time_check < 30168) or (30620 < time_check < 30624)
#         or (31220 < time_check < 31223) or (31857 < time_check < 31863) or (32028 < time_check < 32035)
#         or (32041 < time_check < 32082) or (30231 < time_check < 30237)):  # 根据相同的位置反推障碍
#     time_check += 1
#     continue
# if time_check < 8640 or time_check >= 18660:  # 0610 蒲城跑车
#     time_check += 1
#     continue
# if time_check >= 10000:  # 0624
#     time_check += 1
#     continue
# if time_check < 27500 or time_check >= 28200: # 0715 滑行
#     time_check += 1
#     continue
# if time_check < 7000: # 0717滑行
#     time_check += 1
#     continue