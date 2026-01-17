
'''
@Description: 读取文件的所有方法，包括输出docx报告
@Author: QiLan Gao
@Date: 2025-07-01 16:34:37
@LastEditTime: 2025-09-30 10:13:00
@LastEditors: QiLan Gao
'''

# -*- coding: utf-8 -*-
import numpy as np ,os ,datetime,math
import pandas as pd
from docx import Document
from docx.shared import Inches
import shutil
import pyarrow.parquet as pq
import pyarrow as pa
import pyarrow.dataset as ds
from docx.oxml.ns import qn
from docx.shared import Pt

'''
@description: 打印 Parquet 的文件级/列级 metadata；path 可以是单文件或数据集目录，打印文件列信息
@Author: QiLan Gao
@Date: 2025-09-20 12:20:45
@return {*}
@param {*} path
'''
def show_parquet_metadata(path):

    def _b2s(x):
        return x.decode("utf-8", "ignore") if isinstance(x, (bytes, bytearray)) else x

    if os.path.isdir(path):
        # 目录数据集
        dataset = ds.dataset(path, format="parquet")
        schema = dataset.schema
        file_meta = schema.metadata or {}
        print("== File-level metadata ==")
        for k, v in file_meta.items():
            print(f"{_b2s(k)}: {_b2s(v)}")
        print("\n== Column-level metadata ==")
        for field in schema:
            md = field.metadata or {}
            md_print = { _b2s(k): _b2s(v) for k, v in md.items() }
            print(f"- {field.name}: {md_print}")
    else:
        # 单个 .parquet 文件
        pf = pq.ParquetFile(path)
        print("== File-level metadata ==")
        meta = pf.metadata.metadata or {}
        for k, v in meta.items():
            print(f"{_b2s(k)}: {_b2s(v)}")
        print("\n== Column-level metadata ==")
        sch = pf.schema_arrow
        for field in sch:
            md = field.metadata or {}
            md_print = { _b2s(k): _b2s(v) for k, v in md.items() }
            print(f"- {field.name}: {md_print}")


'''
@description: 读取经纬度坐标数据，输出数学坐标系和GS84坐标系(只对应小论文2的模型)
@Author: QiLan Gao
@Date: 2025-09-20 12:21:11
@return {*}
'''

