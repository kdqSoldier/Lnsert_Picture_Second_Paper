'''
@Description: 
@Author: QiLan Gao
@Date: 2025-07-01 22:28:38
@LastEditTime: 2025-09-20 11:20:16
@LastEditors: QiLan Gao
@Description: 文件转换，用于欧拉极扣取。主要是将arcgis/gnss/insar选择的GNSS数据格式转换为epc可以识别的数据格式。
'''
import pandas as pd
import read_file

'''
@description: GNSS(arcgis)数据转换为epc格式
@Author: QiLan Gao
@Date: 2025-09-20 11:20:48
@return {*}
'''
def gnss2epc():
    # names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn", "dVe", "dVn", "flag","Station", "TEST", "ytest2"])
    gnss_file =r'test_arcgis.dat'
    datada = read_file.read_arcgis_data(gnss_file)
    epc_data = pd.DataFrame()
    epc_data= datada[['Station',"lat","lon","Vn","Ve","dVn","dVe"]].copy()
    epc_data['Vn'] = epc_data['Vn']/1000
    epc_data['Ve'] = epc_data['Ve']/1000
    # epc_data['flag'] = epc_data['flag']*0

    read_file.save_csv(epc_data,file_path=f'py_epc.neu',header=None)

'''
@description: insar转换为epc格式
@Author: QiLan Gao
@Date: 2025-09-20 11:21:06
@return {*}
'''
def insar2epc():
    # names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn"])
    gnss_file =r'arcgis_insar_all.insatdat'
    out_file = r'insar_epc_all.neu'
    datada = read_file.read_arcgis_insar(gnss_file)
    datada.rename(columns={'OBJECTID': 'Station'}, inplace=True)
    epc_data = pd.DataFrame()
    epc_data= datada[['Station',"lat","lon","Vn","Ve"]].copy()
    epc_data['Vn'] = epc_data['Vn']/1000
    epc_data['Ve'] = epc_data['Ve']/1000
    epc_data["dVn"] = 0.1
    epc_data["dVe"] = 0.1
    epc_data["shape"] = 0.0
    # epc_data['flag'] = epc_data['flag']*0

    read_file.save_csv(epc_data,file_path=out_file,header=None)
    print(f"文件{gnss_file}转换完成！ EPC文件文件保存在{out_file}")

if __name__ == "__main__":
    insar2epc()