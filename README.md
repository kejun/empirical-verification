# empirical-verification · AI Coding Agent 实证验证

把对软件的判断写成可被推翻的主张，在开发前后用相同判据取证。适用于支持 SKILL.md 的 Agent。核心流程无依赖，示例和配对分析使用 Python 3.9+ 标准库。

## 安装和调用

将压缩包解压至目标仓库的 `.agents/skills/`，确认路径为 `.agents/skills/empirical-verification/SKILL.md`。若目标已存在，先比较版本。让客户端重新发现技能，或在新会话中直接指定该文件。不同客户端的技能目录和触发方式可能不同。

示例请求可直接复制，更换任务对象即可。

- `$empirical-verification 只验证当前 diff 声称的修复。以修改前版本为基线，找能骗过已有测试的错误实现，验证最终状态，别改产品。`
- `$empirical-verification 修复标签重复导入。先记录复现与反例，再实现并跑回归。分别回答缺陷是否修复、是否遵守大小写契约。`
- `$empirical-verification 判断构建缓存是否使典型任务的配对耗时降幅中位数至少达到 15%。分开冷热缓存，核对构建产物一致性。`

## 与开发流程配合

如需按项目约定自动引用，可将以下文字按需放入目标项目 AGENTS.md。本包不修改任何目标项目的路由。

> 修复缺陷、重构或声称性能改善时，读取 .agents/skills/empirical-verification/SKILL.md。开发前确定判据和基线，实施时沿用项目的测试和驱动方式，交付前按主张提供实测值、反例和证据定位。缺失的必要证据标为证据不足。

用仓库现有规则管理需求、开发和发布。若已配置 coding-workflow，在其「实现与验证」阶段复用本技能的记录。若有 verify-*，用它驱动真实产品。本技能不自动触发 CI、上传证据或阻止合并。

## 在技能目录自检

```sh
python3 -B -m unittest discover -s tests -v
```

参见[操作说明](SKILL.md)、[实验选择](references/methods.md)、[记录模板](references/record.md)、[演练与指标工具](features/README.md)。示例数据只用于演练，不代表真实项目效果。