def read_gps_coords_math(fault_path):

    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[0])/1,float(line_data[1])/1]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            # fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
            fault_data_GS84_nosort.append([(line_data_float[0]/1+11031.6659)/111.1951,(line_data_float[1]/1+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

'''
@description: 读取 pylith 模型地表形变Excel数据文件，返回 DataFrame，输出数学坐标系和GS84坐标系
@Author: QiLan Gao
@Date: 2025-09-20 12:22:20
@return {*}
@param {*} file_path
@param {*} sheet_name
@param {*} multiple
'''

def read_pylith_ground(file_path,sheet_name,multiple=1.0, type_ = 'xlsx'):
    if type_ == "xlsx":
        df_math,df_gs84 = read_pylith_ground_xlsx(file_path,sheet_name,multiple)
    elif type_ == "parpure":
        df_math,df_gs84 = read_pylith_ground_parpure(file_path,sheet_name,multiple)
    return df_math,df_gs84

def read_pylith_ground_xlsx(file_path,sheet_name,multiple=1.0,row_name = ["x", "y", "z","Ve", "Vn","Vzong"]):

    # 读取数据
    df_math = pd.read_excel(file_path, sheet_name=sheet_name,
                       names=row_name)
    df_gs84 = pd.DataFrame()

    df_gs84['lon'] = (df_math['x']/1 + 11031.6659) / 111.1951
    df_gs84['lat'] = (df_math['y']/1 + 2945.0435) / 89.1357
    df_gs84['Ve'] = df_math['Ve']*multiple
    df_gs84['Vn'] = df_math['Vn']*multiple
    df_gs84['Vzong'] = df_math['Vzong']*multiple
    return df_math,df_gs84


def read_pylith_ground_parpure(file_path,sheet_name,multiple=1.0):
    # time_hi	time_lo	x	y	z	vx	vy	vz

    # 读取数据
    df_math = pd.read_excel(file_path, sheet_name=sheet_name)
    df_gs84 = pd.DataFrame()

    df_gs84['lon'] = (df_math['x']/1 + 11031.6659) / 111.1951
    df_gs84['lat'] = (df_math['y']/1 + 2945.0435) / 89.1357
    df_gs84['Ve'] = df_math['vx']*multiple
    df_gs84['Vn'] = df_math['vy']*multiple
    return df_math[["x", "y", "vx", "vy"]],df_gs84

'''
@description: 读取断层数据，返回经纬度坐标和数学作坐标列表。读取的是cubit建模的数据(数学坐标系)。
@Author: QiLan Gao
@Date: 2025-09-20 11:41:11
@return {*}
@param {*} fault_path: 断层文件路径
'''
def red_fault_cubit(fault_path):
    
    fault_data_GS84_nosort , fault_data_math_nosort = [] , []
    with open(fault_path,"r") as f_data:
        f_datas = f_data.readlines()[1:]
        for line in f_datas:
            line_data=line.strip().split(",")
            # line_data_float = [float(line_data[1]),float(line_data[2]),round(float(line_data[3]),4)]
            line_data_float = [float(line_data[1]),float(line_data[2])]
            fault_data_math_nosort.append(line_data_float)
            # fault_data_GS84_nosort.append([(line_data_float[0]*111.1951-11031.6659)*1000,(line_data_float[1]*89.1357-2945.0435)*1000])
            fault_data_GS84_nosort.append([(line_data_float[0]/1000+11031.6659)/111.1951,(line_data_float[1]/1000+2945.0435)/89.1357])
    fault_data_math = sorted(fault_data_math_nosort, key=lambda x: x[0])
    fault_data_GS84 = sorted(fault_data_GS84_nosort, key=lambda x: x[0])
    # grid_x_flat_processed = (grid_x/1000 + 11031.6659) / 111.1951
    # grid_y_flat_processed = (grid_y/1000 + 2945.0435) / 89.1357
    # print(fault_data_math)
    return fault_data_math,fault_data_GS84

'''
@description: 读取 GNSS 数据文件，返回 DataFrame
@Author: QiLan Gao
@Date: 2025-09-20 12:22:53
@return {*}
@param {*} file_path
'''
def read_gnss_pd(file_path):

    df = pd.read_csv(file_path, sep=r"\s+")
    return df

'''
@description: 读取csv格式文件
@Author: QiLan Gao
@Date: 2025-09-20 12:23:01
@return {*}
@param {*} file_path
@param {*} sep 数据间隔符号
'''
def read_csv(file_path,sep=","):

    df = pd.read_csv(file_path, sep=sep)
    return df

'''
@description: 读取 pylith 模型地表形变Excel数据文件，返回 DataFrame。
和read_pylith_ground_xlsx列明不同，且没有左边转换
@Author: QiLan Gao
@Date: 2025-09-20 12:23:17
@return {*}
@param {*} file_path
'''
def read_model_pd(file_path):
    """
    读取模型数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+",header=None,names=["lon", "lat", "Ve","sVe", "Vn","sVn"])

    return df

'''
@description: 读取计算的欧拉极数据文件，从epc获取，返回 DataFrame
@Author: QiLan Gao
@Date: 2025-09-20 12:25:01
@return {*}
@param {*} file_path
'''
def read_ven_pd_pec(file_path):

    # 读取前两行注释，提取数据名和列名
    with open(file_path, 'r', encoding='utf-8') as f:
        header_lines = [next(f).strip() for _ in range(2)]

    # 数据集名称
    data_name = header_lines[0].lstrip("#").strip()

    # 列名
    column_line = header_lines[1].lstrip("# Format:").strip()
    column_names = [col.strip() for col in column_line.split(",")]

    # 读取数据本体
    df = pd.read_csv(file_path, skiprows=2, header=None, names=column_names)

    # 设置 DataFrame 
    df.name = data_name

    # 第三步：展示前几行（可选）
    print(f"DataFrame 名称: {df.name}")
    print(df.head())
    return df

'''
@description: 读取欧拉极，搭配read_ven_pd_pec()使用
@Author: QiLan Gao
@Date: 2025-09-20 12:25:40
@return {*}
@param {*} file_path
'''
def read_Euler_Pole_pd(file_path):

    return read_ven_pd_pec(file_path)

'''
@description: 保存 GNSS 数据到文件
@Author: QiLan Gao
@Date: 2025-09-20 12:26:37
@return {*}
@param {*} df
@param {*} file_path
@param {*} index
@param {*} sep
@param {*} header
'''
def save_csv(df, file_path, index=False,sep=' ',header=True):
    """
    保存 GNSS 数据到文件
    """
    df.to_csv(file_path, index=index, sep=sep,header=header)

'''
@description: 读取 GNSS 模拟数据，读取CSV的变种
@Author: QiLan Gao
@Date: 2025-09-20 12:26:55
@return {*}
@param {*} file_path
'''
def read_get_gnss_diff_simulation(file_path):
    """
    读取 GNSS 差分模拟数据
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

'''
@description: 读取ARCGIS导出的GNSS数据
@Author: QiLan Gao
@Date: 2025-09-20 12:27:20
@return {*}
@param {*} gnss_file
'''
def read_arcgis_data(gnss_file):
    gnss_file = gnss_file
    # gnss_file = r'GNSS_ALS.DAT' 
    # gnss_file = r'D:\ProJect\MATLAB\epc\2425424545.csv'
    df = pd.read_csv(gnss_file, sep='\t',header=None,skiprows=1,
                    names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn", "dVe", "dVn", "flag","Station", "TEST", "ytest2"])
    return df

'''
@description: 读取通过插值得到的GNSS模型地表形变数据，数据由eulerPole.py或者GNSS_onblack.py输出
@Author: QiLan Gao
@Date: 2025-09-20 12:27:45
@return {*}
@param {*} file_name
'''
def read_gnssmodel_gnssdat(file_name):
    file_name = file_name
    df = pd.read_csv(file_name, sep=' ')
    # station lon lat v_east(mm/yr) v_north(mm/yr) s_east(mm/yr) s_north(mm/yr) Ve_model Vn_model
    return df

def read_gnss_nobulk_geteulerpy(file_name):
    file_name = file_name
    # 'Station', 'lat', 'lon','Ve_pred', 'Vn_pred','Ve_res', 'Vn_res', 'Res_mm_per_yr','diff_ve','diff_vn'
    df = pd.read_csv(file_name, sep=',',skiprows=1 ,
                     names=['station','lat', 'lon','Ve_pred', 'Vn_pred','Ve_res', 'Vn_res', 'Res_mm_per_yr','diff_ve','diff_vn'])
    # station lon lat v_east(mm/yr) v_north(mm/yr) s_east(mm/yr) s_north(mm/yr) Ve_model Vn_model
    return df


def data2colname_gnssmodel_gnssdat(df):
    '''数据列名统一'''  
    pass

'''
@description: 读取insar数据，只有一列速率或者数据
@Author: QiLan Gao
@Date: 2025-09-20 12:29:08
@return {*}
@param {*} file_name
@param {*} clomu_name
'''
def read_insar_alsoNeoV(file_name,clomu_name='data'):

    df = pd.read_csv(file_name,sep=' ',names=['lon','lat',clomu_name])
    
    return df

'''
@description: 读取insar文件的所有数据
@Author: QiLan Gao
@Date: 2025-09-20 12:29:25
@return {*}
@param {*} file_name
@param {*} clomu_name
'''
def read_insar_allV(file_name,clomu_name='data'):

    df = pd.read_csv(file_name,sep=' ')
    
    return df

'''
@description: 读取ARCGIS中导出的insar数据
@Author: QiLan Gao
@Date: 2025-09-20 12:29:50
@return {*}
@param {*} file_name
'''
def read_arcgis_insar(file_name):
    
    df = pd.read_csv(file_name,sep='\t',skiprows=1,
                     names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn"])

    return df


'''
@description: 将文档所有样式字体设置为宋体，docx报告的输出，搭配draw_velocity_insar.py使用
@Author: QiLan Gao
@Date: 2025-09-20 12:30:19
@return {*}
@param {*} doc
'''
def set_font_songti(doc):
    """将文档所有样式字体设置为宋体"""
    style = doc.styles['Normal']
    style.font.name = u'宋体'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')
    style.font.size = Pt(12)
    # 标题样式也设置为宋体
    for s in doc.styles:
        if s.type == 1:  # paragraph style
            s.font.name = u'宋体'
            s._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')

'''
@description: 保存实验记录到 Word 文档，搭配draw_velocity_insar.py使用
@Author: QiLan Gao
@Date: 2025-09-20 12:30:57
@return {*}
'''
def save_experiment_record(
    docx_path,
    img_path,
    params,
    params_norm,
    dx_std, dy_std, dx_rmse, dy_rmse,
    df_final,
    insar_file,
    insar_all_file,
    model_data_all
):
    """
    保存实验记录到 Word 文档
    """
    doc = Document()
    set_font_songti(doc)
    doc.add_heading('InSAR 欧拉极实验记录', 0)

    doc.add_heading('实验图片', level=1)
    doc.add_picture(img_path, width=Inches(5))

    doc.add_heading('输入数据文件', level=1)
    doc.add_paragraph(f"InSAR数据: {insar_file}")
    doc.add_paragraph(f"InSAR全部数据: {insar_all_file}")

    doc.add_heading('欧拉极参数', level=1)
    doc.add_paragraph(f"拟合参数: 纬度 = {params[0]:.3f}°, 经度 = {params[1]:.3f}°, 速率 = {params[2]:.4f} deg/Myr")
    doc.add_paragraph(f"标准化欧拉极: 纬度 = {params_norm[0]:.3f}°, 经度 = {params_norm[1]:.3f}°, 速率 = {params_norm[2]:.4f} deg/Myr")

    doc.add_heading('统计量', level=1)
    doc.add_paragraph(f"dx标准差: {dx_std:.4f}")
    doc.add_paragraph(f"dy标准差: {dy_std:.4f}")
    doc.add_paragraph(f"合成标准差: {np.sqrt(dx_std**2 + dy_std**2):.4f}")
    doc.add_paragraph(f"dxRMS: {dx_rmse:.4f}")
    doc.add_paragraph(f"dyRMS: {dy_rmse:.4f}")

    doc.add_heading('保留站点与最终残差', level=1)
    table = doc.add_table(rows=1, cols=len(df_final.columns))
    hdr_cells = table.rows[0].cells
    for i, col in enumerate(df_final.columns):
        hdr_cells[i].text = str(col)
    for _, row in df_final.iterrows():
        row_cells = table.add_row().cells
        for i, item in enumerate(row):
            row_cells[i].text = str(item)

    doc.add_heading('模型数据（前10行）', level=1)
    table2 = doc.add_table(rows=1, cols=len(model_data_all.columns))
    hdr_cells2 = table2.rows[0].cells
    for i, col in enumerate(model_data_all.columns):
        hdr_cells2[i].text = str(col)
    for _, row in model_data_all.head(10).iterrows():
        row_cells = table2.add_row().cells
        for i, item in enumerate(row):
            row_cells[i].text = str(item)

    doc.save(docx_path)
    print(f"实验记录已保存到 {docx_path}")

'''
@description: 自动新建实验结果文件夹，并保存所有结果和原始数据文件。搭配draw_velocity_insar.py使用
@Author: QiLan Gao
@Date: 2025-09-20 12:31:21
@return {*}
'''
def save_experiment_folder(
    folder_prefix="实验记录docxANDdata",
    img_path='insar_velocity_map2.png',
    docx_path=None,
    insar_file='arcgis_insar.insatdat',
    insar_all_file='arcgis_insar_all.insatdat',
    csv_files=None
):
    """
    自动新建实验结果文件夹，并保存所有结果和原始数据文件
    """
    now_str = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    folder = f"{folder_prefix}\\insar_exp_{now_str}"
    os.makedirs(folder, exist_ok=True)

    # 复制图片
    if os.path.exists(img_path):
        shutil.copy(img_path, folder)
    # 复制word文档
    if docx_path and os.path.exists(docx_path):
        shutil.move(docx_path, folder)
    # 复制csv等结果文件
    if csv_files:
        for f in csv_files:
            if os.path.exists(f):
                shutil.copy(f, folder)
    # 复制原始数据
    if os.path.exists(insar_file):
        shutil.copy(insar_file, folder)
    if os.path.exists(insar_all_file):
        shutil.copy(insar_all_file, folder)
    print(f"实验所有结果已保存到文件夹：{folder}")

'''
@description: 追加实验结果到总Word文档，搭配draw_velocity_insar.py使用
@Author: QiLan Gao
@Date: 2025-09-20 12:31:38
@return {*}
'''
def append_experiment_summary(
    docx_path,
    img_path,
    threshold,
    dx_std, dy_std, dx_rmse, dy_rmse,
    params,
    lat_norm, lon_norm, rate_norm
):
    """
    追加实验结果到总Word文档
    """

    if os.path.exists(docx_path):
        doc = Document(docx_path)
        set_font_songti(doc)
    else:
        doc = Document()
        set_font_songti(doc)
        doc.add_heading('InSAR 欧拉极实验汇总', 0)

    doc.add_heading(f'实验时间：{datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', level=1)

    doc.add_paragraph(f"过滤系数 threshold = {threshold}")

    doc.add_heading('统计量', level=2)
    doc.add_paragraph(f"dx标准差: {dx_std:.4f}")
    doc.add_paragraph(f"dy标准差: {dy_std:.4f}")
    doc.add_paragraph(f"合成标准差: {math.sqrt(dx_std**2 + dy_std**2):.4f}")
    doc.add_paragraph(f"dxRMS: {dx_rmse:.4f}")
    doc.add_paragraph(f"dyRMS: {dy_rmse:.4f}")

    doc.add_heading('最终拟合欧拉极参数', level=2)
    doc.add_paragraph(f"纬度 = {params[0]:.3f}°, 经度 = {params[1]:.3f}°, 速率 = {params[2]:.4f} deg/Myr")
    doc.add_paragraph(f"标准化欧拉极：纬度 = {lat_norm:.3f}°, 经度 = {lon_norm:.3f}°, 速率 = {rate_norm:.4f} deg/Myr")

    doc.add_heading('速度场图', level=2)
    if os.path.exists(img_path):
        doc.add_picture(img_path, width=Inches(5))

    doc.add_page_break()
    doc.save(docx_path)
    print(f"实验汇总已追加到 {docx_path}")


'''
@description: 读取pylith导出的parquet地表形变数据文件，并实现经纬度转换
@Author: QiLan Gao
@Date: 2025-09-20 12:31:51
@return {*}
@param {*} path_path
'''
def read_ground_parquet(path_path):
  
    df_gs84 = pd.DataFrame()
    
    if not os.path.exists(path_path):
        raise FileNotFoundError(f"未找到文件: {path_path}")

    df_path = pd.read_parquet(path_path)
    df_gs84["time_hi"] = df_path["time_hi"]
    df_gs84["time_lo"] = df_path["time_lo"]
    df_gs84["lon"] = (df_path['x']/1000 + 11031.6659) / 111.1951
    df_gs84["lat"] = (df_path['y']/1000 + 2945.0435) / 89.1357
    df_gs84["z"] = df_path["z"] +0
    df_gs84["Ve"] = df_path["vx"]
    df_gs84["Vn"] = df_path["vy"]
    df_gs84["Vz"] = df_path["vz"]

    return df_gs84


'''
@description: 读取 .parquet，通用
@Author: QiLan Gao
@Date: 2025-09-20 12:32:38
@return {*}
@param {*} path_path
'''
def read_cellpoint_parquet(path_path):
 
    df_gs84 = pd.DataFrame()
    
    if not os.path.exists(path_path):
        raise FileNotFoundError(f"未找到文件: {path_path}")

    df_path = pd.read_parquet(path_path)
    
    return df_path

if __name__ == "__main__":
    data_path = r'new_data\ground_pred4000_sn2121.parquet'
    # 测试读取函数
    df_value= read_cellpoint_parquet(data_path)
    # pf = pq.ParquetFile()
    print(df_value["time_hi"].unique())
    df1 = df_value[df_value["time_hi"] == 10]

    # 查看 metadata（文件级 + 列级）
    # show_parquet_metadata(data_path)

    print(df1[:2])



