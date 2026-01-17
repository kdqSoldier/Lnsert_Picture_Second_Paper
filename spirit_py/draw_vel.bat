@REM set GMT_SESSION_NAME=97401
gmt begin gps_velocity_map1 png
    gmt set MAP_FRAME_TYPE = fancy
    gmt set FONT_TAG 16p,Times-Roman
    gmt set FONT_ANNOT_PRIMARY 10p,Times-Roman,black 

    @REM gmt makecpt -Cmytopo.cpt -T-1500/6500/10 -Iz 
    @REM gmt grdimage earth_relief_15s.grd -JM20c -R99/110/33/40 -Ba1f0.5+f16p -BWseN -I+a-20+nt0.4+m0 -t35 -Cmytopo.cpt
    gmt makecpt -Celevation -T-0/6000/10 
    gmt grdimage earth_relief_15s.grd -JM20c -R99.5/110/30.5/40.5 -Ba1f0.5+f16p -BWseN -I+a-45+nt0.25+m0
    gmt plot CN-faults.gmt -W0.5p,99 
    @REM gmt plot D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\range_border_small.txt -W1.2p,black,- -A 
    gmt velo GNSS0520.dat -Se0.2c/0.8/0 -A0.2c+e+h0+n -G#3a5fe1 -W0.5p,#3a5fe1
    @REM gmt text D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\GNSS_name.txt -F+f7p,Helvetica-Bold,black+jMC -D0/0.2c

    @REM gmt convert D:\ProJect\GMT_DRAW\ResearchArea_NortheasternTibetan\china-geospatial-data-GB2312\CN-faults.gmt -aL="断层名称" -Td | gmt plot -Sqn1:+Lh+f6p,39

    @REM gmt colorbar -G0/6500 -Dx0.3c/0.5c+w5c/0.2c+h  -Bx0a1500+f12p,Times-Roman
    gmt colorbar -Dx0.3c/0.5c+w5c/0.2c+h  -Bx0a1000 --FONT_ANNOT_PRIMARY=14p,Times-Roman
    echo 109.4 38.5 5mm/yr | gmt text -F+f14p,4,black
    echo 108.25 38.49 5 0 0 0 0 | gmt velo -Se0.2c/0.8/0 -A0.4c+e+h0+n -Gblack -W0.8p,black
    gmt inset begin -DjTR+w6.56c/3.04c+o-0.8c/0c
        gmt set MAP_FRAME_TYPE inside
        gmt set MAP_FRAME_PEN 2p
        gmt set FONT_ANNOT_PRIMARY 8P,Times-Roman
        gmt set MAP_ANNOT_OFFSET_PRIMARY 2P
        gmt makecpt -Cearth -T0/6000/100 -Z
        @REM gmt grdimage earth_relief_01m.grd -R71/115/24/46 -JM? -CTibet.cpt -BWSlb -Ba10,4
        gmt grdimage earth_relief_01m.grd -R71/115/24/46 -JM? -BWSlb -Ba10,4 -Celevation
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

    @REM gmt basemap -JM20c -R99/110/33/40 -Ba1f0.5,4 -BWseN

    gmt set PS_CHAR_ENCODING Standard+
    chcp 936
    gmt legend gmt_first\ResearchArea_NortheasternTibetan\legend.txt -DjBR+w3.5c+o0.1c/0.1c -F16p,4+p1p+gwhite
    gmt plot gmt_first\ResearchArea_NortheasternTibetan\Gmt_my_fault_HAIYU.gmt -W2.2P,#BF1D2D
    @REM gmt plot poumian_line.txt -W2.5p,black,- -A
    @REM gmt plot Gmt_my_fault_HAIYU.dat -W1.0P,red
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





@REM set GMT_SESSION_NAME=97401
@REM gmt begin gps_velocity_map png
@REM     gmt set MAP_FRAME_TYPE = fancy
@REM     gmt set FONT_TAG 10p,Times-Roman
@REM     gmt set FONT_ANNOT_PRIMARY 10p,Times-Roman,black 

@REM     gmt grdimage earth_relief_15s.grd  -R99.5/110/30/40.5 -Ba1f1 -BWseN -Ctopo -I+a-45+nt0.3+m0
@REM     @REM gmt basemap -JM20c -R100/110/30/45 -Ba1f1 -BWSen+g238

@REM     @REM gmt plot Gmt_my_fault_HAIYU.dat -W1.6P,black

@REM     gmt plot fault_all_china.dat -W1p,GRAY60

@REM     gmt velo GNSS0520.dat -Se0.18c/0.0/0 -A0.18c+e+h0+n -G58/95/205 -W0.5p,58/95/205

@REM     @REM gmt velo doundsmall.txt -Se0.2c/0.95/0 -A0.15c+e+h0+n -Gblack -W0.2p,black

@REM     @REM gmt text -F+f4p,0.5,blue settext.txt



@REM     @REM gmt text labels.txt -F+f15p,black+jCM -D0.2c/0.2c

@REM     @REM gmt plot range_border_small.txt  -W1.0p,black,- -A
@REM     @REM gmt plot range_border_all.txt -W1.0p,black,- -A

@REM     @REM echo 101.1 33.2 102.9 33.6 | gmt plot -Sr+s -W0.5p,black -Gwhite
@REM     echo 109.2 30.4 5mm/yr | gmt text -F+f12p,4,black
@REM     echo 109.0 30.4 5 0 0 0 0 | gmt velo -Se0.3c/0.95/0 -A0.2c+e+h0+n -Gblack -W0.5p,black

@REM gmt end 



