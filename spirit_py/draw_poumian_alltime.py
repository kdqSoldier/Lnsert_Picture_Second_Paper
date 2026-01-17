'''
@_______________#########_______________________ 
@______________############_____________________ 
@______________#############____________________ 
@_____________##__###########___________________ 
@____________###__######_#####__________________ 
@____________###_#######___####_________________ 
@___________###__##########_####________________ 
@__________####__###########_####_______________ 
@________#####___###########__#####_____________ 
@_______######___###_########___#####___________ 
@_______#####___###___########___######_________ 
@______######___###__###########___######_______ 
@_____######___####_##############__######______ 
@____#######__#####################_#######_____ 
@____#######__##############################____ 
@___#######__######_#################_#######___ 
@___#######__######_######_#########___######___ 
@___#######____##__######___######_____######___ 
@___#######________######____#####_____#####____ 
@____######________#####_____#####_____####_____ 
@_____#####________####______#####_____###______ 
@______#####______;###________###______#________ 
@________##_______####________####______________ 
@Description: 固定剖面距离 - 时间 & 导出速率变化数据（同一时间间隔所有采样点的滑动速率平均值） TXT
@Version: 1.0
@Author: QiLan Gao
@Date: 2024-12-12 13:16:56
@LastEditTime: 2025-01-02 11:58:20
@LastEditors: QiLan Gao
'''
import pandas as pd
import numpy as np
import matplotlib.cm as cm
import matplotlib
import matplotlib.pyplot as plt
import re
import os
import sys
import time
import read_file

global fontsize
'''
@description: 读取剖面
@Author: QiLan Gao
@Date: 2025-01-02 09:50:27
@return {list} coordinates 剖面数据
@param {string} filename 文件目录
'''
def read_profile_coordinates(filename):
    coordinates = []
    with open(filename, 'r') as f:
        for line in f:
            try:
                x, y = map(float, line.split())
                coordinates.append((x, y))
            except ValueError:
                continue
    return coordinates

'''
@description: 保存选择出的画图数据 get_excel_data()
@Author: QiLan Gao
@Date: 2025-01-02 09:52:53
@return {*}
@param {list} df_result_list_forward 数据[int,dist]
@param {string} output_excel_file 输出文件
@param {bool} output_  是否输出
'''
def write_preddata_excel(df_result_list_forward,output_excel_file,output_):
    # 如果 output_ 为 True，保存每个 sheet 到一个 Excel 文件
    if output_:
        with pd.ExcelWriter(output_excel_file) as writer:
            for sheet_name in df_result_list_forward.keys():
                df_result = df_result_list_forward[sheet_name]
                df_result.to_excel(writer, sheet_name=sheet_name, index=False, header=False)
                print(f"Sheet '{sheet_name}' processed and saved.")

