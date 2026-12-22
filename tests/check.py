"""离线验证页面结构、实验脚本、清单和模拟卷。依赖 beautifulsoup4、PyYAML。"""
from pathlib import Path
import subprocess, re, json, yaml
from bs4 import BeautifulSoup

root = Path(__file__).resolve().parents[1]
pages = [root/'index.html'] + sorted(root.glob('day*/*.html'))
assert len(pages)==85
links=set()
for p in pages:
    soup=BeautifulSoup(p.read_text(),'html.parser')
    assert soup.title and soup.h1 and soup.find('main'),p
    # 页内跳转和交互控件不能使用相同的 ID。
    ids=[el['id'] for el in soup.select('[id]')]
    assert len(ids)==len(set(ids)),p
    assert not soup.select('bash,note'),p
    for a in soup.select('[href],[src]'):
        href=a.get('href') or a.get('src')
        if href.startswith('https://'):
            links.add(href)
        elif not href.startswith('http:'):
            target,_,anchor=href.partition('#')
            assert not target or (p.parent/target).is_file(),(p,href)
            if anchor and not target:
                assert soup.find(id=anchor),(p,href)
            if anchor and target:
                dest=BeautifulSoup((p.parent/target).read_text(),'html.parser')
                assert dest.find(id=anchor),(p,href)
    # 两个入口都要保留同一组实验、五道问答与口头答辩。
    if p!=root/'index.html' and p.parent.name!='day01':
        assert soup.select_one('#workshop') and soup.select_one('#oral'),p
        assert [q.text[:2] for q in soup.select('summary') if re.match(r'^Q[0-9]',q.text)]==['Q1','Q2','Q3','Q4','Q5'],p
        if p.parent.name in ('day36','day40'):
            assert soup.select_one('.post-exam #oral') and soup.select_one('.post-exam #workshop'),p
        if p.name=='tutorial.html':
            assert all(soup.find(id=f'part{i}') for i in range(1,9)),p
    if p.name=='lab.html':
        assert soup.select_one('[data-save=done]') and len(soup.select('textarea'))>=3
    if soup.select_one('#clock'):
        assert sum(int(x['max']) for x in soup.select('input[type=number]'))==100
    for pre in soup.select('pre'):
        # 只解析命令，不执行任何集群操作。
        s=pre.get_text()
        subprocess.run(['bash','-n'],input=s,text=True,check=True)
        for block in re.findall(r"<<'YAML'\n(.*?)\nYAML",s,re.S):
            for obj in yaml.safe_load_all(block):
                assert obj['kind'] and obj['metadata']['name'],p
        for data in re.findall(r"'(\{.*?\}|\[\{.*?\}\])'",s):
            if data.startswith(('{"','[{')):
                json.loads(data)
print('OK',len(pages),'pages',len(links),'external links')
