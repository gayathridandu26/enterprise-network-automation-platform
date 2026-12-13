from pathlib import Path

def generate(directory, count=250):
    directory.mkdir(parents=True,exist_ok=True)
    for i in range(count):
        name=f'lab-router-{i:03d}'
        lines=[f'hostname {name}','aaa new-model','ip ssh version 2','logging host 192.0.2.50','line vty 0 4',' transport input ssh']
        if i%10: lines.append('ntp server 192.0.2.60')
        (directory/f'{name}.cfg').write_text('\n'.join(lines)+'\n',encoding='utf-8')
if __name__=='__main__': generate(Path('fixtures'))
