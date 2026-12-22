# BIT-GIRL　白翎 BL-01

帝京理工大学 · 数字生命研究所 · 仿生界面工程中心

[进入交互车间](https://crgj.github.io/BIT-GIRL/)　·　[五镜头动作预览](https://crgj.github.io/BIT-GIRL/motion.html)　·　[白模竖屏演示](web/BL01_白模交互展示_9x16.mp4)　·　[设计规范](设计规范/白翎-BL01-戰姬設計規範/白翎%20BL-01｜戰姬設計規範.pdf)

![白翎的装配工位](web/checks/v4/live/studio.png)

打开车间，选择「舞蹈动作」试播六种风格的 36 段上半身编舞。拖动旋转镜头，滚轮缩放。工位面板可以调节循环流速、纤维摆幅与工作照明。首次载入需要下载模型，建议使用支持 WebGL 2 的桌面浏览器。

## 项目内容

| 入口 | 用途 |
| --- | --- |
| [Three.js 车间](web/) | 实时操作机体、工作台、环轨机械臂及照明无人机，可切换舞蹈与五镜头预览 |
| [角色模型](BL01_Rig/BL01_白翎.blend) | 在 Blender 5.1 中编辑 48 根骨骼和 86 个网格 |
| [动画工程](BL01_Rig/BL01_多视角动作.blend) | 12 秒、24 fps 的五机位动画，附[成片和镜头表](BL01_Rig/多视角动作.md) |
| [FBX](BL01_Rig/BL01_白翎.fbx) | 带蒙皮的交换模型，复杂材质以 Blender 工程为准 |
| [装配与验证](BL01_Rig/) | 材质库、重建脚本、三视图、装配检查及取样记录 |
| [设计规范](设计规范/) | 白模与彩稿、标识字形、材质规范及其来源 |
| [车间设计手册](地下核心组装车间/繭室_設計手冊_白翎定稿版.pdf) | B4-01 工位设计和白翎定稿图版 |

## 本地使用

已构建网页可直接打开 `web/index.html`。下载模型请先安装 Git LFS，再执行以下命令。

```sh
git lfs install
git clone https://github.com/crgj/BIT-GIRL.git
cd BIT-GIRL
git lfs pull
git lfs fsck
```

[网页说明](web/README.md)列出了构建与测试命令。网页和成品工程可独立使用。从最初的两个 FBX 重新配准和装配需要原始输入，文件名与校验值见[配准记录](BL01_Rig/checks/registration.json)。原始下载素材、临时帧和旧版机体未随仓库发布。

## 发布页面

GitHub Pages 使用 `gh-pages` 分支的根目录。更新网页并提交至 main 后，从仓库根目录执行 `python web/tools/publish-pages.py`。脚本从本地 main 提取已提交的三个入口和运行资源，以快进方式更新站点分支，保留源码工作区。
