# import matplotlib.pyplot as plt
# import numpy as np
# def split_data_at_gaps(x, y, gap_threshold=90):
#     segments = []
#     current_segment = []
#     last_x = x[0]
#     for i in range(1, len(x)):
#         if x[i] - last_x > gap_threshold:
#             if current_segment:
#                 segments.append(current_segment)
#             current_segment = []
#         current_segment.append((x[i], y[i]))
#         last_x = x[i]
#     if current_segment:
#         segments.append(current_segment)
#     return segments
#
# # 示例数据
# x = np.arange(0, 100000, 90)
# y = np.random.normal(size=x.size)
#
# # 分割数据
# segments = split_data_at_gaps(x, y)
#
# # 创建子图
# fig, axs = plt.subplots(len(segments), 1, figsize=(10, 8*len(segments)))
# for i, segment in enumerate(segments):
#     x, y = zip(*segment)
#     axs[i].plot(x, y, label='数据段')
#     axs[i].set_title(f'数据段 {i+1}')
#     axs[i].set_xlabel('时间')
#     axs[i].set_ylabel('值')
#     axs[i].legend()
#
# plt.tight_layout()
# plt.show()
import pickle

with open("result.pkl", 'rb') as f:
    data = pickle.load(f)
    pass