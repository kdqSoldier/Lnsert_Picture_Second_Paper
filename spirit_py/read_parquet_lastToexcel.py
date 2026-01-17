'''
@Description: 
@Author: QiLan Gao
@Date: 2025-09-25 16:01:14
@LastEditTime: 2025-09-28 19:33:11
@LastEditors: QiLan Gao
'''
import pandas as pd
import os

# 你手动给的 parquet 文件路径数组
# parquet_files = [
#     [r"Z:\second_article\auto_small_vertical_09-24_22-26-14_readme\Gmt_GPS_station_small_vertical_two.parquet",'end6999dt3'],
#     [r"Z:\second_article\auto_small_vertical_09-25_11-55-43_readme\Gmt_GPS_station_small_vertical_two.parquet",'end6999dt1'],
#     [r"Z:\second_article\auto_small_vertical_09-25_15-51-32_readme\Gmt_GPS_station_small_vertical_two.parquet",'end6999dt10'],
#     [r"Z:\second_article\auto_small_vertical_09-28_18-15-58\Gmt_GPS_station_small_vertical_two.parquet",'end6999dt20'],
# ]

# # 输出 Excel 文件
# output_excel = "all_last_time_data.xlsx"

# with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
#     i = 0
#     for file in parquet_files:
#         # 1. 读取 parquet
#         df = pd.read_parquet(file[0])

#         # 2. 找到最后 time
#         last_time = df["time_hi"].max()

#         # 3. 筛选最后 time 数据
#         last_data = df[df["time_hi"] == last_time]

#         # 4. 取文件名作为 sheet 名
#         sheet_name = file[1]  # 最多 31 字符
#         last_data.to_excel(writer, sheet_name=sheet_name, index=False)

# print(f"已保存 {len(parquet_files)} 个文件的最后 time 数据到 {output_excel}")


parquet_files = [
    [r"Z:\second_article\auto_small_vertical_09-24_22-26-14_readme\Gmt_GPS_station_small_vertical_two.parquet",'end6999dt3']
]

# 输出 Excel 文件
output_excel = "all_last_time_data_500.xlsx"

with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
    i = 0
    for file in parquet_files:
        # 1. 读取 parquet
        df = pd.read_parquet(file[0])

        # 2. 找到最后 time
        s=df["time_hi"].unique()
        last_time = 3504

        # 3. 筛选最后 time 数据
        last_data = df[df["time_hi"] == last_time]

        # 4. 取文件名作为 sheet 名
        sheet_name = file[1]  # 最多 31 字符
        last_data.to_excel(writer, sheet_name=sheet_name, index=False)

print(f"已保存 {len(parquet_files)} 个文件的最后 time 数据到 {output_excel}")