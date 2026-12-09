import re,sys
from pathlib import Path
src,web,adapter,output=map(Path,sys.argv[1:])
h=(src/"admin.html").read_text()
h=h.replace('<head>', '''<head><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'">''',1)
h=h.replace('<link rel="stylesheet" href="/admin.css">','<style>'+(src/"admin.css").read_text()+'</style>',1)
helper=re.sub(r'^export ', '',(web/'ui.mjs').read_text(),flags=re.M)
body=adapter.read_text().removesuffix('const fetch=__archive;\n')+'\n'+helper+'\n'+(src/'admin.mjs').read_text()
assert '</script' not in body.lower() and 'const fetch=__archive' not in body
h=h.replace('<script type="module" src="/admin.mjs"></script>','<script type="module">'+body+'</script>',1)
with output.open('x') as out:out.write(h)
