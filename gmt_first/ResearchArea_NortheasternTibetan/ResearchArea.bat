@REM set GMT_SESSION_NAME=97401
gmt begin CN-regional-faults png
    gmt makecpt -Cmytopo.cpt -T-1500/6500/10 -Iz 
    gmt grdimage earth_relief_15s.grd -JM20c -R99/110/33/40 -Ba1f0.5,39 -BWseN -I+a-20+nt0.4+m0 -t25
    gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\CN-faults.gmt -W0.5p,99 
    gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\range_border_small.txt -W1.2p,black,- -A 
    gmt velo D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\gnss_ordos_last_neu_velocity1.txt -Se0.15c/0.8/0 -A0.1c+e+h0+n -G58/95/205 -W0.5p,58/95/205 
    # 模拟数据
    @REM gmt velo D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\interpolated_10km_data_GS84.txt -Se0.15c/0.8/0 -A0.1c+e+h0+n -Gred -W0.5p,red
    gmt velo D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\interpolated_10km_gps_data_GS84.txt -Se0.15c/0.8/0 -A0.1c+e+h0+n -Gred -W0.5p,red

    @REM gmt convert D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\CN-faults.gmt -aL="断层名称" -Td | gmt plot -Sqn1:+Lh+f6p,39

    gmt colorbar -G0/6500 -Dx0.3c/0.5c+w5c/0.2c+h  -Bx0a1500
    echo 106.6 39.8 5mm/yr | gmt text -F+f10p,4,black
    echo 106.8 39.79 5 0 0 0 0 | gmt velo -Se0.15c/0.8/0 -A0.1c+e+h0+n -Gblack -W0.5p,black
    gmt inset begin -DjTR+w6.56c/3.04c+o-0.8c/0c
        gmt set MAP_FRAME_TYPE inside
        gmt set MAP_FRAME_PEN 2p
        gmt set FONT_ANNOT_PRIMARY 8P,Times-Roman
        gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
        gmt makecpt -Cearth -T0/6000/100 -Z
        gmt grdimage earth_relief_01m.grd -R71/115/24/46 -JM? -CTibet.cpt -BWSlb -Ba10
        echo 101 33 110 40 | gmt plot -Sr+s -W2p,red 
        echo 93 32 Tibetan Plateau | gmt text -F+f7p,4,black -Gwhite
    gmt inset end

    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 104.2 38.8 鄂尔多斯块体 | gmt text -F+f15p,39,black 
    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 108.2 37.2 阿拉善块体 | gmt text -F+f15p,39,black
    @REM gmt set PS_CHAR_ENCODING Standard+
    @REM chcp 936
    @REM echo 102.3 34.0 青藏高原块体 | gmt text -F+f15p,39,black

    gmt basemap -JM20c -R99/110/33/40 -Ba1f0.5,39 -BWseN

    gmt set PS_CHAR_ENCODING Standard+
    chcp 936
    gmt legend legend.txt -DjBR+w2.8c+o0.1c/0.1c -F12p,39+p1p+gwhite
gmt end show


@REM gmt begin CPT
@REM gmt makecpt -CSCM/bilbao -T-1/1/0.25
@REM gmt colorbar -Dx0c/0c+w10c/1c+h -B0
@REM gmt end show

@REM gmt inset begin -DjTR+w13c/7c+o-0.8c/0c
@REM     gmt set MAP_FRAME_TYPE inside
@REM     gmt set MAP_FRAME_PEN 2p
@REM     gmt set FONT_ANNOT_PRIMARY 8P,Times-Roman
@REM     gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
@REM     gmt makecpt -Cearth -T0/6000/100 -Z
@REM     gmt grdimage @earth_relief_01m.grd -R71/115/24/46 -JM? -CTibet.cpt -BWSlb -Ba10
@REM     echo 101 33 110 40 | gmt plot -Sr+s -W2p,red 
@REM     echo 93 32 Tibetan Plateau | gmt text -F+f15p,4,black -Gwhite
@REM gmt inset end

@REM set GMT_SESSION_NAME=97401
@REM gmt begin CNs png
@REM     gmt basemap -JM20c -R99/110.5/33/40
@REM     echo 109.8 39.8 5mm/yr | gmt text -F+f10p,4,black
@REM     echo 108.8 39.79 5 0 0 0 0 | gmt velo -Se0.15c/0.8/0 -A0.1c+e+h0+n -Gblack -W0.5p,black
@REM     gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\range_border_small.txt -W1.2p,black,- -A
@REM     echo 109.8 37.0 5mm/yr | gmt text -F+f10p,4,black
@REM gmt end show