# AI / CAD 维护说明
单位 mm。底盒左前下角为原点，+X 右，+Y 后壁，+Z 上。src/build.py 是设计源。docs/parts.txt 是板体资料。docs/parts.json 中 min_mm、max_mm、envelope_xyz_mm 是完整版装配包络，含接头或线缆。上盖打印坐标为 (x,98-y,64.8-z)。装配用 assembly 中同名变体，打印仅用 print。

Python 3.14 构建顺序

    python -m pip install -r requirements.txt
    python src/build.py
    python src/build.py --leak --pulse
    python src/build.py --pulse
    python src/build.py --leak
    python src/views.py

单选输出 pulse-only 和 leak-only，默认只分发 basic、full。构建检查壳体连通及两两重叠体积小于 0.0001 mm³。不要用 -O 禁用断言。打印公差、线束、声学、射频和绑带受力需另验。

不使用螺丝固定。TF 槽中心 X=45/57，Y=14/45，3.6×2。盖板槽 X=12/86，Y=4/94，4×2。APDS 侧带窗 Y=53..56，Z=38..40。双孔位置待实测。背垫中央让空 2.2，检查焊脚。雷达朝 +Y，禁止移回漏水电极下。更新后复建四变体并同步人用说明、图册。
