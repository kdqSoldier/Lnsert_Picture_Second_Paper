'''
@Description: 读取pylith模拟结果中的应力应变数据。具体代码在pylith模拟部分，这里已经是老代码，输出Excel文件
@Author: QiLan Gao
@Date: 2025-07-16 21:12:14
@LastEditTime: 2025-07-17 12:44:13
@LastEditors: QiLan Gao
'''
# import h5py

# def print_structure(name, obj):
#     print(name)
#     for key, val in obj.attrs.items():
#         print(f"  Attr: {key} = {val}")

# file= r"D:\ubuntu_data\second_article\auto_small_vertical_07-16_20-19-44\output\NCPTP_interseismic-UpperCrust_Southern.h5"

# with h5py.File(file, "r") as f:
#     f.visititems(print_structure)


import h5py
import numpy as np
import pandas as pd

def read_h5(file,excel_output):
    h5_file = file  # 你需要在外部定义 file 或替换为具体路径
    excel_output = excel_output

    datasets_to_export = {
        "vertex_fields/displacement": "Displacement",
        "cell_fields/cauchy_stress": "CauchyStress",
        "cell_fields/cauchy_strain": "CauchyStrain",
        "geometry/vertices": "Vertices",
        "viz/topology/cells": "Cells",
        "time": "TimeSteps",
    }

    # 只输出第一个时间步
    only_one_step = True            # True 表示只输出一个时间步
    selected_step_index = -1      # 选择的时间步索引：0 表示第一个，-1 表示最后一个，1 表示第二个，依此类推

    column_labels = {
        "vertex_fields/displacement": ["disp_x", "disp_y", "disp_z"],
        "cell_fields/cauchy_stress": ["s_xx", "s_yy", "s_zz", "s_xy", "s_yz", "s_xz"],
        "cell_fields/cauchy_strain": ["e_xx", "e_yy", "e_zz", "e_xy", "e_yz", "e_xz"],
        "geometry/vertices": ["x", "y", "z"],
    }
    main(h5_file,excel_output,datasets_to_export,only_one_step,selected_step_index,column_labels)

def main(h5_file,excel_output,datasets_to_export,only_one_step,selected_step_index,column_labels):
    with h5py.File(h5_file, "r") as f:
        with pd.ExcelWriter(excel_output, engine='openpyxl') as writer:
            has_sheet = False

            for dataset_path, base_sheet_name in datasets_to_export.items():
                if dataset_path not in f:
                    print(f"❌ 跳过不存在的数据集：{dataset_path}")
                    continue

                data = f[dataset_path][:]
                shape = data.shape

                try:
                    if data.ndim == 3:
                        total_steps = shape[0]
                        step_indices = []

                        if only_one_step:
                            idx = selected_step_index if selected_step_index >= 0 else total_steps + selected_step_index
                            if not (0 <= idx < total_steps):
                                print(f"⚠️ 时间步索引越界：{idx}，跳过 {dataset_path}")
                                continue
                            step_indices = [idx]
                        else:
                            step_indices = range(total_steps)

                        for t in step_indices:
                            df = pd.DataFrame(data[t])
                            # 自动加列名（若可用）
                            if dataset_path in column_labels and df.shape[1] == len(column_labels[dataset_path]):
                                df.columns = column_labels[dataset_path]
                            sheet_name = f"{base_sheet_name}_t{t}"[:31]
                            df.to_excel(writer, sheet_name=sheet_name, index=False)
                            print(f"✅ 写入 {sheet_name}")
                            has_sheet = True

                    elif data.ndim == 2:
                        df = pd.DataFrame(data)
                        if dataset_path in column_labels and df.shape[1] == len(column_labels[dataset_path]):
                            df.columns = column_labels[dataset_path]
                        sheet_name = base_sheet_name[:31]
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                        print(f"✅ 写入 {sheet_name}")
                        has_sheet = True

                    elif data.ndim == 1:
                        df = pd.DataFrame(data, columns=[base_sheet_name])
                        sheet_name = base_sheet_name[:31]
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                        print(f"✅ 写入 {sheet_name}")
                        has_sheet = True

                    else:
                        print(f"⚠️ 不支持的数据维度: {dataset_path}, shape={shape}")

                except Exception as e:
                    print(f"❌ 错误: {dataset_path} -> {e}")

            if not has_sheet:
                raise Exception("没有成功写入任何 sheet，Excel 文件无法保存。")

