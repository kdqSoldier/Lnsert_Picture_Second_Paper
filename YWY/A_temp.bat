set GMT_SESSION_NAME=97401
@REM gmt begin temp_lianxu_A png,pdf
gmt begin temp_liudong_A png,pdf
gmt set MAP_FRAME_TYPE fancy
gmt set FORMAT_GEO_MAP=ddd:mm:ssF
gmt set FONT_ANNOT_PRIMARY 18,Helvetica
gmt set FONT_ANNOT_SECONDARY 10
gmt set MAP_SCALE_HEIGHT 0.4c
gmt set FONT_LABEL 18p,39

@REM # 绘制地图边框和比例尺
gmt basemap -JM40c -R100.8/111/32.8/39.2 -Ba1f0.5 -BWesN

gmt makecpt -Cgray -T-300000/15000/100 -Z
gmt grdimage earth_relief_15s.grd -JM40c -R100.8/111/32.8/39.2 -Ba1f0.5 -I -t60 -BWesN
gmt coast -W1/0.6p,gray -Lg109.5/33.5+c109.5/33.5+o2.8c/-2.3c+w100k+f+u

@REM # 绘制断层线
gmt plot fault_blue.dat  -W1p
gmt plot fault_orange.dat  -W1p
gmt plot fault_red.dat  -W1p

@REM # 添加文本标签（LPSF 和 HYF）
gmt text LPSF.txt  -F+f25p,4,black+a-75+jTL -Gwhite
gmt text HYF.txt  -F+f25p,4,black+a-10+jTL -Gwhite -Dj0/-1.5c
echo 104.3 34.8 W-QLF | gmt text -F+f25p,4,black+a-10+jTL -Gwhite
echo 104.3 37.7 TJSF|gmt text -F+f25p,4,black+a0+jBR -Gwhite -Dj0/-1c
echo 106.65 38.8 HLEPF|gmt text -F+f25p,4,black+a60+jBR -Gwhite -Dj0/-1c
@REM # 添加区域标签
echo 104.0 38.5 Alax Block | gmt text -F+f35p,4,black
echo 101.6 38.3 Qilian Fold | gmt text -F+f35p,4,black+jCM+a340
echo 104.5 36.2 Longxi Block | gmt text -F+f35p,4,black+jCM+a0
echo 108.9 36.2 Ordos Block | gmt text -F+f35p,4,black
echo 102.3 34.2 Tibetan Plateau | gmt text -F+f35p,4,black
echo 104.8 33.8 WQL Block | gmt text -F+f35p,4,black
echo 108.5 34.3 Weihe Basin | gmt text -F+f35p,4,black
@REM # 修改字体大小
gmt set FONT_ANNOT_PRIMARY 20
@REM # 添加图例（调整位置和大小）
echo 109.2 39.05 | gmt plot  -St0.55c  -Gblack -W0.5p,black -l
echo 109.2 38.77 | gmt plot  -Sc0.45c  -Gblack -W0.5p,black -l
gmt legend -DjTR+o0.2c/0.2c+w8c/3.5c+l1.9 -F+p1p+gwhite -S1 
@REM # 生成 algae CPT 并绘制第一个颜色条 
gmt makecpt -Ccmocean/algae -T0.8/1.4/0.01 -Z 
@REM gmt plot temp_lianxu_rock_A.txt -Sc0.65c  -C -W0.5p,black
gmt plot temp_liudong_rock_A.txt -Sc0.65c  -C -W0.5p,black
gmt colorbar -DjTR+o1.7c/2.2c+w5c/0.3c+h -C -Bx0.2f0.2 -By+l"mm" 

@REM # 生成 amp CPT 并绘制第二个颜色条 
gmt makecpt -Ccmocean/amp -T0.4/1/0.01 -Z 
@REM gmt plot temp_lianxu_soil_A.txt -St0.75c -C -W0.5p,black
gmt plot temp_liudong_soil_A.txt -St0.75c -C -W0.5p,black
gmt colorbar -DjTR+o1.7c/0.75c+w5c/0.3c+h -C -Bx0.2f0.2 -By+l"mm" 


gmt end show
