# 从工程文件到可播放画面

所有命令从与版本标签相符的源码根目录执行。直接打开已打包的 Blender 文件时无需下载 ZIP、安装 CUDA 或登录云端。两条路径共用场景和相机，着色器各自独立。

## 1　选择输入

下载 [v1.0.0 发布附件](https://github.com/one-box-u/wudang-flythrough/releases/tag/v1.0.0)，将所需文件放进对应目录。准备脚本使用 Python 3.11 以上的标准库，核对 SHA256SUMS.txt 后才会解包。直接下载的 Blender 文件也可比对[哈希清单](../SHA256SUMS.txt)。

```text
projects/
    Wudang-Lite.blend       可独立使用
    Wudang-Full.blend       可独立使用
production/
    skyway.zip              光追数据，另用于重新生成 Blender 工程
    authoring.zip           模型、材质、地形和混音输入
```

使用已打包的 Blender 工程时，点击时间轴标记或输入帧号定位。靠近树林的镜头用几何节点控制显示范围，视图半径初值 180 米，离线半径 560 米。调大半径会增加内存和渲染开销。

| 推荐位置 | 时间 | Blender 帧号，从 1 起 |
| --- | --- | --- |
| 石牌坊 | 00:03.85 | 232 |
| 九曲黄河墙 | 00:40.67 | 2441 |
| 紫霄殿 | 01:05.37 | 3923 |
| 南岩石殿 | 01:20.32 | 4820 |
| 破云 | 01:39.45 | 5968 |
| 金殿 | 01:47.67 | 6461 |

## 2　从生产数据重建 Blender 工程

需要两个 ZIP 和 Blender 5.2 LTS。第一次执行时使用全新的源码副本，避免覆盖人工修改过的模型。解包目标是 inputs，生成的工程位于 projects。若已从发布页下载同名工程，可在另一份源码目录执行。打包阶段不需要安装额外的 Blender 插件。

```bash
python tools/prepare.py --authoring
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python src/skyway_blend.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python src/skyway_blend.py -- --full-terrain
blender -b --factory-startup --disable-autoexec projects/Wudang-Lite.blend --python-exit-code 1 --python src/verify_skyway.py
```

最后一条会比较 7,080 个时间点的相机参数、音轨、网格与 1,035,406 株植物的位置、尺寸及旋转。把文件名换成 Wudang-Full.blend 可核对完整地形。若已自行修改工程，验证脚本会报告它和发布基准的差异。

## 3　选择视角和输出范围

[Blender 命令行助手](../tools/blender_frame.py)接收从 1 开始的帧号，**包含**结束帧。下面命令生成金殿附近两秒的 PNG 序列并在本地编码。全景文件可用 2∶1 等距柱状投影查看。示例只处理画面。

```bash
blender -b --factory-startup --disable-autoexec projects/Wudang-Lite.blend --python-exit-code 1 --python tools/blender_frame.py -- --view 360 --start 6361 --end 6480 --scale 25 --samples 8
ffmpeg -n -framerate 60 -start_number 6361 -i frames/360/%04d.png -frames:v 120 -c:v libx264 -crf 17 -pix_fmt yuv420p preview.mp4
```

将视角改成 fpv 时，编码命令的输入目录也改为 frames/fpv。批量助手会拒绝覆盖已有帧。可用 `--out` 指定新的输出目录。

## 4　复现 CUDA 与 OptiX 渲染

按[首页编译步骤](../README.md#生产光追路径)准备目录。以下为三种独立用法，选一条即可。核验时可先运行 `python tools/check_plan.py`，它不依赖 GPU。

```bash
python tools/prepare.py proof-run --frame 6461
python tools/prepare.py short-run --seconds 104 108
python tools/prepare.py whole-run --seconds 0 118
```

GPU 渲染使用偶数秒区间，**不含**结束秒。切换目录后运行编译命令，确保当前目录包含 planet、textures、sky.rgba 和 take.txt。生成的短片和全片片段保存在该工作目录下的 output 文件夹。一次运行的每个片段包含两个视角、各 120 帧。制作时使用 CUDA 13.0.88、OptiX 9.0 头文件和 580.82.07 驱动。需有驱动提供的 OptiX 降噪资源、NVENC 编码器及对应的 FFmpeg 支持。不同显卡、驱动或浮点实现的结果可能稍有差异。

- 查看 `nvidia-smi`、`nvcc --version` 和 `ffmpeg -hide_banner -encoders`，确认 GPU 架构、工具链和 h264_nvenc 编码器。单帧模式使用 PPM，可先将编译和光追与编码问题分开检查。
- [渲染计划](../renderer/full.txt)的第一行依次表示宽度、普通视角开关、球面开关、降噪开关、最大光路深度、编码质量、曝光及渲染模式。后续各行依次为起始帧、结束帧、两路每像素采样数和片段名。帧号从零开始。公开版对片段名和参数范围增加了检查。
- 生产方案采用 HDR 照明、最多五级光路、近景镜面反射、直接光可见性、间接光、材质和法线引导降噪与时间累积。普通视角每像素 18–48 次采样，全景视角 14–36 次。全景直接计算球面方向，保持水平地平线。
- 雨滴按三维位置投影，利用主光线距离做遮挡。瓦檐落水来自实际屋面顶点。云顶基准约 1498 米，并沿山势变化。天气、镜头和随机序列共享全局帧号。
- 划分多机作业时，每台使用同一版本的 skyway.zip，指定不同的 `--shard` 编号。三个工作目录可分别使用 `--shard 1 3`、`--shard 2 3`、`--shard 3 3`。也可以按完整的 2 秒边界手动分配时间段。各机都在自己的新目录运行。合并前把无重名的文件放到同一个目录。避免直接重跑已有输出，底层编码器会写入同名片段。

## 5　合并光追片段与全景标记

[合并工具](../tools/assemble.py)需要 FFmpeg、ffprobe 和 Python 3.11+。它检查文件顺序、尺寸、帧率和时长，保留 H.264 原始画面。使用完整混音时先解包 authoring.zip。只要无声画面可省略 `--audio`。

```bash
git clone https://github.com/google/spatial-media.git spatial-media
git -C spatial-media checkout 2308497c39bb604a7c3ba56ac17e302f2b1b6a96
python tools/assemble.py short-run/output --seconds 104 108 --audio inputs/audio/master.m4a --spatial spatial-media/spatialmedia --out short-preview
```

合并全片时，改为 whole-run/output、`--seconds 0 118` 和新输出目录。短片会按区间截取混音并重新编码声音。全片直接复用 AAC。省略 `--spatial` 会保留 2∶1 展开画面，但不会写入 Spherical Video V2 标记。全景宽度覆盖完整 360°，在单个方向上放大时会损失细节。

## 6　修改航线或程序化几何

修改生成脚本时使用单独的工程副本。建议安装 NumPy、SciPy、OpenCV、embreex、fontTools、Shapely 和 mapbox-earcut。重算云场还需与环境匹配的 CuPy。发布包已包含建筑和树木缓存，默认重建无需原始字体。

- [route.py](../src/route.py) 的控制点决定位置、水平朝向、俯仰、侧倾和焦点。执行 `python src/route.py` 会写入 inputs/work/route.npz。相机矩阵在 c 数组中，每行 20 个小端 float32。渲染器读取工作目录下的 planet/camera.bin。
- 改航线后，建议按顺序运行 `python src/inspect4.py`、`python src/landscape.py terrain forest`、`python src/scene_io.py` 和 `python src/precip.py`。这会在 inputs/planet 下重算地表、林分、相机和水滴源。同步检查建筑净空和树木相交，确认后将整个新 planet 放进独立的渲染工作目录，代替其中的基准副本。请勿混用不同版本的实例文件和原型。
- 若要重新生成宫观题字，请先将环境变量 WUDANG_FONT 设置为有权使用且覆盖所需汉字的 TTF 文件。运行 `python src/heights.py` 后再运行 `python src/alpine.py`。紫霄宫原型另由 palace.py 和 undergrowth.py 生成。缓存文件采用本项目坐标和材质编号，修改后需重新生成光追输入。林木几何库参见 grove.py 和 needles.py。
- [prepare.py](../src/prepare.py) 生成 GPU 纹理和多级采样数据，[atmosphere.py](../src/atmosphere.py) 生成三维云场。制作时使用 384³ 四通道云场。Blender 场景与外部渲染器共享输入几何，直接在 Blender 里移动物体仅影响 Blender 版本。

## 版本验证

本次发布校验过静态网格、相机与音轨，使用 Blender 5.2 后台渲染了普通和全景样帧，并从公开版输入重建、回读了轻量工程。还验证了双视角分段拼接、全景标记、时长和分区覆盖。OptiX 路径来自实际使用过的生产代码，本次发布时未重新进行全片 GPU 渲染。

