"""从逐日教学素材生成纯静态 HTML。执行时不访问集群或网络。"""
from pathlib import Path
import re
import sys
from html import escape as e

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
WEEKS = ['架构与第一份应用','工作负载与资源调度','集群安装、权限与升级','服务网络与持久存储','故障定位与恢复','限时模拟与复盘']
HOURS = [[90,75,75,75,75,105,105],[75,75,90,90,75,75,120],[150,120,90,120,75,120,105],[90,90,90,150,120,90,150],[90,105,120,120,105,120,180],[120,90,90,90,120,120,90]]
OFFICIAL = 'https://kubernetes.io/docs/'
EXAM = 'https://docs.linuxfoundation.org/tc-docs/certification/'
MORE = [
('kind 快速开始','https://kind.sigs.k8s.io/docs/user/quick-start/'),
('Pod 生命周期',OFFICIAL+'concepts/workloads/pods/pod-lifecycle/'),
('kubectl logs',OFFICIAL+'reference/kubectl/generated/kubectl_logs/'),
('ReplicaSet',OFFICIAL+'concepts/workloads/controllers/replicaset/'),
('命名空间',OFFICIAL+'concepts/overview/working-with-objects/namespaces/'),
('Secret',OFFICIAL+'concepts/configuration/secret/'),
('Service 调试',OFFICIAL+'tasks/debug/debug-application/debug-service/'),
('滚动更新',OFFICIAL+'tutorials/kubernetes-basics/update/update-intro/'),
('DaemonSet',OFFICIAL+'concepts/workloads/controllers/daemonset/'),
('初始化容器',OFFICIAL+'concepts/workloads/pods/init-containers/'),
('资源预算',OFFICIAL+'concepts/configuration/manage-resources-containers/'),
('调度框架',OFFICIAL+'concepts/scheduling-eviction/scheduling-framework/'),
('污点规则',OFFICIAL+'concepts/scheduling-eviction/taint-and-toleration/#concepts'),
('探针原理',OFFICIAL+'concepts/configuration/liveness-readiness-startup-probes/'),
('运行时与 cgroup',OFFICIAL+'setup/production-environment/container-runtimes/'),
('Calico 安装','https://docs.tigera.io/calico/latest/getting-started/kubernetes/self-managed-onprem/onpremises'),
('join 工作流',OFFICIAL+'reference/setup-tools/kubeadm/kubeadm-join/'),
('安全排空节点',OFFICIAL+'tasks/administer-cluster/safely-drain-node/'),
('服务账号',OFFICIAL+'concepts/security/service-accounts/'),
('安装 cert-manager','https://cert-manager.io/docs/installation/helm/'),
('etcd 恢复','https://etcd.io/docs/v3.6/op-guide/recovery/'),
('网络模型',OFFICIAL+'concepts/services-networking/'),
('EndpointSlice',OFFICIAL+'concepts/services-networking/endpoint-slices/'),
('排查 DNS',OFFICIAL+'tasks/administer-cluster/dns-debugging-resolution/'),
('Gateway API 指南','https://gateway-api.sigs.k8s.io/guides/getting-started/'),
('策略实操',OFFICIAL+'tasks/administer-cluster/declare-network-policy/'),
('卷类型',OFFICIAL+'concepts/storage/volumes/'),
('动态供给',OFFICIAL+'concepts/storage/dynamic-provisioning/'),
('容器镜像',OFFICIAL+'concepts/containers/images/'),
('内存限制',OFFICIAL+'tasks/configure-pod-container/assign-memory-resource/'),
('节点心跳',OFFICIAL+'concepts/architecture/leases/'),
('静态 Pod',OFFICIAL+'tasks/configure-pod-container/static-pod/'),
('Service 端口',OFFICIAL+'concepts/services-networking/service/'),
('配置文件',OFFICIAL+'tasks/configure-pod-container/configure-pod-configmap/'),
('Metrics Server 要求','https://github.com/kubernetes-sigs/metrics-server#requirements'),
('允许查阅的资料',EXAM+'certification-resources-allowed'),
('故障排查',OFFICIAL+'tasks/debug/debug-application/'),
('RBAC 最佳实践',OFFICIAL+'concepts/security/rbac-good-practices/'),
('JSONPath',OFFICIAL+'reference/kubectl/jsonpath/'),
('官方考纲','https://github.com/cncf/curriculum/blob/master/CKA_Curriculum.pdf'),
('集群排障',OFFICIAL+'tasks/debug/debug-cluster/'),
('考试 FAQ',EXAM+'faq-cka-ckad-cks')]
VM = {15,16,17,18,21,26,31,32}
MOCK = {36,40}
raw=(SRC/'lessons.txt').read_text().strip()[1:].split('\n@')
assert len(raw)==len(MORE)==42
cases=(SRC/'cases.txt').read_text().splitlines()
assert len(cases)==42
titles=[s.split('|')[0] for s in raw]