def read_excel(excel_file,out_excel_file,parameter=3.16880878140289E-08):
    import pandas as pd

    # 文件路径
    excel_file =excel_file
    output_excel = out_excel_file

    # 筛选条件
    z_target = 0.0  # 目标 Z 值
    tolerance = 1  # 容差，防止浮点误差

    #时间步选择
    t_index = -1  # -1 表示最后一个时间步，如果你想手动选第52步则改为51
    sheet_suffix = f"_t{t_index if t_index >= 0 else '51'}"

    # Sheet 名称
    sheet_names = {
        "vertices": "Vertices",
        "displacement": f"Displacement{sheet_suffix}",
        "stress": f"CauchyStress{sheet_suffix}",
        "strain": f"CauchyStrain{sheet_suffix}",
        "time": f"TimeSteps{sheet_suffix}",
    }

    # 读取各表
    df_vertices = pd.read_excel(excel_file, sheet_name=sheet_names["vertices"])
    df_vertices['x'] = (df_vertices['x']/1000+11031.6659)/111.1951
    df_vertices['y'] = (df_vertices['y']/1000+2945.0435)/89.1357
    df_vertices['z'] = df_vertices['z']/1000
    df_disp = pd.read_excel(excel_file, sheet_name=sheet_names["displacement"])*1000
    df_stress = pd.read_excel(excel_file, sheet_name=sheet_names["stress"])
    df_strain = pd.read_excel(excel_file, sheet_name=sheet_names["strain"])
    df_time = pd.read_excel(excel_file, sheet_name=sheet_names["time"])*parameter

    # 获取时间值
    time_value = df_time.values[t_index if t_index >= 0 else -1][0]

    # 找到 Z 接近目标值的索引
    z_filter = (df_vertices["z"] - z_target).abs() < tolerance
    selected_idx = df_vertices[z_filter].index

    # 提取对应数据
    result = pd.concat([
        df_vertices.loc[selected_idx].reset_index(drop=True),
        df_disp.loc[selected_idx].reset_index(drop=True),
        df_stress.loc[selected_idx].reset_index(drop=True),
        df_strain.loc[selected_idx].reset_index(drop=True),
    ], axis=1)

    # 添加时间列
    result["time"] = time_value

    # 导出
    result.to_excel(output_excel, index=False)
    print(f"✅ 输出完成：{output_excel}")
    import os
    # os.startfile(output_excel)


if __name__ == "__main__":
    file = r"D:\ubuntu_data\second_article\auto_small_vertical_07-16_20-19-44\output\NCPTP_interseismic-UpperCrust_Southern.h5"
    file2 = r"D:\ubuntu_data\second_article\auto_small_vertical_07-16_20-19-44\output\NCPTP_interseismic-UpperCrust_Southern.h5"
    file_da = {
                'Southern':[r"D:\ubuntu_data\second_article\auto_small_vertical_07-16_20-19-44\output\NCPTP_interseismic-UpperCrust_Southern.h5",r'output_data_S.xlsx',r'filtered_output_zslice_S.xlsx'],
                'Northern':[r"D:\ubuntu_data\second_article\auto_small_vertical_07-16_20-19-44\output\NCPTP_interseismic-UpperCrust_Northern.h5",r'output_data_N.xlsx',r'filtered_output_zslice_N.xlsx']
        }
    for key in file_da:
        print(key)
        value = file_da[key]
        # read_h5(value[0],value[1])
        read_excel(value[1],value[2])
        continue
        # pass