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
    if n>1:
        extra_head='<link rel="stylesheet" href="../assets/course.css">'
    if n in MOCK:
        extra_head+='<script defer src="../assets/exam.js"></script>'
    path.parent.mkdir(exist_ok=True)
    path.write_text(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · CKA 42</title><link rel="stylesheet" href="{up}assets/style.css"><script defer src="{up}assets/app.js"></script>{extra_head}</head>
<body data-day="{n}" data-part="{path.stem}">{nav}<main class="{'lesson' if n else 'home'}">{body}<p id="notice" class="tip"></p></main><footer>{prev}<a href="{up}index.html">课程总览</a>{export}{nxt}</footer></body></html>''')


# 每天一份现场对照实验，同时供理论页和实验手册使用。
workshops = {}
for block in (SRC/'workshops.txt').read_text().strip()[1:].split('\n@'):
    n, payload = block.split(' ',1)
    assert int(n) not in workshops
    workshops[int(n)] = payload


def workshop(n):
    """解析独立对照实验，额外操作与结论在读者作出预测后展开。"""
    head, body = workshops[n].split('\n$',1)
    title, intro = head.split('\n',1)
    commands, body = body.split('\n=',1)
    output, body = body.split('\n',1)
    rows, body = body.split('\n!',1)
    question, body = body.split('\n>',1)
    followup, explanation = body.split('\n~',1)
    data = [row.split('|',1) for row in rows.splitlines()]
    assert len(data)==4 and all(len(row)==2 for row in data), n
    terminal = '切换到 cka-w1 工作节点，核对主机名后再做下一步。' if n in (17,31) else ''
    return f"""<h3>{e(title)}</h3>{paragraph(intro)}
{code(commands, n not in VM)}<small>结果示例</small>{sample(output)}
<h4>逐项解读</h4>{table(['观察项','为什么要看它'],data)}
<p><strong>先猜结果　</strong>{e(question)}</p>
<details><summary>展开验证操作和解释</summary><p>{terminal}</p>{code(followup,n not in VM)}{paragraph(explanation)}</details>"""


def post_exam(text):
    """教师参考材料只在交卷后显示，页面存储不可用时保留手动展开方式。"""
    return f'<div class="post-exam">{text}</div>'


def exam(n):
    """从试题与评分要点分离生成题面和折叠的自评卡。"""
    sheets=(SRC/'mocks.txt').read_text().strip()[2:].split('\nB\n')
    tasks,answers='',''
    for i,line in enumerate(sheets[n==40].splitlines(),1):
        pts,q,a=line.split('|')
        tasks+=f'<li><b>{pts} 分</b> · {e(q)}</li>'
        answers+=f'<label class="score">第 {i} 题 <input type="number" min="0" max="{pts}" data-save="score{i}"> / {pts}　{e(a)}</label>'
    prep='<p class="note">仅在空的 d40 和新工作目录中初始化一次。重置计时不会重置资源，重复初始化会覆盖 before.txt。</p>'+code("""k create deployment store --image=nginx:cka-bad
k expose deployment store --port=9000 --target-port=9999
k get deploy/store svc/store -o custom-columns=NAME:.metadata.name,UID:.metadata.uid > before.txt""") if n==40 else ''
    return f'''{prep}<div class="bar timer"><b id="clock">120:00</b><button id="start">开始计时</button><button id="submit-exam">交卷</button><button class="ghost" id="stop">重置</button></div><section><h2>原创模拟卷 · 100 分</h2><ol>{tasks}</ol></section><p id="exam-info"></p><div class="post-exam"><details><summary>交卷后展开 · 逐题自评</summary>{answers}<b id="total"></b></details></div>'''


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
    return '<details open><summary>先进入今日独立实验空间</summary><p>首次使用请先按 <a href="../index.html#setup">环境准备</a> 创建 cka-lab。每次新开 Bash 先运行以下命令。若已设置 k 别名，先在本次终端单独执行 <code>unalias k</code>，再定义下方函数。k 是限定上下文和命名空间的函数。若已有同名资源，先检查再决定是否重做。</p>'+code(init)+'</details>'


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


def table(headers, rows):
    """把标题和逐行资料渲染为便于比较的表格。"""
    return '<table><thead><tr>'+''.join(f'<th>{e(x)}</th>' for x in headers)+'</tr></thead><tbody>'+''.join(
        '<tr>'+''.join(f'<td>{e(x)}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'


def sample(text):
    return '<samp class="sample">'+e(text.replace('⏎','\n'))+'</samp>'


def paragraph(text):
    # 只在完整的中文句号处分段，保留命令行路径。
    return ''.join(f'<p>{e(part)}</p>' for part in re.split(r'(?<=。)',text) if part)


def quiz(items):
    return ''.join(f'<details><summary>Q{i}　{e(q)}</summary><p>{e(a)}</p></details>'
                   for i,(q,a) in enumerate(items,1))


def read_chapter(text,commands):
    """解析手写章节。按命令行号切分，每一组对应一个独立观察点。"""
    intro,path,*rest=text.splitlines()
    sections=[line.split('|',1) for line in rest[:3]]
    sketch=rest[3].replace(';','⏎')
    fields=[line.split('|') for line in rest[4:] if line[0] not in ':+?']
    boundaries=[line[1:].split('|') for line in rest if line.startswith(':')]
    extra,=[line[1:].split('|') for line in rest if line.startswith('+')]
    questions=[line[1:].split('|',1) for line in rest if line.startswith('?')]
    assert len(questions)==2 and len(fields)>=3 and len(boundaries)>=3
    formatted=[]
    lines=commands.splitlines()
    starts=[int(item[0])-1 for item in boundaries]+[len(lines)]
    assert starts[0]==0 and all(a<b for a,b in zip(starts,starts[1:]))
    for i,(_,title,why,out,err) in enumerate(boundaries):
        block='\n'.join(lines[starts[i]:starts[i+1]]).replace('# 修复\n','').strip()
        formatted.append((title,why,block,out,err))
    name,question,*body,result=extra
    return intro,path,sections,sketch,fields,formatted,(name,question,'|'.join(body).replace('⏎','\n'),result),questions


def stages(steps,vm,compact=False):
    """输出分步操作与示例。教程给出完整演示，实验手册增加逐步排障。"""
    body=''
    for i,(name,why,cmds,out,err) in enumerate(steps,1):
        body+=f'<h3 id="step{i}">实验{NUM[i]}　{e(name)}</h3><p>{e(why)}</p>'
        body+=code(cmds,not vm)+f'<small>预期现象示例</small>'+sample(out)
        if not compact:
            body+=f'<p><b class="caution">如果与你的结果不一致</b>　{e(err)}</p>'
    return body


NUM='〇一二三四五六七八九十'
chapters={}
for entry in (SRC/'chapters.txt').read_text().strip()[1:].split('\n@'):
    number,body=entry.split('\n',1)
    assert int(number) not in chapters
    chapters[int(number)]=body

# 费曼练习由错误观点、现场、解释、复述要求、三条取证命令和收尾提醒组成。
talks={}
for entry in (SRC/'teach.txt').read_text().strip()[1:].split('\n@'):
    number,body=entry.split(' ',1)
    assert int(number) not in talks
    talks[int(number)]=body.splitlines()
assert set(talks)==set(chapters)==set(workshops)==set(range(2,43))


def oral(n):
    """按天生成口头答辩、命令速查表和收尾提示，供教程与实验复用。"""
    objection,scene,why,challenge,*commands,end=talks[n]
    refs=[line.rsplit('|',1) for line in commands]
    assert len(refs)==3 and all(len(row)==2 for row in refs),n
    discussion=f'<div id="oral"><h3>同事这样说，你怎样解释？</h3><p><b>{e(objection)}</b></p><p>{e(scene)}</p><div class="call">{e(challenge)}</div><details><summary>先讲一遍，再看参考回答</summary><p>{e(why)}</p></details></div>'
    guide='<h3>三条命令，三份证据</h3>'+table(['命令','执行后看什么'],refs)
    return discussion,guide,f'<p class="tip"><b>收尾提醒　</b>{e(end)}</p>'



def daily(n,s,write=True):
    """为每天生成可连读的正文和可独立打开的实验。保留旧笔记键。"""
    head,idea,analogy,task,rest=s.split('\n',4)
    title,ref,question=head.split('|')
    cmds,end=rest.split('\n=')
    check,q1,a1,project,q2,a2=end.split('|')
    case,story,q3,a3=cases[n-1].split('|')
    w=(n-1)//7
    minutes=HOURS[w][(n-1)%7]
    env='虚拟机' if n in VM else 'kind'
    if n==1:
        title='Kubernetes 整体架构与本地环境搭建'
    card=f'<a class="card" data-n="{n}" href="day{n:02}/tutorial.html"><small>DAY {n:02} · {env} · {minutes} min</small><h3>{title}</h3><p>{question}</p><span>开始学习 →</span></a>'
    if not write:
        return card
    folder=ROOT/f'day{n:02}'
    if n==1:
        page(folder/'tutorial.html',title,first_day('tutorial'),n)
        page(folder/'lab.html','实验 · '+title,first_day('lab'),n)
        return card
    intro,path,sections,sketch,fields,steps,extra,questions=read_chapter(chapters[n],cmds)
    label,problem,commands,result=extra
    meta=f'DAY {n:02}　/　WEEK {w+1}　·　{minutes} 分钟　·　{env}'
    hero=f'<div class="hero"><div class="tag">{meta}</div><h1>{title}</h1><p>{question}</p></div>'
    read,url=MORE[n-1]
    review=n-7 if n>7 else n-1
    recall=f'<p>合上笔记，先回忆<a href="../day{review:02}/tutorial.html">第 {review} 天</a>的一个问题。{raw[review-1].splitlines()[0].split("|")[2]}</p>'
    route='<div class="route">'+''.join(f'<div>{e(part)}</div>' for part in path.split(' → '))+'</div>'
    outline=['今天要解决什么问题','先看整体过程','逐个拆开讲','案例推演','动手实验','改变一个条件','速查与排障','课后测试']
    toc='<div class="pill">'+''.join(f'<a href="#part{i}">{i:02} {s}</a>' for i,s in enumerate(outline,1))+'</div>'
    sections_html=''.join(f'<h3>3.{i}　{e(name)}</h3>'+paragraph(t) for i,(name,t) in enumerate(sections,1))
    summary=table(['概念或字段','用来判断什么','具体怎么读'],fields)
    warning=''
    if n in (20,25,35):
        warning='<p class="note">本课安装集群级扩展，仅用于专属实验集群。先核对来源和版本，不能在共享集群执行。'+('先按首页安装 Helm。' if n!=35 else '')+'</p>'
    if n==2:
        warning='<p class="note">如果昨天使用的是原答里的 cka-day1，今天起请按照<a href="../index.html#setup">首页准备指南</a>创建 cka-lab。两个集群的配置不同。不要在另一个集群里执行以下实验。</p>'
    prep=warning+setup(n)
    tips='<p class="tip">示例用于对照，实际名称、地址、时间和版本可能不同。分块操作，含等待或预期失败的命令逐行执行。</p>'
    core=stages(steps,n in VM,True)
    detailed=stages(steps,n in VM)
    deep=workshop(n)
    if n in MOCK:
        core=f'<p><a class="btn" href="lab.html">进入 120 分钟独立模拟卷 →</a></p><p id="exam-info"></p>'
        detailed=exam(n)+post_exam('<details><summary>交卷后复盘 · 分步解法</summary>'+detailed+'</details>')
    elif n in (7,14,21,28,35,41):
        detailed='<details><summary>项目参考步骤 · 请先独立完成</summary>'+detailed+'</details>'
    elif '# 修复' in cmds:
        idx=next(i for i,step in enumerate(steps) if step[0].startswith(('修复','恢复')))
        pos=detailed.index(f'<h3 id="step{idx+1}">')
        detailed=detailed[:pos]+note('hypothesis','先记下故障假设，以及支持或推翻它的证据')+'<details><summary>展开修复与复测</summary>'+detailed[pos:]+'</details>'
        core='<details><summary>完整复现与修复过程 · 建议先去实验页独立定位</summary>'+core+'</details>'
    variation=f'<h3>{e(label)}</h3><p>{e(problem)}</p>'+code(commands,n not in VM)+f'<details><summary>先预测，再对照解释</summary><p>{e(result)}</p></details>'
    issues=table(['观察位置','参考现象','下一步'],[(name,out.replace('⏎',' / '),err) for name,why,cmd,out,err in steps])
    reading=f'<p>带着“{q2}”阅读 <a href="{OFFICIAL+ref}">Kubernetes 官方主题文档</a>，再查 <a href="{url}">{read}</a>。找出一个需要补充到自己解释里的前提。</p>'
    test=quiz([(q1,a1),(q2,a2),(q3,a3)]+questions)
    practice=f'<section><h2>加练　{e(label)}</h2><p>{e(problem)}</p><details><summary>独立尝试后查看操作与原因</summary>{code(commands,n not in VM)}<p>{e(result)}</p></details></section>'
    thorough=f'<section id="workshop"><h2>第二组实验　把原理用在另一个场景</h2>{deep}</section>'
    discussion,guide,end=oral(n)
    story_part=f"""<section id="part4"><h2>第四部分　{case}</h2>{paragraph(story)}{sample(sketch)}
<p><b>思考题　</b>{q3}</p><details><summary>讲完自己的推理，再看答案</summary>{a3}</details>
{note('gap','你在哪一步需要借助术语才能解释？换一个具体例子再讲一次。')}</section>
"""
    if n in MOCK:
        discussion,guide,end,story_part=map(post_exam,(discussion,guide,end,story_part))
        practice=post_exam(practice)
        thorough=post_exam(thorough)
        variation=post_exam(variation)
        issues=post_exam(issues)
        test=post_exam(test)
    tutorial=hero+toc+f"""
<section id="part1"><h2>第一部分　今天要解决什么问题？</h2>{paragraph(intro)}
<h3>今日学习目标</h3><p>{task}</p><div class="call">{project}</div>
{recall}{note('predict','先不要查资料。你会怎样回答开头的问题？')}</section>
<section id="part2"><h2>第二部分　先看整体过程</h2>{route}{paragraph(idea)}<div class="call">{analogy}</div></section>
<section id="part3"><h2>第三部分　逐个拆开讲</h2>{sections_html}<h3>把刚才的概念放在一起比较</h3>{summary}</section>
{story_part}
<section id="part5"><h2>第五部分　动手实验</h2><p>{task}</p>
<p><a href="lab.html">打开独立实验手册 →</a>　正文与手册使用同一组资源，选一处执行即可。手册可记录实际输出。</p>
{'' if n in MOCK else prep+tips}{core}<div class="call"><b>验收</b>　{check}</div></section>
<section id="part6"><h2>第六部分　改变一个条件</h2>{variation}</section>{thorough}
<section id="part7"><h2>第七部分　速查与排障</h2>{guide}{issues}{reading}{end}</section>
<section id="part8"><h2>第八部分　Day {n} 课后测试</h2><p>先隐藏答案，逐题讲出理由。只猜中结果的题，隔天换个条件再做一次。</p>{test}{discussion}<a class="btn" href="lab.html#finish">写下证据与最终解释 →</a></section>"""
    content=hero+f"""
<section><h2>实验任务</h2><p>{task}</p><p><strong>交付物</strong>　{project}</p><a href="tutorial.html#part3">回到教程查原理</a></section>
{prep}{tips}{note('plan','先预测。你会观察哪个对象，什么结果会推翻你的判断？')}
<section><h2>{'独立模拟考试' if n in MOCK else '开始操作'}</h2>{detailed}</section>
{practice}{thorough}<section>{guide}</section>
<section id="finish"><h2>核对结果，提交今天的作品</h2><div class="call">{check}</div><p>{project}</p>{note('evidence','记录实际输出、对象身份和偏差。不要保存令牌、私钥或凭据。')}</section>
<section><h2>闭卷测试</h2>{test}{note('mistake','我原来以为… 哪个观察让我改变了想法？')}</section>
<section><h2>费曼复述 · 90 秒</h2><p>{question}</p><p>请用今天的「{case}」给一位新人解释。从你亲眼看到的结果讲起，补上一种结果会不同的情况。回看<a href="tutorial.html#part1">最初的预测</a>，把讲不清的地方改写一遍。</p>
{discussion}{end}{note('teach','最终解释和明天要问自己的问题')}<p><label><input type="checkbox" data-save="done"> 我能独立完成任务，用证据解释结果，并回答变式题。</label></p></section>"""
    page(folder/'tutorial.html',title,tutorial,n)
    page(folder/'lab.html','实验 · '+title,content,n)
    return card


if sys.argv[1:] == ['--day01']:
    daily(1,raw[0])
    sys.exit(0)
if sys.argv[1:] == ['--rest']:
    for i in range(2,43):
        daily(i,raw[i-1])
    sys.exit(0)
cards=[daily(i,s) for i,s in enumerate(raw,1)]
home='''<div class="hero"><div class="tag">CERTIFIED KUBERNETES ADMINISTRATOR　/　01 — 42</div><h1>把 Kubernetes 讲明白</h1><p>六周实操课　·　先预测，亲手验证，找出误解，再教给别人。</p><a id="resume" class="btn" href="day01/tutorial.html">继续学习 →</a>　<a href="#setup">准备实验环境</a></div>
<div class="bar"><b>学习进度　<span id="num">0 / 42</span></b><progress id="progress" value="0" max="42"></progress><a href="day36/lab.html">模拟 A</a><a href="day40/lab.html">模拟 B</a></div>'''
home+=(SRC/'setup.html').read_text()
home+='<div class="pill">'+''.join(f'<a href="#week{i}">第 {i} 周</a>' for i in range(1,7))+'</div><input id="search" placeholder="搜索主题、天数或问题，例如 Pod、DAY 25" aria-label="搜索课程"><p id="empty" hidden>没有匹配的课程，试试更短的关键词。</p>'
for i,week in enumerate(WEEKS):
    home+=f'<div class="week" id="week{i+1}"><h2><small>WEEK 0{i+1}　</small>{week}</h2><div class="grid">'+''.join(cards[i*7:i*7+7])+'</div></div>'
page(ROOT/'index.html','六周学习地图',home)
