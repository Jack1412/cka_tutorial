// 模考页与同一天的教程共享交卷状态，计时器仅在实验页显示。
(() => {
  const key = id + '/submitted';
  const end = id + '/end';
  const submit = document.querySelector('#submit-exam');
  const info = document.querySelector('#exam-info');
  let localDone = false;
  function updateExam() {
    const finished = localDone || !!read(key) || (+read(end)>0 && Date.now()>=+read(end));
    all('.post-exam').forEach(el=>el.hidden=!finished);
    if (submit) {
      submit.hidden=finished;
      $('#start').hidden=finished;
      $('#clock').hidden=finished;
    }
    if (info) info.textContent = finished ? '已交卷 · 现在可以查看分项评分与参考操作。' : '解题步骤在实验页交卷或计时结束后开放。';
  }
  if(submit) {
    submit.onclick=()=>{
      if (!confirm('结束独立答题，打开自评表和参考操作？')) return;
      write(key,Date.now());
      localDone=true;
      updateExam();
    };
    $('#stop').onclick=()=>{
      if(!confirm('重新开始计时并收起答案？保留已有评分和笔记，不会清理集群。')) return;
      write(key,'');write(end,'');localDone=false;
      all('.post-exam details').forEach(el=>el.open=false);
      updateExam();
    };
  }
  window.addEventListener('storage',updateExam);
  updateExam();
  setInterval(updateExam,1000);
})();
