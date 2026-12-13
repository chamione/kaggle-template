# =============================================================================
# Kaggle 模板 Makefile
# 所有命令都通过 uv 运行, 自动使用项目虚拟环境 (.venv)
# =============================================================================

PY           := uv run
PKG          := kaggle_template
# 比赛名称 (留空则使用 configs/default.yaml 的 competition; 可临时覆盖: make data COMPETITION=titanic)
COMPETITION  ?=
# 新项目名 (make init NAME=my-competition 时自动重命名整个项目)
NAME         ?=

.DEFAULT_GOAL := help

.PHONY: help init data train predict submit eda format lint test clean

help: ## 显示帮助信息
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

init: ## 创建虚拟环境并安装依赖 (可选: make init NAME=项目名)
	$(if $(NAME),$(PY) python scripts/rename_project.py $(NAME),)
	uv sync --all-groups

data: ## 下载比赛数据到 data/raw (kagglehub, 公开比赛无需凭据)
	$(PY) python scripts/download_data.py $(if $(COMPETITION),-c $(COMPETITION),)

train: ## 训练模型 (交叉验证 + 全量训练)
	$(PY) python -m $(PKG).train

predict: ## 使用训练好的模型生成提交文件
	$(PY) python -m $(PKG).predict

submit: ## 提交结果到 Kaggle (需配置 Kaggle 凭据)
	$(PY) python scripts/submit.py $(if $(COMPETITION),-c $(COMPETITION),)

eda: ## 启动 Jupyter Lab 进行探索分析
	$(PY) jupyter lab

format: ## 格式化代码 (ruff format + fix)
	$(PY) ruff format src scripts tests
	$(PY) ruff check --fix src scripts tests

lint: ## 代码静态检查
	$(PY) ruff check src scripts tests

test: ## 运行测试
	$(PY) pytest

clean: ## 清理缓存文件
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
