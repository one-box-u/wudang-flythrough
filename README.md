# 飞跃武当山 · 雨霁金顶

**Wudang Flythrough** · [下载可渲染工程](https://github.com/one-box-u/wudang-flythrough/releases/latest) · [完整渲染与合成指南](docs/RENDER.md) · [资料来源和使用许可](CREDITS.md) · [文件校验值](SHA256SUMS.txt)

![破云后从侧面接近武当山金殿](screenshots/summit.jpg)

这条 118 秒的连续运镜从玄岳门前俯冲，沿山谷飞越太子坡和紫霄宫，侧掠南岩石殿，穿过暴雨与厚云，最后绕飞天柱峰金殿。两台摄影机沿相同轨迹运动，一台保留穿越机的俯仰和侧倾，另一台记录水平的 360° 全景。

以 60 fps 采样，每个视角 7,080 帧。模型内航程约 19.67 公里，跨山段经过时间压缩。建筑和森林依据公开资料重建，近景补充了程序化细节，布局和植被存在艺术化取舍。本项目仅发布渲染工程及少量截图。

## 先渲染一帧

从 [Releases](https://github.com/one-box-u/wudang-flythrough/releases/latest) 下载 **Wudang-Lite.blend**，用 [Blender 5.2 LTS](https://www.blender.org/) 打开。工程停在金殿近景第 6461 帧。将输出比例调至 25%，按 **F12** 即可试渲。文件内已打包图像和时间轴音轨，无需下载另外两个 ZIP。

| 按用途选择 | 内容 |
| --- | --- |
| Wudang-Lite.blend · 182 MB | 轻量地形，保留建筑、双机轨迹与林木实例。适合改机位或查看结构。 |
| Wudang-Full.blend · 353 MB | 完整地表三角网，含 957 万个地表三角面和 483 万个建筑及其他静态细节三角面。 |
| skyway.zip · 581 MB | 实际光追输入。含三维云场、相机、纹理、树木实例、檐下滴水源和静态网格。 |
| authoring.zip · 117 MB | 重新建模与生成 Blender 文件所需的数据、建筑缓存、贴图和时间轴混音素材。 |

只克隆仓库不会下载大型工程。需要修改代码时，下载相同版本的源码和所需附件。**Blender Cycles** 便于查看、修改和渲染模型，材质与天空采用近似设置。下面截图里的体积云、雨丝、湿面反射和光学处理由 **CUDA + NVIDIA OptiX** 实现。Blender 中做的修改不会自动传入独立渲染器。

## Blender 批量渲染

将下载的工程放入源码根目录的 projects 文件夹。以下命令每条分别生成一张 PNG，使用 Blender 内置 Python。命令行找不到 blender 时，请换成已安装的 Blender 可执行文件。

```bash
blender -b --factory-startup --disable-autoexec projects/Wudang-Lite.blend --python-exit-code 1 --python tools/blender_frame.py -- --view fpv --start 6461
blender -b --factory-startup --disable-autoexec projects/Wudang-Lite.blend --python-exit-code 1 --python tools/blender_frame.py -- --view 360 --start 6461
```

默认输出为 25% 尺寸、8 次采样，保存到 frames/fpv 或 frames/360。添加 `--end 6480` 可渲一段连续画面，结束帧包含在内。使用 `--scale 100 --samples 24` 恢复工程的 4K 输出参数。全景相机使用 3840 × 1920 的等距柱状投影，普通机位使用 3840 × 2160。

## 生产光追路径

需要 Linux、Python 3.11 或更高版本、NVIDIA RTX 光追设备、匹配的驱动与 OptiX 降噪资源、CUDA Toolkit 和支持 NVENC 的 FFmpeg。制作时使用过 L4 和 T4。将 skyway.zip 放入源码根目录的 production 文件夹。下面以 L4 为例，T4 请把 arch 改为 75。运行脚本前请阅读 [OptiX 许可](https://github.com/NVIDIA/optix-dev/blob/fff65c2a7c592f1ea5f1661ad7d2381cf965f9bd/LICENSE.txt)。

```bash
python tools/check_plan.py
python tools/prepare.py summit --frame 6461
cd summit
git clone --branch v9.0.0 --depth 1 https://github.com/NVIDIA/optix-dev.git optix
test "$(git -C optix rev-parse HEAD)" = fff65c2a7c592f1ea5f1661ad7d2381cf965f9bd || exit 1
arch=89
nvcc -std=c++17 -Ioptix/include -O3 -use_fast_math -arch=compute_${arch} --ptx trace.cu -o flight.ptx
nvcc -std=c++17 -Ioptix/include -O3 -use_fast_math -arch=sm_${arch} launch.cu -o master -ldl -lcuda
./master take.txt
```

单帧结果位于 `proof/s6460f.ppm` 和 `proof/s6460p.ppm`。内部帧号从零开始。将准备命令换成 `python tools/prepare.py whole --seconds 0 118` 并在新目录 whole 中运行相同编译及渲染命令，可生成所有 59 对无声视频段。每个时间片都渲染两个视角。也可使用 `--seconds 104 118` 只渲染金殿段。

按算力分摊时，三台机器分别用 `--shard 1 3`、`--shard 2 3`、`--shard 3 3` 在各自新目录准备。分配器按采样量划分连续区间。分段时自动预渲最多 5 个历史帧。相机、天气、种子和时间都按全片帧号计算。单帧校样不使用这段历史。

## 截图与镜头位置

| 00:03.85 · 玄岳门 | 00:40.67 · 太子坡 |
| --- | --- |
| ![雨中石牌坊](screenshots/gate.jpg) | ![爬坡的九曲黄河墙](screenshots/red-wall.jpg) |
| **01:05.37 · 紫霄宫** | **01:20.32 · 南岩绝壁** |
| ![紫霄殿、石阶和重檐](screenshots/palace.jpg) | ![沿岩壁掠过南岩石殿](screenshots/cliff.jpg) |

**01:39.45 · 穿出云层**

![从云层里看到山脊和阳光](screenshots/clouds.jpg)

**01:45.64 · 360° 球面展开**

![天柱峰金顶全景](screenshots/panorama.jpg)

## 从源码修改工程

参见[从源码重建、切分任务、合并双视角和写入全景标记](docs/RENDER.md)。

- [航线](src/route.py) 与 [山体](src/terrain4.py) 控制地标、米制坐标、相机和净空。[宫观](src/monuments.py)、[南岩和金顶](src/heights.py)、[山岩与细节](src/alpine.py) 负责程序化建模。
- [场景读取](src/sky_io.py) 从冻结的光追数据载入几何。[Blender 工程生成](src/skyway_blend.py) 和 [回读核对](src/verify_skyway.py) 用于编辑版。
- [材质与光路](renderer/trace.cu)、[体积天气](renderer/weather.h)、[雨水](renderer/rain.h)、[后期](renderer/post.h) 与 [渲染入口](renderer/launch.cu) 分开维护。工程包仅含数据，代码以仓库为准。

## 许可

代码与文档采用 [MIT](LICENSE)。原创模型、轨迹、动画和截图采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，允许署名后商用及改编。第三方资料各自保留许可。请查阅 [资料来源、网址与署名要求](CREDITS.md)，其中按景点列出了遗产地图、宫观照片、地形植被、贴图和单音采样来源。