'''
@description: 
@Author: QiLan Gao
@Date: 2025-01-02 11:59:45
@return {*}
@param {string} excel_filename pylith导出的Excel数据
@param {string} output_excel_file 输出文件名称
@param {list} reference_point 剖面数据
@param {list} index 提取Excel的数据信息  - get_model=1:[400,600,20]-【起,终,间隔】 get_model=other:[20]-【间隔】
@param {bool} output_  是否输出文件Excel
@param {int} get_model  index模式
'''
def get_excel_data(excel_filename,output_excel_file,reference_point,index=[400,600,20],output_=False,get_model=1):
    # 字典
    # num_sheets = len(profile_Maxwell_data[0][1])    
    df_result_dict_reverse , df_result_dict_forward = {} , {}
    df_result_list_forward = []
    sheets = pd.read_excel(excel_filename, sheet_name=None, header=None)
    num_sheets = len(sheets)  
    sheet_names = list(sheets.keys())
    print(".")
    # 倒序每隔 10 个读取
    # start end step
    # selected_sheet_names = sheet_names[::-1][100:201:20]    
    if get_model==1:
        if len(index) == 3:
            index = [num_sheets-index[1],num_sheets-index[0],index[2]]
            if any(i < 0 for i in index):
                print("发现负值")
                exit()  # 退出程序
            selected_sheet_names = sheet_names[::-1][index[0]:index[1]:index[2]]
        else:
            selected_sheet_names = sheet_names[::-1][::index[0]]
    else:
        # index = [num_sheets-index[2],num_sheets-index[1],num_sheets-index[0]]
        selected_sheet_names = [sheet_names[i] for i in index]
    # 强制取第 0 1 
    print("...")
    for sheet_ in reversed(sheet_names[2:2]):
        if sheet_ not in selected_sheet_names:
            selected_sheet_names.append(sheet_)
    print(".....")
    for sheet_name in selected_sheet_names:
        df = sheets[sheet_name]
        df.iloc[:, 1] = df.iloc[:, 1] / 1000
        df.iloc[:, 2] = df.iloc[:, 2] / 1000
        distances = np.sqrt((df.iloc[:, 1] - reference_point[0])**2 + (df.iloc[:, 2] - reference_point[1])**2)
        sign = np.sign(df.iloc[:, 2] - reference_point[1])
        signed_distances = sign * distances
        square_sum = np.sqrt(df.iloc[:, 3]**2 + df.iloc[:, 4]**2)
        df[len(df.columns)] = square_sum
        df[len(df.columns)] = round(signed_distances,2)
        df_result_dict_reverse[sheet_name] = df
    print(".......")
    num_data = -1
    for sheet_name in reversed(df_result_dict_reverse.keys()):
        df_result = df_result_dict_reverse[sheet_name]
        df_result_dict_forward[sheet_name]=df_result
        # print(f"Sheet '{sheet_name}' reading")
        if num_data != len(df_result) and num_data != -1:
            sys.exit()
        else:
            num_data=len(df_result)        
    df_result_list_forward.append([num_data,df_result_dict_forward])       
    print(".........")
    write_preddata_excel(df_result_list_forward,output_excel_file,output_)

    return df_result_list_forward



