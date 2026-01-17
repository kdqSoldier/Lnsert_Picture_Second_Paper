set GMT_SESSION_NAME=97401
gmt begin insettu10 png,df
gmt set MAP_FRAME_TYPE fancy
gmt set FORMAT_GEO_MAP=ddd:mm:ssF
gmt set FONT_ANNOT_PRIMARY 18,SimHei
gmt set FONT_ANNOT_SECONDARY 10 
gmt set MAP_SCALE_HEIGHT 0.4c
gmt set FONT_LABEL 18p,39
@REM gmt grdimage N30E090.earth_relief_01m_p.nc -JM40c -R101/111/33/39 -Ba1f0.5 -BWesN -Ctopo 
gmt grdimage earth_relief_15s.grd -JM40c -R100.8/111/32.8/39.2 -Ba1f0.5 -BWesN -Ctopo -I135/45+ne0.3
@REM gmt basemap -JM40c -R101/111/33/39 -Ba1f0.5 -BWesN 
gmt coast -W1/0.6p,gray -Lg102.5/33.85+c102.5/33.85+o2c/-5.5c+w400k+f+u 
gmt plot fault_blue.dat -W1p
gmt plot fault_orange.dat -W1p
gmt plot fault_red.dat -W1p
chcp 936
gmt text 六盘山断裂.txt -F+f25p,4,black+a-75+jTL -Gwhite
gmt text 海源断裂.txt -F+f25p,4,black+a-10+jTL -Gwhite -Dj0/-1.5c
@REM gmt text TJSF.txt -F+f30p,4,black+a7+jBR -Gwhite -Dj0/-1c
@REM echo 104.3 37.7 TJSF|gmt text -F+f25p,4,black+a0+jBR -Gwhite -Dj0/-1c
echo 104.3 34.8 西秦岭断裂 | gmt text -F+f25p,4,black+a-10+jTL -Gwhite
@REM echo 106.65 38.8 HLEPF|gmt text -F+f25p,4,black+a60+jBR -Gwhite -Dj0/-1c
chcp 936
echo 104.0 38.5 阿拉善块体 | gmt text -F+f35p,4,black 
echo 101.6 38.3 祁连造山带 | gmt text -F+f35p,4,black+jCM+a340
echo 104.5 36.2 陇西块体 | gmt text -F+f35p,4,black+jCM+a0
echo 108.9 36.2 鄂尔多斯块体 | gmt text -F+f35p,4,black
echo 102.3 34.2 青藏高原 | gmt text -F+f35p,4,black
echo 104.8 33.8 西秦岭块体 | gmt text -F+f35p,4,black
echo 108.5 34.3 渭河盆地 | gmt text -F+f35p,4,black
echo 106.65 38.8 银川断陷盆地 | gmt text -F+f35p,4,black+a60+jBR
gmt set FONT_ANNOT_PRIMARY 20
gmt plot -Ss0.5c continous_bedrock_station.txt -Gblue -l"Continous Bedrock" 
gmt plot -Ss0.5c continous_tosoil_station.txt -Gred -l"Continous Solum"
gmt plot -Sc0.4c compaign_bedrock_station.txt -Gblue -l"Compagin Bedrock"
gmt plot -Sc0.4c compaign_tosoil_station.txt -Gred -l"Compagin Solum"

@REM gmt plot -St0.7c linshituceng.txt -Gblue
@REM gmt plot -Ss0.7c linshijiyan.txt -Gred
gmt legend -DjBR+o0.2c/0.2c+w8c/4c+l1.3 -F+p1p+gwhite -S1.8 --FONT_LABEL=14p
gmt text stationname.txt -F+f8p,4,black+jTC -Dj0/0.2c
@REM echo 105.6081177 35.96757554 LP02 | gmt text -F+f10p,4,black+jTR -Dj0/0.2c
@REM echo 105.8133982 35.9600412 LP03 | gmt text -F+f10p,4,black+jTR -Dj0/0.2c
@REM echo 105.9635542 35.94960538 LP04 | gmt text -F+f10p,4,black+jTC -Dj0/0.2c
@REM echo 106.102886 35.91712503 LP05 | gmt text -F+f10p,4,black+jTC -Dj0/0.2c
@REM echo 106.2381577 35.91646741 LP06 | gmt text -F+f10p,4,black+jTL -Dj0/0.2c


chcp 936
gmt colorbar -DjBR+w15c/0.2c+o0/-0.7c+h -BWSEN -Bxa1000f500+l"海拔/m" -G200/5000
@REM gmt plot line.txt


gmt inset begin -DjTR+w10c/6c+o-0.15c/0c -F+gwhite+p0.5p
gmt set MAP_FRAME_TYPE inside
gmt set MAP_FRAME_PEN 2p
gmt set FONT_ANNOT_PRIMARY 8P
gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
gmt makecpt -Cearth -T0/6000/100 -Z


gmt grdimage earth_relief_15s.grd -R71/115/24/46 -JM10c -Ctopo -BWSrb -Ba10

echo 101 33 111 39 | gmt plot -Sr+s -W1.5p,red

chcp 936
echo 91.5 34 青藏高原 | gmt text -F+f18p,4,black

gmt inset end


gmt end show
