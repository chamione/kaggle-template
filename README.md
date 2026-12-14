# template-kaggle

需要 Git、Python 3.11+ 和 uv。进入已命名的空目录，执行以下命令。末尾的点表示当前目录。

~~~bash
git clone https://github.com/chamione/template-kaggle.git .
make init
~~~

没有 Make 时运行 `python init.py`。初始化会移除指向本模板的 GitHub 远端，保留本地提交历史。
用 `git remote -v` 检查。普通 clone 完成后仍有关联，请先初始化再提交。

如果本机已存有模板，可以直接在空目录执行以下命令，使用模板最新本地提交创建独立仓库。

~~~powershell
python E:/kaggle2612/template-kaggle/init.py
~~~

文件夹 `1213digit-recognizer` 对应项目 `1213digit-recognizer` 和包 `src/_1213digit_recognizer`。
项目名转为小写，连续分隔符转成连字符。纯中文目录可指定 `make init NAME=titanic`。
比赛标识请在 `configs/default.yaml` 单独填写。维护模板本身时使用 `uv sync --all-groups`。

## 目录结构

```
kaggle_template/
├── Makefile                  # 常用任务入口 (make init / train / predict ...)
├── pyproject.toml            # 项目配置与依赖 (uv)
├── .python-version           # Python 版本
├── configs/
│   └── default.yaml          # 比赛配置 (路径 / 数据 / 模型 / 训练参数)
├── data/
│   ├── raw/                  # 原始数据 (git 忽略)
│   ├── processed/            # 处理后的数据 (git 忽略)
│   └── submission/           # 提交文件 (git 忽略)
├── notebooks/                # Jupyter 探索分析
├── scripts/
│   ├── download_data.py      # 下载比赛数据
│   └── submit.py             # 提交结果
├── src/
│   └── kaggle_template/      # 核心代码包
│       ├── config.py         # 配置加载
│       ├── data.py           # 数据加载
│       ├── features.py       # 特征工程 ★ 主要修改处
│       ├── models.py         # 模型工厂
│       ├── train.py          # 训练入口
│       ├── predict.py        # 预测入口
│       └── utils.py          # 通用工具
└── tests/                    # 单元测试
```

## 快速开始

### 1. 初始化环境 (创建 `.venv` 并安装全部依赖)

```bash
make init
```

初始化脚本最后执行 `uv sync --all-groups`，会在**当前文件夹**创建 `.venv` 虚拟环境并安装依赖。

### 2. 配置比赛

比赛名称可在 `Makefile` 顶部指定（留空则使用 `configs/default.yaml` 的 `competition`）：

```makefile
COMPETITION ?=   # 例如 titanic; 可临时覆盖: make data COMPETITION=titanic
```

数据列名等在 `configs/default.yaml` 中配置：

```yaml
competition: ""        # 比赛名称 (如 titanic)
data:
  train_file: train.csv
  test_file: test.csv
  id_col: id            # 提交文件 ID 列 (测试集无该列时按 1..N 生成)
  target_col: target    # 训练集目标列
  # submit_target_col: xxx  # 可选: 提交目标列 (默认同 target_col)
```

### 3. 下载数据

使用 [kagglehub](https://github.com/Kaggle/kagglehub)，公开比赛**无需配置凭据**：

```bash
make data
```

数据会被下载到 `data/raw`。如需提交结果 (`make submit`)，仍需配置 Kaggle 凭据
（`KAGGLE_USERNAME` / `KAGGLE_KEY` 环境变量，或 `~/.kaggle/kaggle.json`）。

### 4. 训练 / 预测 / 提交

```bash
make train      # 交叉验证 + 全量训练，保存模型到 models/
make predict    # 生成 data/submission/submission.csv
make submit     # 提交到 Kaggle
```

## 所有可用命令

运行 `make help` 查看：

| 命令           | 说明                                     |
| -------------- | ---------------------------------------- |
| `make init`    | 初始化项目并安装依赖                     |
| `make data`    | 下载比赛数据到 `data/raw`                |
| `make train`   | 训练模型（CV + 全量）                    |
| `make predict` | 生成提交文件                             |
| `make submit`  | 提交结果到 Kaggle                        |
| `make eda`     | 启动 Jupyter Lab                         |
| `make format`  | 格式化代码（ruff）                       |
| `make lint`    | 静态检查（ruff）                         |
| `make test`    | 运行测试（pytest）                       |
| `make clean`   | 清理缓存                                 |

## 说明

- 模板自动适配**二分类**（AUC）与**多分类**（准确率，取 argmax）；回归任务请自行调整 `train.py` / `predict.py`。
- 切换模型时（`cfg.model.name`），需同步调整 `cfg.model.params`，不同库参数名可能不同。
- 数据、模型、提交文件均已加入 `.gitignore`，不会误提交大文件。