def get_parquet_data(parquet_filename,output_excel_file,reference_point,index=[400,600,20],output_=False,get_model=1):
    # 字典
    # num_sheets = len(profile_Maxwell_data[0][1])   
    # ---- 读 Parquet ----
    df_all = read_file.read_cellpoint_parquet(parquet_filename)
    
    # ---- 准备 X/Y（km） ----
    # 优先使用 x/y（假定单位 km），否则由 lon/lat 反推回 x_km/y_km
    if {"x", "y"}.issubset(df_all.columns):
        x_km_all = df_all["x"].astype(float) / 1
        y_km_all = df_all["y"].astype(float) / 1
    elif {"lon", "lat"}.issubset(df_all.columns):
        # 由经纬度反推 X/Y（km）
        x_km_all = df_all["lon"].astype(float) * 111.1951 - 11031.6659
        y_km_all = df_all["lat"].astype(float) * 89.1357  - 2945.0435
        df_all["x"] = x_km_all
        df_all["y"] = y_km_all
    else:
        raise ValueError("既没有 (x,y) 也没有 (lon,lat)，无法得到 X/Y（km）。")

    # ---- 时间列 ----
    if "time_hi" in df_all.columns:
        tcol = "time_hi"
    elif "time" in df_all.columns:
        tcol = "time"
    else:
        raise ValueError("未找到时间列：需要 'time_hi' 或 'time'。")

    # ---- 生成 sheet 名称（升序），并映射到时间值 ----
    unique_t = np.sort(df_all[tcol].unique())
    sheet_names = [
        f"times={int(t)}" if float(t).is_integer() else f"times={t:g}"
        for t in unique_t
    ]
    label2time = {name: t for name, t in zip(sheet_names, unique_t)}
    num_sheets = len(sheet_names)

    # ---- 选择哪些“sheet”（在倒序上切片），逻辑沿用旧版 ----
    if get_model == 1:
        if isinstance(index, (list, tuple)) and len(index) == 3:
            # 倒序区间切片
            start, end, step = index
            # 按旧逻辑：把“正序区间”映射到“逆序下标”
            rng = [num_sheets - end, num_sheets - start, step]
            if any(i < 0 for i in rng[:2]):
                print("发现负值")
                exit()
            selected_sheet_names = sheet_names[::-1][rng[0]:rng[1]:rng[2]]
        else:
            # 只给了步长：在倒序里每隔 step 取一个
            step = index[0] if isinstance(index, (list, tuple)) else int(index)
            selected_sheet_names = sheet_names[::-1][::step]
    else:
        # 直接用正序下标
        selected_sheet_names = [sheet_names[i] for i in index]

    if not selected_sheet_names:
        raise ValueError("选择结果为空：请检查 index/get_model 参数是否合理。")

    # ---- 计算匿名两列并构建结果 ----
    ref_x_km, ref_y_km = reference_point
    df_result_dict_reverse, df_result_dict_forward = {}, {}

    for sheet_name in selected_sheet_names:
        t = label2time[sheet_name]
        mask_t = (df_all[tcol] == t)
        df = df_all.loc[mask_t].copy()

        # 当前子集的 X/Y（km）
        x_km = x_km_all.loc[mask_t].to_numpy()
        y_km = y_km_all.loc[mask_t].to_numpy()

        # 有符号距离（km），以 y 轴（向北）为正
        distances = np.sqrt((x_km - ref_x_km) ** 2 + (y_km - ref_y_km) ** 2)
        sign = np.sign(y_km - ref_y_km)
        signed_dist_km = sign * distances

        # 平面速度模长（vx, vy）
        if {"vx", "vy"}.issubset(df.columns):
            speed_xy = np.sqrt(df["vx"].astype(float) ** 2 + df["vy"].astype(float) ** 2)
        else:
            speed_xy = np.nan

        # 在末尾追加两列匿名列（保持旧用法兼容）
        df['v'] = speed_xy
        df['distances'] = np.round(signed_dist_km, 2)

        df_result_dict_reverse[sheet_name] = df

    # ---- 倒序遍历 + 行数一致性检查 ----
    num_rows = -1
    for sheet_name in reversed(list(df_result_dict_reverse.keys())):
        df_sheet = df_result_dict_reverse[sheet_name]
        df_result_dict_forward[sheet_name] = df_sheet
        if num_rows not in (-1, len(df_sheet)):
            import sys
            sys.exit()
        num_rows = len(df_sheet)

    df_result_list_forward = [[num_rows, df_result_dict_forward]]

    # ---- 可选：写 Excel（沿用你现有的函数）----
    if output_:
        write_preddata_excel(df_result_list_forward, output_excel_file, output_)

    return df_result_list_forward

