# CKA 六周实操课

42 天，每天一个独立文件夹。用费曼技巧学习 Kubernetes 管理。先解释一个问题，再去实验里找证据，最后把最初的解释修正到新手也能听懂。

## 开始学习

下载或克隆仓库。直接打开 `index.html` 可阅读课程。为了让浏览器在各页之间共享学习记录，推荐运行以下命令。

```bash
git clone https://github.com/Jack1412/cka_tutorial.git
cd cka_tutorial
python3 -m http.server 8042 --bind 127.0.0.1
```

打开 [本机课程首页](http://127.0.0.1:8042/) 并展开「环境准备」。若已有本地仓库，只需在仓库根目录执行最后一条命令。GitHub 文件预览显示 HTML 源码。静态页面不依赖第三方脚本，浏览器不会执行实验命令。笔记与评分仅存在当前浏览器的本地存储中，请定期导出，不要录入私钥、令牌和个人敏感信息。

## 学习路线

| 周次 | 入口 | 实验交付 |
|---|---|---|
| 1 | [架构、Pod 与对象管理](day01/tutorial.html) | 从另一个 Pod 验证双副本网页，解释自动补副本 |
| 2 | [工作负载与调度](day08/tutorial.html) | 让错误的健康探针阻止发布并完成回滚 |
| 3 | [kubeadm 与权限](day15/tutorial.html) | 两台虚拟机初始化、加入、补丁升级、离线快照恢复 |
| 4 | [网络与存储](day22/tutorial.html) | 入口路由、策略允许与拒绝测试、动态供给和回收 |
| 5 | [故障排查](day29/tutorial.html) | 用日志、事件、端点和指标完成值班复盘 |
| 6 | [限时模拟与复习](day36/tutorial.html) | [模拟 A](day36/lab.html) 和 [模拟 B](day40/lab.html)，各 120 分钟、11 题、100 分 |

每个 `dayXX/tutorial.html` 包含导入问题、机制解释、类比、具体案例和延伸阅读。`dayXX/lab.html` 包含任务、参考命令、验收标准、项目交付、三道回忆题和复述区。实验先独立尝试，再查看参考操作。错题要留下原判断、反例、修订解释和下一条验证命令。

## 实验范围

本课程以 Kubernetes 1.37 为练习基线。常规实验使用独立 kind 集群 cka-lab。第 15–18、21、26、31、32 天使用两台可回滚的专用虚拟机。不要在工作环境、共享集群或生产机器执行。课程中的命令需要逐段阅读，先确认目标与前提。所有题目均为原创练习，模拟成绩不能直接换算为正式考试成绩。

参考 [CNCF 考纲](https://github.com/cncf/curriculum/blob/master/CKA_Curriculum.pdf)、[官方 FAQ](https://docs.linuxfoundation.org/tc-docs/certification/faq-cka-ckad-cks)、[考试允许的资料](https://docs.linuxfoundation.org/tc-docs/certification/certification-resources-allowed)。考前请重新核对版本、监考要求和资料范围。

## 编辑与测试

在 `src/cka_course/` 修改教学素材，用 Python 3.8 或更高版本执行 `python3 src/cka_course/build.py` 重建页面。安装 beautifulsoup4 和 PyYAML 后运行 `python3 tests/check.py`，另用 `node --check assets/app.js` 验证前端脚本。检查范围见 [制作记录](docs/progress.md)。
