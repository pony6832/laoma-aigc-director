"""Validate shared Claude/Codex skill without removing Claude runtime settings."""
import argparse, re, tempfile, subprocess, sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('skill',type=Path);p.add_argument('--validator',type=Path,required=True);a=p.parse_args()
    text=(a.skill/'SKILL.md').read_text(encoding='utf8')
    match=re.match(r'---\n(.*?)\n---',text,re.S)
    if not match:raise SystemExit('Invalid frontmatter')
    models=re.findall(r'^model:\s*(.*?)\s*$',match[1],re.M)
    if len(models)>1 or (models and models[0] not in {'opus','sonnet','haiku','inherit'}):raise SystemExit('Unsupported Claude model setting')
    # Validate the Codex projection only; original shared skill is never changed.
    projected=re.sub(r'^model:.*\n','',text,count=1,flags=re.M)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/'SKILL.md').write_text(projected,encoding='utf8')
        code=subprocess.call([sys.executable,'-X','utf8',str(a.validator),tmp])
    if code:raise SystemExit(code)
    print('SHARED_SKILL_VALID: Claude model='+str(models)+'; Codex projection passed official validator; source preserved')
if __name__=='__main__':main()
