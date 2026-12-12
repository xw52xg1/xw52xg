# Google Drive 非源码交付索引

- 日期目录：**[2026-12-12](https://drive.google.com/drive/folders/1__uIRgeolz8NGupYV0nSysHWglUzf9-g)**
- Git 分支：`xw52xg1/xw52xg@arena/bf2680d3-xw52xg`（最终提交哈希见 Drive 根目录 `GITHUB.json`）

| 子目录 | 链接 | 内容 |
| --- | --- | --- |
| `01_视频` | [打开](https://drive.google.com/drive/folders/16U4DM6VFkeIGSkmZ-bgdDoPNXMHRenFO) | 6 支独立演示 + 1 支 48 秒综合片，均为 1280×720 / 24fps / H.264 / AAC |
| `02_封面与联系表` | [打开](https://drive.google.com/drive/folders/1iK7nG7QbXFc174mMqTa0jYx9SsTl5zIS) | 交付总览、7 张封面、7 张带时间戳联系表、完整预览 ZIP |
| `03_拆片分析` | [打开](https://drive.google.com/drive/folders/1877uLXGII4IV5ro2VqYII53v48xGll8M) | `VIDEO.md`、`summary.json`、故事板、HTML 报告及完整 rea-video 结果 ZIP |
| `04_音频` | [打开](https://drive.google.com/drive/folders/1BwoLJxkqLvS-ULXc991i3gfEF45BbPtt) | 六条本轮原创配乐 WAV ZIP、B10 上游源 AAC 与来源说明 |
| `05_报告与许可` | [打开](https://drive.google.com/drive/folders/1j93Gyd0gpBTjpe6nDnjdzZK49R2lSjre) | 原始任务/分支、复现命令、任务报告、技术/看图验收、许可证与限制及汇总 ZIP |

根目录另有：

- `README.md`：Drive 专用阅读入口；
- `manifest.json`：每支片的流参数、实际解码帧、音频测量、QA 布尔项与 SHA256；
- `SHA256SUMS.txt`：主要媒体、封面、联系表和 ZIP 的校验值；
- `GITHUB.json`：分支、精确代码提交和六个上游 gitlink 的可点击地址。

## 上传与远端核验

- 已于 **2026-12-12** 实际上传：根目录 4 个文件，五个子目录分别为 **7 / 16 / 5 / 3 / 8** 个文件，共 **43 个交付文件**。
- 已重新调用 Drive 列表接口逐目录核对：无分页遗漏、无重复项，文件名、父目录、字节大小和 MD5 均与最终 staging 一致。
- Drive 已解析综合片媒体元数据为 **1280×720、47,999ms**（24fps 下 1,152 帧的毫秒取整）；本地严格视频流验收为 **48.000s / 1,152f**。
- 根目录权限接口仅返回所有者 `user/owner`，没有 `anyone` 或 `domain` 权限；Agent 未公开分享。

**不上传源码**：没有上传 `third_party/`、`pipeline/src/`、`scripts/`、`node_modules/`、`.venv/` 或任何可执行仓库源码。HTML 文件仅为 rea-video 生成的分析报告。

HTML 报告若需完整相对图片资源，请下载 `rea-reference-complete.zip` 后解压打开。
