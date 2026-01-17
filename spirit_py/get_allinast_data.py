'''
@Description: 从三个insar数据文件组合insar速度场文件
@Author: QiLan Gao
@Date: 2025-07-05 09:16:34
@LastEditTime: 2025-07-07 11:03:34
@LastEditors: QiLan Gao
'''
import os
import read_file

def get_insra_data():
    insar_file = {
        'file_ve':r'C:\Users\adsuer1\Desktop\搬砖2\小论文2\insar数据\INSAR_VE.txt',
        'file_vn':r'C:\Users\adsuer1\Desktop\搬砖2\小论文2\insar数据\INSAR_VN.txt',
        'file_vu':r'C:\Users\adsuer1\Desktop\搬砖2\小论文2\insar数据\INSAR_VU.txt'
        }
    insar_data = {
        'insar_ve':[],
        'insar_vn':[],
        'insar_vu':[]
        }

    for key in insar_file:
        file_path = insar_file[key]
        data_key = key.replace('file', 'insar')
        data = read_file.read_insar_alsoNeoV(file_path,data_key)    
        insar_data[data_key] = data

    return insar_data

insar_data = get_insra_data()
# 合并所有数据，以 'lon' 和 'lat' 为键
df_insar_merge = insar_data['insar_ve'].merge(insar_data['insar_vn'], on=['lon', 'lat'])
df_insar_merge = df_insar_merge.merge(insar_data['insar_vu'], on=['lon', 'lat'])
# df_insar_merge.c

print(df_insar_merge.head(5))

# read_file.save_csv(df_insar_merge,os.path.join(r"C:\Users\adsuer1\Desktop\搬砖2\小论文2\insar数据","insar_data.insatdat"))
read_file.save_csv(df_insar_merge,"insar_data.insatcsv",sep=',')
pass
