import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
scripts=[m for m in re.finditer(r'<script([^>]*)>([\s\S]*?)</script>',s) if 'src=' not in m.group(1) and 'json' not in m.group(1) and 'plan-data' not in m.group(1)]
big=max(scripts,key=lambda m:len(m.group(2)))
open(sys.argv[2],'w',encoding='utf-8').write(big.group(2))
print(len(scripts), len(big.group(2)), big.group(1))