def code(s,copy=True):
    """将文本转义为代码块，多机命令禁止整块复制。"""
    btn='<button class="copy">复制命令</button>' if copy else '请按标注分段操作'
    return f'<div class="terminal"><div class="row">BASH {btn}</div><pre>{e(s)}</pre></div>'


def note(key,label):
    return f'<label>{label}<textarea aria-label="{label}" data-save="{key}" placeholder="先合上资料，用自己的话写下来…"></textarea></label>'


def page(path,title,body,n=0):
    """给首页和每天的两页添加相对导航和本地资源。"""
    up='../' if n else ''
    extra=f'<a href="tutorial.html">教程</a><a href="lab.html">实验</a>' if n else ''
    nav=f'<nav><a href="{up}index.html">◈ CKA / 42</a><div class="row">{extra}<a href="{up}index.html#setup">环境准备</a></div></nav>'
    prev=f'<a href="../day{n-1:02}/tutorial.html">← 前一天</a>' if n>1 else ''
    nxt=f'<a href="../day{n+1:02}/tutorial.html">下一天 →</a>' if 0<n<42 else ''
    export='<button id="export" class="ghost">导出本页笔记</button>' if n else ''
    extra_head = '<link rel="stylesheet" href="day01.css">' if n == 1 else ''
    path.parent.mkdir(exist_ok=True)
    path.write_text(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · CKA 42</title><link rel="stylesheet" href="{up}assets/style.css"><script defer src="{up}assets/app.js"></script>{extra_head}</head>
<body data-day="{n}" data-part="{path.stem}">{nav}<main class="{'lesson' if n else 'home'}">{body}<p id="notice" class="tip"></p></main><footer>{prev}<a href="{up}index.html">课程总览</a>{export}{nxt}</footer></body></html>''')


def exam(n):
    """从试题与评分要点分离生成题面和折叠的自评卡。"""
    sheets=(SRC/'mocks.txt').read_text().strip()[2:].split('\nB\n')
    tasks,answers='',''
    for i,line in enumerate(sheets[n==40].splitlines(),1):
        pts,q,a=line.split('|')
        tasks+=f'<li><b>{pts} 分</b> · {e(q)}</li>'
        answers+=f'<label class="score">第 {i} 题 <input type="number" min="0" max="{pts}" data-save="score{i}"> / {pts}　{e(a)}</label>'
    prep=code("""k create deployment store --image=nginx:cka-bad
k expose deployment store --port=9000 --target-port=9999
k get deploy/store svc/store -o custom-columns=NAME:.metadata.name,UID:.metadata.uid > before.txt""") if n==40 else ''
    return f'''{prep}<div class="bar timer"><b id="clock">120:00</b><button id="start">开始计时</button><button class="ghost" id="stop">重置</button></div><section><h2>原创模拟卷 · 100 分</h2><ol>{tasks}</ol></section><details><summary>交卷后展开 · 逐题自评</summary>{answers}<b id="total"></b></details>'''


def setup(n):
    if n in VM:
        return '<div class="note">仅限第 15 天的一次性虚拟机。核对 hostname、上下文和快照。不同主机的命令分段执行。禁止在宿主机、共享或生产环境操作。</div>'
    init=f'''export PATH="$HOME/.cka42/bin:$PATH"
export KUBECONFIG="$HOME/.cka42/config"
kubectl --context kind-cka-lab get nodes
kubectl --context kind-cka-lab create namespace d{n:02} --dry-run=client -o yaml | kubectl --context kind-cka-lab apply -f -
k(){{ kubectl --context kind-cka-lab -n d{n:02} "$@"; }}
mkdir -p "$HOME/.cka42/day{n:02}"
cd "$HOME/.cka42/day{n:02}"
k get pods'''
    return '<details open><summary>先进入今日独立实验空间</summary><p>首次使用请先按 <a href="../index.html#setup">环境准备</a> 创建 cka-lab。每次新开 Bash 先运行以下命令。k 是限定上下文和命名空间的函数。若已有同名资源，先检查再决定是否重做。</p>'+code(init)+'</details>'


def first_day(part):
    """读取第一天的长篇 HTML，复用已有的命令复制与笔记组件。"""
    html = (SRC / 'day01' / (part + '.html')).read_text()
    # 为字符图中的汉字预留两个等宽字符，避免系统字体回退导致边框错位。
    def align_diagram(match):
        diagram = match[0]
        if '│' not in diagram:
            return diagram
        return re.sub(r'[一-鿿]', r'<span class="han">\g<0></span>', diagram)
    if part == 'tutorial':
        html = re.sub(r'<samp class="sample">.*?</samp>', align_diagram, html, flags=re.S)
    html = re.sub(r'<bash>\n(.*?)\n</bash>', lambda m: code(m[1]), html, flags=re.S)
    return re.sub(r'<note key="(.*?)">(.*?)</note>', lambda m: note(m[1], m[2]), html)


def daily(n,s):
    """解析一天教学材料，生成解释、实操、反思三个阶段。"""
    head,idea,analogy,task,rest=s.split('\n',4)
    title,ref,question=head.split('|')
    cmds,end=rest.split('\n=')
    check,q1,a1,project,q2,a2=end.split('|')
    case,story,q3,a3=cases[n-1].split('|')
    w=(n-1)//7
    env='虚拟机' if n in VM else 'kind'
    meta=f'DAY {n:02}　/　WEEK {w+1}　·　{HOURS[w][(n-1)%7]} 分钟　·　{env}'
    hero=f'<div class="hero"><div class="tag">{meta}</div><h1>{title}</h1><p>{question}</p></div>'
    read,url=MORE[n-1]
    recall=f'<p>间隔回忆 · 不翻笔记，先讲清<a href="../day{n-7:02}/tutorial.html">第 {n-7} 天「{titles[n-8]}」</a>的一个关键机制。</p>' if n>7 else ''
    flow=''
    if n==1:
        flow='<div class="flow">'+' → '.join(f'<b>{a}</b>' for a in ['kubectl','API Server ↔ etcd','控制器','调度器','kubelet','containerd'])+'</div><p>箭头表示先后关系。API Server 是共享入口。kube-proxy 负责 Service 转发规则，CoreDNS 做名字解析，CNI 插件负责 Pod 网络。单节点同时承担控制和运行职责。</p>'
    tutorial=hero+f'''<div class="bar"><b>今天要交付的作品</b><a href="lab.html">进入实验 →</a></div><p>{project}</p>
<section><h2>01　先讲给一个新手听</h2>{recall}<p>{question} 用不超过三句话预测结果。先指出谁在做决定，再指出在哪里能看到证据。</p>{note('predict','我的第一版解释')}</section>
<section><h2>02　拆开机制</h2><p>{idea}</p>{flow}<div class="call">{analogy}</div><h3>用一个反例检验解释</h3><p>{q1}</p><details><summary>我已回答，核对推理</summary>{a1}</details></section>
<section><small>案例推演</small><h3>{case}</h3><p>{story}</p><p><b>{q3}</b></p><details><summary>展开推演结果</summary>{a3}</details></section>
<section><h2>03　找出解释里的空白</h2><p>{task}</p>{note('gap','哪一步还讲不清？我准备用什么现象验证？')}<p><a class="btn" href="lab.html">动手验证 →</a></p></section>
<section><h2>04　带着问题阅读</h2><p>先查 <a href="{OFFICIAL+ref}">Kubernetes 官方主题文档</a>，再读 <a href="{url}">{read}</a>。只摘录能改变你第一版解释的条件。</p><p>{q2}</p><details><summary>查看提示</summary>{a2}</details></section>'''
    content=hero+f'<h2>实验任务</h2><p>{task}</p>'+setup(n)
    if n in MOCK:
        content+=exam(n)
    if n in (20,25):
        content+='<p class="note">这项实验会安装集群级扩展。只在专用 kind 中执行，保留到整套课程结束。首次使用先在环境准备中安装 Helm。</p>'
    if '# 修复' in cmds:
        before,fix=cmds.split('# 修复')
        content+=code(before.strip(),n not in VM and 'Ctrl+C' not in before)+note('hypothesis','故障假设与第一条证据')+'<details><summary>完成诊断后查看修复步骤</summary>'+code(fix.strip(),n not in VM)+'</details>'
    elif n in MOCK or n%7==0 and n!=42:
        content+='<details><summary>独立完成后查看参考操作</summary>'+code(cmds,n not in VM)+'</details>'
    else:
        content+=code(cmds,n not in VM)
    content+=f'''<section><h2>验收与项目</h2><div class="call">{check}</div><p>{project}</p>{note('evidence','记录实际结果、证据和偏差（不要粘贴任何凭据）')}</section>
<section><h2>闭卷小测</h2><p>先口头作答，再展开核对。</p><details><summary>01　{q1}</summary>{a1}</details><details><summary>02　{q2}</summary>{a2}</details><details><summary>03　{q3}</summary>{a3}</details>{note('mistake','我曾经以为… 现在根据… 修正为…')}</section>
<section><h2>费曼复述 · 90 秒</h2><p>{question} 假设听众从没用过 Kubernetes。用一个例子、一条观察和一个例外回答。讲不清的词，回到<a href="tutorial.html">教程</a>查证，再讲一次。</p>{note('teach','第二版解释与明天的回忆问题')}<p><label><input type="checkbox" data-save="done"> 我能独立完成实验、展示证据并解释原因</label></p></section>'''
    folder=ROOT/f'day{n:02}'
    if n == 1:
        tutorial, content = first_day('tutorial'), first_day('lab')
        title = 'Kubernetes 整体架构与本地环境搭建'
    page(folder/'tutorial.html',title,tutorial,n)
    page(folder/'lab.html','实验 · '+title,content,n)
    return f'<a class="card" data-n="{n}" href="day{n:02}/tutorial.html"><small>DAY {n:02} · {env} · {HOURS[w][(n-1)%7]} min</small><h3>{title}</h3><p>{question}</p><span>开始学习 →</span></a>'


# 单独审阅第一天时不写入目录页和后续课程。
if sys.argv[1:] == ['--day01']:
    daily(1, raw[0])
    sys.exit(0)

cards=[daily(i,s) for i,s in enumerate(raw,1)]
home='''<div class="hero"><div class="tag">CERTIFIED KUBERNETES ADMINISTRATOR　/　01 — 42</div><h1>把 Kubernetes 讲明白</h1><p>六周实操课　·　先预测，亲手验证，找出误解，再教给别人。</p><a id="resume" class="btn" href="day01/tutorial.html">继续学习 →</a>　<a href="#setup">准备实验环境</a></div>
<div class="bar"><b>学习进度　<span id="num">0 / 42</span></b><progress id="progress" value="0" max="42"></progress><a href="day36/lab.html">模拟 A</a><a href="day40/lab.html">模拟 B</a></div>'''
home+=(SRC/'setup.html').read_text()
home+='<div class="pill">'+''.join(f'<a href="#week{i}">第 {i} 周</a>' for i in range(1,7))+'</div><input id="search" placeholder="搜索主题、天数或问题，例如 Pod、DAY 25" aria-label="搜索课程"><p id="empty" hidden>没有匹配的课程，试试更短的关键词。</p>'
for i,week in enumerate(WEEKS):
    home+=f'<div class="week" id="week{i+1}"><h2><small>WEEK 0{i+1}　</small>{week}</h2><div class="grid">'+''.join(cards[i*7:i*7+7])+'</div></div>'
page(ROOT/'index.html','六周学习地图',home)
