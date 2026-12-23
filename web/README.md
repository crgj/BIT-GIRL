# 白翎 BL-01 · Three.js V4

帝京理工大学　虚拟生命研究中心　地下核心组装车间 B4-01

使用支持 WebGL 2 的 Edge 或 Chrome 打开[组装车间](index.html)或[动作预览](motion.html)。离线使用时保留同级 assets 文件夹及三个 HTML 入口。浏览器若禁用了本地脚本，可在 web 目录运行 `npm start`，访问 [本机页面](http://127.0.0.1:4173/)。

## 舞蹈动作

![车间实时预览](checks/v4/live/studio.png)

在首页选择「舞蹈动作」，按舞种选择 36 段上半身编舞。拖动进度条查看拍点，切换速度、循环或连播。演示时机械臂自动退到侧面。工位设置可调整蓝色管路的流速和肌束的晃动幅度。键盘 9 切换无人机视角。

[12 秒演示](checks/v4/live/BL01_dynamics.mp4) · [舞段清单](checks/v4/live/tracks.json) · [运动采样](checks/v4/paths.json)

## 白模交互演示

[观看 30 秒竖屏录制](BL01_白模交互展示_9x16.mp4)。前半段播放五个镜头，随后环绕机体一周并放大面甲，最后调整头、肩、肘、躯干和手指。竖屏展开关节面板时，模型位于面板上方。

在已安装依赖的 web 目录执行 `node tools/record-motion.mjs` 可按 24 fps 重录，需要 Edge、FFmpeg 和 WebGL 2。脚本按帧驱动页面时间并加上触点标记，录制结果用于展示操作，不衡量实时帧率。

## 观察动作

[进入动作预览](https://crgj.github.io/BIT-GIRL/motion.html)。右侧立方体按钮切换白模和材质。白模下把鼠标移到机体表面可局部查看材质，移开会自动还原。再点一次立方体，冰蓝色波纹从胸口扩散到全身。已开启系统减少动态效果时直接切换。触摸屏可使用按钮切换整机材质，拖动手势用于旋转。按 H 隐藏界面，单击画面或按 Esc 恢复。

![同一帧的实时模型与原片](checks/v4/compare.png)

- 空格播放或暂停。1 至 5 选择苏醒、抬臂、指序、回身、归位。方向键逐帧移动。12 秒，24 帧每秒，288 帧。初始停在第 1 帧。
- 拖动旋转，右键拖动平移，滚轮缩放。双击回到原镜头。R 查看完整机体，F 全屏。切换到手部会暂停并定位至末帧，便于观察指链。
- 右侧第一枚按钮打开「模型与关节」。可叠加头、胸、肩、肘、手指调整，切换材质、白模、线框或隐藏分组。相机按钮仅导出三维画面 PNG。
- 自动精度在播放时使用 1,442,361 个三角面，暂停后切到完整的 9,213,975 个三角面。可手动固定精度。低显存设备建议选「流畅播放」。完整网格会增加加载时间、内存与显卡负担。
- 原片对照左侧为 WebGL，右侧为 Blender 原片，窄屏会改用上下排列。两者共用原片播放时间和 4∶5 画幅。对照会保留手动姿态与图层，比较前可在「模型与关节」中重置全部。显示器刷新率与设备性能会影响呈现帧率。

## 操作车间

![车间里的 V4 机体](checks/v4/workshop/shot2.png)

车间使用同一套机体和骨骼，默认采用实时网格，可在「机体」页勾选完整网格。1 至 9 切换视角。点击部件切到相应控制，双击对焦。调节环轨、六轴、夹爪、托盘、照明、面甲和肌束，或启动装配演示。H 隐藏控制台，R 复位，S 保存画面。

车间的装配演示与动作页的五镜头表演分别控制。自由调节没有完整碰撞求解。GLB 按导出时的姿态、可见分组及当前精度烘焙，保留车间与静态机体，采用简化的标准材质。动画骨骼、流光、实时景深和调色仅在网页中生效。完整网格导出需要较多内存。

## 资产与验证

Blender 动作工程提供 86 组网格、4,624,448 个源顶点、48 根骨骼、19 种材质和 8 盏灯。保留拓扑三角面与面甲 UV，接缝处复制顶点。关节约束烘焙为逐帧局部变换，WebGL 2 顶点着色器执行双四元数蒙皮。透光、反射、遮蔽和柔光按实时预算重建。遮蔽来自静止姿态的 72 个深度视图，透明混合无法完全复现 Cycles 的多次散射与折射。

[几何抽查](checks/v4/geometry.json) 和 [GPU 顶点抽查](checks/v4/webgl.json) 覆盖九帧、每帧全部 86 个网格的 3,268 个采样点。对 Blender 求值顶点的 WebGL 最大偏差为 0.01632 mm。误差以毫米记录，仅评估采样点位置。另见 [浏览器记录](checks/v4/player.json)和[审查与修复](checks/v4/review.md)。

## 构建与复测

使用 Node.js 24，在 web 目录依次执行。浏览器自动测试调用本机 Microsoft Edge。离线浏览不需要安装依赖。

```powershell
npm ci
npm run build
npm test
node tools/check-materials.mjs
npm run verify:rig -- --gpu
npm run check
npm run check:dance
npm run check:workshop -- 1 2 3 4 5 6 7 8 glb test
```

`src/performance` 包含共享机体、材质、骨骼、车间挂载、动作页与镜头。资源包在 `assets/v4`。用现有资源重建网页无需 Blender。要从 Blender 重新提取，需使用工作区同级 BL01_Rig 目录里的原工程和影片，离线包未重复附带该工程。运行以下命令后再执行上面的构建与复测。

```powershell
$blender='C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
& $blender -b ../BL01_Rig/BL01_多视角动作.blend -t 10 --python-exit-code 1 -P tools/blender_performance.py
python -m pip install --target ../BL01_Rig/cache/ao_deps moderngl glcontext numpy
python tools/occlusion.py
node tools/pack-performance.mjs
node tools/build-performance.mjs
```

Three.js、Meshoptimizer 及原项目资源许可随 assets 目录保留。
