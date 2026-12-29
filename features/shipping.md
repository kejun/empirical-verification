# 运费边界演练

## 验证对象
非负整数元的订单满 100 元免运费，否则 5 元。验证修复前后的 99、100、101 元，检查只改出错边界和错误地全部免运费的区别。

## 使用入口
直接运行 `python3 examples/shipping.py old 100` 应输出 5。把 old 改为 fixed 应输出 0。每次启动独立 CLI，不共享状态。

## 驱动与证据
在技能目录依次运行，使用不同的全新证据目录。三条命令的退出码有意不同，不要用 && 串联。

```sh
python3 examples/demo.py --case fixed --out run-fixed
python3 examples/demo.py --case fake --out run-fake
python3 examples/demo.py --case inconclusive --out run-inconclusive
```

| 情形 | 原先收费 | 候选收费 | 退出码及判断 |
|---|---|---|---|
| fixed | 5,5,0 | 5,0,0 | 0 支持 |
| fake | 5,5,0 | 0,0,0 | 1 反驳，99 元被误免 |
| inconclusive | 5,0,0 | 5,0,0 | 2 证据不足，基线没有复现 |

## 注意事项
读回每个目录的 evidence.json。记录内的子进程命令相对于 examples/。运行错误也可能产生退出码 2，需区分 reason、缺失报告和参数错误。不要覆盖既有证据。子进程执行完自动退出，无需清理服务。这个脚本内置运费规格，只能演练，不能替代目标项目的判据。
