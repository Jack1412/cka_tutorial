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

Day 1 保留完整入门讲解。Day 2–42 每天有一份八节教程和一份实验手册。先读问题写下预测，跟着案例理解原理，再进入实验页操作。两页共用实验资源，只执行一次。完成主实验后，改变一个条件，在第二个场景中验证自己的解释。最后闭卷回答五道题，用 90 秒回应一位同事的质疑，并留下实际输出与修订后的解释。

从 [Day 2 教程](day02/tutorial.html) 开始前，请确认已按首页准备 cka-lab。Day 1 的 cka-day1 使用另一套配置。模拟卷请通过本机服务打开，在实验页交卷或倒计时结束后查看自评与复盘。重置计时保留笔记和评分，集群中的资源也会保留。

## 实验范围

本课程以 Kubernetes 1.37 为练习基线。常规实验使用独立 kind 集群 cka-lab。第 15–18、21、26、31、32 天使用两台可回滚的专用虚拟机。不要在工作环境、共享集群或生产机器执行。课程中的命令需要逐段阅读，先确认目标与前提。所有题目均为原创练习，模拟成绩不能直接换算为正式考试成绩。

参考 [CNCF 考纲](https://github.com/cncf/curriculum/blob/master/CKA_Curriculum.pdf)、[官方 FAQ](https://docs.linuxfoundation.org/tc-docs/certification/faq-cka-ckad-cks)、[考试允许的资料](https://docs.linuxfoundation.org/tc-docs/certification/certification-resources-allowed)。考前请重新核对版本、监考要求和资料范围。

## 编辑与测试

在 `src/cka_course/` 修改教学素材，用 Python 3.8 或更高版本执行 `python3 src/cka_course/build.py` 重建页面。单独重建 Day 2–42 使用 `python3 src/cka_course/build.py --rest`。安装 beautifulsoup4 和 PyYAML 后运行 `python3 tests/check.py`，另用 `node --check assets/app.js` 和 `node --check assets/exam.js` 验证前端脚本。检查范围见 [制作记录](docs/progress.md)。