'''
@description: 提取并绘制
@Author: QiLan Gao
@Date: 2025-01-02 12:00:22
@return {*}
@param {*} profile_Maxwell_data  模拟的数据 - Maxwell
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def extract_and_plot_from_data(profile_Maxwell_data, value_sets, output_file_prefix):

    # 存储匹配数据
    data_all = []

    for value in value_sets:
        value_set = [value]
        data = []
        for entry in profile_Maxwell_data:
            for sheet_name, df in entry[1].items():
                time_value = int(float(re.findall(r'\d+\.\d+', sheet_name)[0]))

                # 筛选符合条件的数据
                matching_rows = df[df.iloc[:, 7].isin(value_set)]
                if not matching_rows.empty:
                    for row in matching_rows.itertuples(index=False):  # 使用 itertuples
                        data.append([time_value, row[1], row[2], row[3], row[4], row[5], row[6], row[7]])  # 时间，第 7 列，第 5 列，第 3 列
        data_all.append(data.copy())

    # 调用绘图方法
    plot_profile_data_V(data_all, value_sets, output_file_prefix)
    # plot_profile_data(data_all, value_sets, output_file_prefix)


def extract_and_plot_from_parpoure(profile_Maxwell_data, value_sets, output_file_prefix, tol=0.01):
    # 存储匹配数据
    data_all = []

    for target in value_sets:
        bucket = []
        for entry in profile_Maxwell_data:
            sheets = entry[1]  # {sheet_name: df}
            for sheet_name, df in sheets.items():
                # 1) time_value（优先用列 time_hi，没有就从 sheet_name 解析）
                tval = float(df["time_hi"].iloc[0])
                time_value = int(round(tval)) if np.isfinite(tval) else np.nan

                # 2) 有符号距离列：你在 get_excel_data 里追加在“最后一列”
                sd_col = 'distances'
                sd_series = df[sd_col].astype(float)

                # 匹配 target（例如 -600, -400 ...），用 atol=0.01 保证与保留两位小数兼容
                matching = df[np.isclose(sd_series, float(target), atol=tol)]
                if matching.empty:
                    continue

                # 3) X_km / Y_km：
                x_km = (matching["x"].astype(float) / 1).to_numpy()
                y_km = (matching["y"].astype(float) / 1).to_numpy()


                # 4) 其它字段
                vx = matching["vx"].astype(float).to_numpy() if "vx" in matching.columns else np.full(len(matching), np.nan)
                vy = matching["vy"].astype(float).to_numpy() if "vy" in matching.columns else np.full(len(matching), np.nan)
                vz = matching["vz"].astype(float).to_numpy() if "vz" in matching.columns else np.full(len(matching), np.nan)
                kind = matching["kind"].to_numpy() if "kind" in matching.columns else np.array([None] * len(matching))
                vv = matching["v"].astype(float).to_numpy() if "v" in matching.columns else np.full(len(matching), np.nan)
                sdist = matching[sd_col].astype(float).to_numpy()

                # 5) 逐行组装
                for i in range(len(matching)):
                    # ['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan']
                    bucket.append([time_value, x_km[i], y_km[i], vx[i], vy[i], vv[i], vz[i], sdist[i]])

        data_all.append(bucket)

    # 调用绘图方法
    plot_profile_data_V(data_all, value_sets, output_file_prefix)
    # plot_profile_data(data_all, value_sets, output_file_prefix)

'''
@description: 绘图
@Author: QiLan Gao
@Date: 2025-01-02 12:01:28
@return {*}
@param {*} ax  子图
@param {*} data  数据
@param {*} color
@param {*} label  数据标签
@param {*} x_col  X 数据列
@param {*} y_col  Y 数据列
@param {*} x_label  X 图例标签
@param {*} y_label  Y 图例标签
@param {*} title  图名
'''
def process_single_profile(ax, data, color, label, x_col, y_col, x_label, y_label, title):
    x_data = data[x_col]
    y_data = data[y_col]
    ax.plot(x_data, y_data, linestyle='-', linewidth=1.5, label=label, color=color)
    ax.set_xlabel(x_label, fontsize=fontsize)
    ax.set_ylabel(y_label, fontsize=fontsize)
    ax.set_title(title, fontsize=fontsize+4)
    # 设置当前坐标系（ax）中 X 轴和 Y 轴刻度标签的字体大小
    # ax.tick_params(axis='both', labelsize=fontsize)
    # ax.set_yticks(np.arange(-3, 1.2, 0.1))
    # ax.set_xticks(np.arange(0, 2000, 100)) 
    # ax.set_ylim(-4, 2)
    ax.grid(True)
    # ax.grid(True, which='major', axis='y', linestyle='-')

    #     # 设置 Y 轴刻度间隔为 0.1，自动调整 Y 轴的范围
    ax.yaxis.set_major_locator(plt.MultipleLocator(0.2))
    # **********************************************************************************************************
    ax.xaxis.set_major_locator(plt.MultipleLocator(200))
    # **********************************************************************************************************

    # ax.tick_params(axis='y', which='major', labelsize=20)

'''
@description: 只绘制水平速率
@Author: QiLan Gao
@Date: 2025-01-02 12:04:54
@return {*}
@param {*} data_all  所有数据
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def plot_profile_data_V(data_all, value_sets, output_file_prefix):
    # 绘制图像
    # fig, (ax2) = plt.subplots(1, 2, figsize=(36, 16))
    fig,ax1= plt.subplots(1, 1, figsize=(10, 6))
    colors = cm.inferno(np.linspace(0, 1, len(data_all)))
    
    for value in range(len(data_all)):
        data_all[value] = pd.DataFrame(data_all[value], columns=['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan'])
        # 按时间排序
        data_all[value].sort_values(by='Time', inplace=True)
        label0=f' {value_sets[value]:4.0f} km'
        # 图 2: 时间 vs 水平速率
        process_single_profile(
            ax=ax1,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='ea_v',
            x_label='时间(year)',
            y_label='速率(mm/year)',
            title=''
        )
    # 图例位置
    plt.legend(title="点距剖面距离(km)\n负值—断层南侧\n正值—断层北侧", title_fontsize=fontsize-2, loc='best', fontsize=fontsize-2, bbox_to_anchor=(1.0, 1.0))
    # 保存图像
    plt.tight_layout()
    plt.savefig( output_file_prefix, dpi=600)
    # plt.show()
    print("Plotting complete!")


