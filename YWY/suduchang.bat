set GMT_SESSION_NAME=97401
gmt begin suduchang_after png 
@REM gmt begin suduchang_after1 png 
@REM gmt begin suduchang_before png 
@REM gmt begin liudong_suduchang_after png
@REM gmt begin lianxu_suduchang_after png
gmt set MAP_FRAME_TYPE fancy
gmt set FORMAT_GEO_MAP=ddd:mm:ssF
gmt set FONT_ANNOT_PRIMARY 18,Helvetica
gmt set FONT_ANNOT_SECONDARY 10 
gmt set MAP_SCALE_HEIGHT 0.4c
gmt set FONT_LABEL 18p,39
@REM gmt grdimage N30E090.earth_relief_01m_p.nc -JM40c -R101/111/33/39 -Ba1f0.5 -BWesN -Ctopo 
gmt grdimage earth_relief_15s.grd -JM40c -R100.8/111/32.8/39.2 -Ba1f0.5 -BWesN -Celevation
@REM gmt basemap -JM40c -R101/111/33/39 -Ba1f0.5 -BWesN 
gmt coast -W1/0.6p,gray -Lg102.5/33.85+c102.5/33.85+o2c/-5.5c+w400k+f+u 
gmt plot fault_blue.dat -W1p
gmt plot fault_orange.dat -W1p
gmt plot fault_red.dat -W1p
gmt text LPSF.txt -F+f25p,4,black+a-75+jTL -Gwhite
gmt text HYF.txt -F+f25p,4,black+a-19+jTL -Gwhite -Dj0/-1.5c
echo 104.3 37.7 TJSF|gmt text -F+f25p,4,black+a0+jBR -Gwhite -Dj0/-1c
echo 104.3 34.8 W-QLF | gmt text -F+f25p,4,black+a-10+jTL -Gwhite
echo 106.65 38.8 HLEPF|gmt text -F+f25p,4,black+a60+jBR -Gwhite -Dj0/-1c

echo 104.0 38.5 Alxa Block | gmt text -F+f35p,4,black 
echo 101.6 38.3 Qilian Fold | gmt text -F+f35p,4,black+jCM+a340
echo 104.5 36.2 Longxi Block | gmt text -F+f35p,4,black+jCM+a0
echo 108.9 36.2 Ordos Block | gmt text -F+f35p,4,black
echo 102.3 34.2 Tibetan Plateau | gmt text -F+f35p,4,black
echo 104.8 33.8 WQL Block | gmt text -F+f35p,4,black
echo 108.5 34.3 Weihe Basin | gmt text -F+f35p,4,black
gmt set FONT_ANNOT_PRIMARY 20

@REM gmt velo 1.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
gmt velo lianxu_rock_after_sudu+.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
gmt velo lianxu_rock_after_sudu-.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gred -W1.5p,red
gmt velo lianxu_tosoil_after_sudu+.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
gmt velo lianxu_tosoil_after_sudu-.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gred -W1.5p,red
gmt velo liudong_rock_after_sudu+.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
gmt velo liudong_rock_after_sudu-.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gred -W1.5p,red
gmt velo liudong_tosoil_after_sudu+.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
gmt velo liudong_tosoil_after_sudu-.txt -Se1c/0.95/0 -A0.5c+e+p0.5p -Gred -W1.5p,red
@REM gmt velo liudong_rock_after_sudu+1.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo liudong_tosoil_after_sudu+1.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt plot -Sc0.2c after_station+.txt -Gblue -W0.5p,black
@REM gmt plot -Sc0.2c after_station-.txt -Gred -W0.5p,black
@REM gmt plot -Sc0.2c after_lianxu_station+.txt -Gblue -W0.5p,black
@REM gmt plot -Sc0.2c after_lianxu_station-.txt -Gred -W0.5p,black
gmt plot -Sc0.2c after_liudong_station+.txt -Gblue -W0.5p,black
gmt plot -Sc0.2c after_liudong_station-.txt -Gred -W0.5p,black

@REM gmt velo lianxu_rock_before_sudu+.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo lianxu_rock_before_sudu-.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gred -W1p,red
@REM gmt velo lianxu_tosoil_before_sudu+.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo lianxu_tosoil_before_sudu-.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gred -W1p,red
@REM gmt velo liudong_rock_before_sudu+.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo liudong_rock_before_sudu+1.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo liudong_rock_before_sudu-.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gred -W1p,red
@REM gmt velo liudong_tosoil_before_sudu+.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo liudong_tosoil_before_sudu+1.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gblue -W1p,blue
@REM gmt velo liudong_tosoil_before_sudu-.txt -Se1c/0.95/0 -A0.3c+e+p0.3p -Gred -W1p,red


@REM echo 110.23 33.11 5.5c 2.3c 0 | gmt plot -Sr -Gwhite -W1p
@REM echo 109.59 33.23 5 0 0 0 0 | gmt velo -Se1c/0.95/0 -A0.4c+e+p1p -Gblack -W1p,black 

@REM # 朝上（北），蓝色箭头
echo 110.30 38 0 5 0 0 0 0 | gmt velo -Se1c/0.95/0 -A0.5c+e+p0.5p -Gblue -W1.5p,blue
@REM # 朝下（南），红色箭头
echo 110.50 39 0 -5 0 0 0 0 | gmt velo -Se1c/0.95/0 -A0.5c+e+p0.5p -Gred -W1.5p,red
echo 110.18 38.1 5\2610.5mm/yr| gmt text -F+f20p,1,blue+a90+jML -Dj0c/0c
echo 110.62 38.1 5\2610.5mm/yr | gmt text -F+f20p,1,red+a270+jMR -Dj0c/0c
@REM echo 110.25 33.01 5\2610.5mm/yr | gmt text -F+f18p,1,black
@REM gmt legend -DjBR+o0.5c/0.5c+w6c/2c+l1.5 -F+p1p+gwhite -S1


gmt colorbar -DjBR+w15c/0.2c+o0/-0.7c+h -BWSEN -Bxa1000f500+l"elevation/m" -G200/5000



gmt end show