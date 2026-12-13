# Kaggle 模板 (uv + Makefile)

一个结构清晰、可快速复用的 Kaggle 比赛模板。使用 [uv](https://docs.astral.sh/uv/) 管理 Python 依赖和虚拟环境，使用 `Makefile` 统一常用任务。

## 克隆到本地

```bash
git clone https://github.com/chamione/kaggle-template.git
cd kaggle-template
make init    # 创建虚拟环境并安装依赖
```

> 克隆后的**第一件事**：重命名项目（`kaggle-template` 只是模板占位名，不会一直叫这个名字），见下方「复用到新比赛」。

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

等价于执行 `uv sync --all-groups`，会在**当前文件夹**创建 `.venv` 虚拟环境并安装依赖。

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
| `make init`    | 创建虚拟环境并安装全部依赖               |
| `make data`    | 下载比赛数据到 `data/raw`                |
| `make train`   | 训练模型（CV + 全量）                    |
| `make predict` | 生成提交文件                             |
| `make submit`  | 提交结果到 Kaggle                        |
| `make eda`     | 启动 Jupyter Lab                         |
| `make format`  | 格式化代码（ruff）                       |
| `make lint`    | 静态检查（ruff）                         |
| `make test`    | 运行测试（pytest）                       |
| `make clean`   | 清理缓存                                 |

## 复用到新比赛

克隆后的**第一件事是重命名项目**（`kaggle-template` 只是模板占位名，用于具体比赛时应改成对应名称）：

1. 重命名目录：`mv kaggle-template my-competition`，然后 `cd my-competition`
2. 重命名 Python 包：`mv src/kaggle_template src/my_competition`
3. 全局替换引用 `kaggle_template` → `my_competition`，涉及：
   - `pyproject.toml`（`name` 与 `[tool.hatch.build.targets.wheel] packages`）
   - `Makefile`（`PKG := my_competition`）
   - `scripts/download_data.py`、`scripts/submit.py`、`tests/test_config.py`（`from kaggle_template...` 的 import）
4. 修改 `configs/default.yaml` 的 `competition`、`id_col`、`target_col` 等。
5. 在 `src/my_competition/features.py` 中实现该比赛的特征工程。
6. 如需新增模型，在 `models.py` 的 `get_model()` 中添加分支。
7. 包名变更后重新同步：`make init`

## 说明

- 模板自动适配**二分类**（AUC）与**多分类**（准确率，取 argmax）；回归任务请自行调整 `train.py` / `predict.py`。
- 切换模型时（`cfg.model.name`），需同步调整 `cfg.model.params`，不同库参数名可能不同。
- 数据、模型、提交文件均已加入 `.gitignore`，不会误提交大文件。
