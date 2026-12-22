// 只在浏览器演示一个固定模板的两副本应用，不连接真实的 API。
(() => {
  const box = document.querySelector('.sim');
  if (!box) return;
  const get = id => box.querySelector('#'+id);
  const steps = [
    [2, ['A','B'], '两个副本都已就绪。任选一个动作，先预测最终还会有几个 Pod。'],
    [2, ['B'], '删除改变实际数量。A 已退出，ReplicaSet 的目标仍是 2。此处暂停，让你观察差额。'],
    [2, ['B','C'], 'ReplicaSet 控制器创建了全新对象 C。它已有 UID，还没有绑定节点。'],
    [2, ['B','C'], '调度器为 C 选定节点并提交绑定。只有节点上的 kubelet 才会安排容器启动。'],
    [2, ['B','C'], 'kubelet 通过运行时启动容器并报告就绪。B 保留，C 是新身份，A 没有复活。'],
    [1, ['A','B'], '缩容改变期望值。Deployment 控制器将目标传给当前 ReplicaSet。两个活跃副本比目标多一个。'],
    [1, ['B'], '控制器删除一个副本，目标与实际都为 1，不会补回。本例保留 B，真实选择可能不同。']
  ];
  // 根据当前步骤同步显示目标数、活跃对象和就绪情况。
  function show(i) {
    const [target,pods,text]=steps[i];
    const pending = i===2 || i===3;
    get('counts').textContent='期望 '+target+'　活跃 '+pods.length+'　就绪 '+(pods.length-Number(pending));
    get('pods').replaceChildren();
    for(const pod of pods){
      const el=document.createElement('span');
      const wait=pod==='C' && pending;
      el.className=wait?'pod waiting':'pod';
      el.textContent='Pod '+pod+' · '+(wait?(i===2?'等待调度':'已绑定'):'Ready');
      get('pods').append(el);
    }
    get('reason').textContent=text;
    get('remove').disabled=get('scale').disabled=i!==0;
    get('advance').disabled=![1,2,3,5].includes(i);
    get('advance').onclick=()=>show(i+1);
  }
  get('remove').onclick=()=>show(1);
  get('scale').onclick=()=>show(5);
  get('reset').onclick=()=>show(0);
  show(0);
})();
