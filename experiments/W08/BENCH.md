# Waist validation plan / 腰部实物验证计划

[English](README.md) · [中文](README.zh.md) · [Load estimates / 需求](results/strength.json)

**Status · Pending hardware evidence / 待实测**

1. Record actual screw head, thread pitch, material, print orientation, wall count, moisture, hole process, tightening torque and temperature. Compare full stack-up against the 1 mm nominal roof, 0.5 mm pocket bottom clearance and 0.4 mm radial clearance. Reject bottoming or forced assembly.
2. Test individual boss and seat specimens using the intended process. Record pullout, splitting and permanent set. Inspect the pocket rim and layer interfaces. The model calls for 28.78 N axial and 4.64 N transverse demand per screw under the assumed load envelope. These are demands, not allowable loads.
3. Evaluate at least five independently made specimens per build direction as an initial screen. Proposed screening targets use twice the calculated demand, rounded up to 58 N axial and 10 N transverse per screw. Check combined loading and sustained preload on the full joint separately. Revisit the assumed envelope using measured acceleration and impact data.
4. Record load, displacement, cracking, loosening, residual backlash and post-test retention. An isolated single pull cannot establish fatigue life or validate the complete robot. Keep production on hold pending review of material scatter, fatigue, heat and assembly tolerances.

1. 记录实际螺钉头、螺距、材料、打印方向、壁数、湿度、制孔工艺、拧紧扭矩与温度。核对名义 1 mm 柱顶余厚、0.5 mm 槽底间隙和 0.4 mm 径向间隙。排除顶死和强行压装。
2. 按拟用工艺分别验证螺柱与头部座面，记录拔出、劈裂和残余变形，检查凹槽边缘和层间。假设工况下每颗螺钉的轴向和横向需求分别为 28.78 N 与约 4.64 N，许用载荷仍待测。
3. 建议每个打印方向至少用 5 件独立样件初筛。初筛目标按计算需求两倍向上取整，每颗轴向 58 N、横向 10 N。完整接口另测组合载荷和持续预紧。用实测加速度和冲击修正载荷假设。
4. 记录载荷、位移、开裂、松动、残余间隙和试验后的保持力。单次拔出无法证明疲劳寿命和整机可靠性，需评审材料离散性、疲劳、温升和装配公差后才能决定是否放行。