'''
@description: 绘图main
@Author: QiLan Gao
@Date: 2025-01-02 12:04:54
@return {*}
@param {*} data_all  所有数据
@param {*} value_sets  距离数据-km
@param {*} output_file_prefix  保存图片名
'''
def plot_profile_data(data_all, value_sets, output_file_prefix):
    # 绘制图像
    # fig, (ax2) = plt.subplots(1, 2, figsize=(36, 16))
    fig, (ax1,ax2) = plt.subplots(1, 2, figsize=(36, 16))
    colors = cm.inferno(np.linspace(0, 1, len(data_all)))
    
    for value in range(len(data_all)):
        data_all[value] = pd.DataFrame(data_all[value], columns=['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan'])
        # 按时间排序
        data_all[value].sort_values(by='Time', inplace=True)
        label0=f' {value_sets[value]:6.1f}'
        # 图 1: 时间 vs 垂向速率
        process_single_profile(
            ax=ax1,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='v_v',
            x_label='时间(year)',
            y_label='速率(mm/year)',
            title='垂向速率-剖面'
        )

        # 图 2: 时间 vs 水平速率
        process_single_profile(
            ax=ax2,
            data=data_all[value],
            color=colors[value],
            label=label0,
            x_col='Time',
            y_col='ea_v',
            x_label='时间(year)',
            y_label='走向速率(mm/year)',
            title='走向速率-剖面'
        )
    # 图例位置
    plt.legend(title="剖面-断裂距离(km)", title_fontsize=20, loc='best', fontsize=20, bbox_to_anchor=(1.0, 1.0))
    # 保存图像
    plt.tight_layout()
    plt.savefig( output_file_prefix, dpi=300)
    # plt.show()
    print("Plotting complete!")


