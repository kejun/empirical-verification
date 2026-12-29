# 内置工具地图

在本技能目录执行。无需启动服务器、安装依赖或连接网络。只读检查 `python3 --version`、`python3 examples/demo.py --help` 和 `python3 scripts/paired.py --help`。若行为异常，先检查解释器、当前目录、目标文件和输出目录是否已存在。

| 功能 | 入口与覆盖代码 | 成功证据 |
|---|---|---|
| [修复判断](shipping.md) | examples/demo.py 和 examples/shipping.py | 真实 CLI 子进程输出、版本摘要、三个分支的判断 |
| [耗时目标判断](paired.md) | scripts/paired.py 和 examples/timing.csv | 每对降幅的中位数、区间和指标结论 |

`tests/test_cli.py` 从隔离工作目录调用 CLI。覆盖范围限于表中行为，不代表项目用例、插件注册或语言模型行为覆盖率。