def extract_and_save_data(profile_Maxwell_data, value_sets, output_file):
    data_all = []
    selected_years = list(range(1, 2001, 1))  # 挑选出 1, 100, 200, ..., 2000 年的数据

    for value in value_sets:
        value_set = [value]
        data = []
        for entry in profile_Maxwell_data:
            for sheet_name, df in entry[1].items():
                time_value = int(float(re.findall(r'\d+\.\d+', sheet_name)[0]))
                if time_value in selected_years:  # 仅挑选出特定年份的数据
                    matching_rows = df[df.iloc[:, 7].isin(value_set)]
                    if not matching_rows.empty:
                        for row in matching_rows.itertuples(index=False):
                            data.append([time_value, row[1], row[2], row[3], row[4], row[5], row[6], row[7]])
        data_all.append(data.copy())

    # 计算平均值
    avg_data , and_data = [],[]
    # for data in data_all:
    #     df = pd.DataFrame(data, columns=['Time', 'x', 'y', 'ea_v', 'ns_v', 'v_v', 'h_v', 'd_haiyuan'])
    #     avg_row = df.mean(axis=0).tolist()
    #     avg_data.append(avg_row)
    i,j=0,0
    for i in range(len(data_all)):
        if i==0:
            and_data=data_all[i]
        else:
            for j in range(len(data_all[i])):
                for k in range(len(data_all[i][j])):
                    if k==0 or k==len(data_all[i][j])-1:
                         and_data[j][k]=data_all[i][j][k]
                    else:
                        and_data[j][k]=abs(and_data[j][k])+abs(data_all[i][j][k])
    for i in range(len(and_data)-1):
        dattt=[]
        for j in range(len(and_data[i+1])):
            if j==0 or j==len(and_data[i+1])-1:
                dattt.append(selected_years[i+1])
            else:
                dattt.append((float(and_data[i+1][j])-float(and_data[i][j]))/len(value_sets))
        avg_data.append(dattt)

    # 将平均值数据写入 txt 文件
    with open(output_file, 'w', encoding='utf-8') as f:
        for avg_row in avg_data:
            f.write(','.join(map(str, avg_row)) + '\n')

    print("Data saved to", output_file)


if __name__ == "__main__":
    start_time = time.time()
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 设置字体
    # 配置中文字体（Windows 环境），将字体设置为宋体
    plt.rcParams['font.sans-serif'] = ['SimSun']
    plt.rcParams['axes.unicode_minus'] = False
    fontsize=12
    
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    reference_point = (634.3680165, 335.15026)
    # 距离
    value_set = [-600,-400,-300,-200,-150,-100,-50,50,100,150,200,300,400,600]
    # 粘弹性
    excel_filename = r"data4000year\snv18\Gmt_GPS_station_small_vertical_two.xlsx"
    parquet_filename = r"data4000year\snv24\Gmt_GPS_station_small_vertical_two.parquet"
    excel_filename_get_model=1
    excel_filename_range_data =  [1,4000,2]
    # excel_filename_get_model=2
    # excel_filename_range_data =  [198]
    # excel_filename_range_data = excel_filename_range_data[::-1]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598,1798,1998,2198,2398,2598,2798]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598]
    # excel_filename_range_data =  [198,398,598,798,998,1198,1398,1598,1798]
    # excel_filename_data_lable = "MaxWell_20_l20"
    # 输出文件
    output_=False
    output_excel_file = r"profile_interpolation_maxwell.xlsx"
    # 剖面
    profile_coords_file = r"spirit_py\profile_with_distances.txt"
    output_file = '点随时间速率变化率.png'
    output_txt = '点随时间速率变化率.txt'
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ## 读取剖面点坐标
    profile_coords = read_profile_coordinates(profile_coords_file)
    print("Reading Data profile_Maxwell_data.......")


    # # 距离的单点图
    # # ##################
    # excel 剖面数据文件（老）data4000year\snv18\LowerCrust_Northern_cell.parquet
    # profile_Maxwell_data=get_excel_data(excel_filename=excel_filename,output_excel_file=output_excel_file,reference_point=reference_point,
    #                                     index=excel_filename_range_data,output_=output_,get_model=excel_filename_get_model)
    # extract_and_plot_from_data(profile_Maxwell_data, value_set, output_file)
    # parquet 剖面数据文件（新）
    profile_Maxwell_data=get_parquet_data(parquet_filename=parquet_filename,output_excel_file=output_excel_file,reference_point=reference_point,
                                        index=excel_filename_range_data,output_=output_,get_model=excel_filename_get_model)
    extract_and_plot_from_parpoure(profile_Maxwell_data, value_set, output_file)
    # # ##################
    # 导出速率变化数据 TXT
    # extract_and_save_data(profile_Maxwell_data, value_set, output_txt)


    os.startfile(output_file)
    end_time = time.time()
    print(f"Total execution time: {end_time - start_time:.2f} seconds")