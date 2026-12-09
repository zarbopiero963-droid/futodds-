"""Owner-only, static historical consultation, NOT a sealed blind test.
Only the projected pilot goes into the generated artifact, never into Git.
"""
import argparse
import html
import json
from pathlib import Path
import re
import sys

def checked_inline(code):
    if "</script" in code.lower():
        raise ValueError("unexpected raw script closing tag")
    return code

def build(source, private_payload):
    html_text=(source/"replay.html").read_text()
    css=(source/"replay.css").read_text()
    html_text=html_text.replace('<meta charset="utf-8">','''<meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">''',1)
    if 'viewport-fit=cover' not in html_text:
        html_text=html_text.replace('initial-scale=1','initial-scale=1, viewport-fit=cover',1)
    html_text=html_text.replace('Senza anticipazioni','Analisi storica',1)
    html_text=html_text.replace('<p id="replay-message"', '''<p class="pilot-note">Pilota su una partita reale. Questa è una consultazione storica: puoi saltare a qualunque istante registrato. Non è un collaudo cieco né un feed in diretta. Le quote sono osservate, non eseguibili.</p>
    <p id="replay-message"''',1)
    style='''
.pilot-note{padding:.8rem 1rem; background:#1b2635;border-radius:.65rem;line-height:1.55;font-size:1rem}
@media(max-width:600px){.paper-fields{grid-template-columns:repeat(2,minmax(0,1fr));}.paper-fields label{font-size:1rem;}.controls .button,.paper select,.paper input{min-height:44px}}
'''
    html_text,n=re.subn(r'<link rel="stylesheet" href="/replay.css">',lambda _: '<style>'+css+style+'</style>',html_text)
    if n!=1: raise ValueError("unexpected stylesheet link")
    assistant=(source/"replay_assistant.mjs").read_text()
    assistant=re.sub(r'^export ', '',assistant,flags=re.M)
    replay=(source/"replay.mjs").read_text()
    replay,n=re.subn(r'^import \{mountAssistant\} from "\./replay_assistant.mjs";', '',replay,count=1,flags=re.M)
    if n!=1: raise ValueError("unexpected assistant import")
    replay=re.sub(r'^export ', '',replay,flags=re.M)
    payload=json.dumps(private_payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace("<","\\u003c")
    original='  const route=getRoute(location.search);'
    assert replay.count(original)==1
    replay=replay.replace(original,'''  const route={match:"historical-qa",mode:"full",archiveDate:"",archiveId:null};
  const archive=JSON.parse(document.getElementById("pilot-frames").textContent);
  const localArchiveToken="historical-read-only-pilot";
  async function noRemoteAssessment(){return new Response(null,{status:404});}
  function archiveResponse(action,target,prior) {
    const pos=action==="start"?0:action==="next"?prior+1:action==="prev"?prior-1:target;
    if(!Number.isInteger(pos)||pos<0||pos>=archive.frames.length)throw positionError();
    return {status:"OK",session:localArchiveToken,fixture:archive.fixture,frame:archive.frames[pos],
        navigation:{can_prev:pos>0,can_next:pos<archive.frames.length-1,max_position:archive.frames.length-1,
            retrospective:pos<prior}};
  }''',1)
    before='playing:()=>ui.playing});'
    assert replay.count(before)==1
    replay=replay.replace(before,'playing:()=>ui.playing,fetchAssessment:noRemoteAssessment});',1)
    original='''      const args=frameQuery(route,action,target,ui.token,ui.high);
      const res=await fetch("/api/replay/frame?"+args,{cache:"no-store",credentials:"same-origin",headers:{Accept:"application/json"}});
      if(!res.ok)throw positionError();
      const f=visibleFrame(await res.json(),route.mode,action,prior,ui.token,target);'''
    assert replay.count(original)==1
    replay=replay.replace(original,'''      const f=visibleFrame(archiveResponse(action,target,prior),route.mode,action,prior,ui.token,target);''',1)
    replay=replay.replace('$("blind-badge").textContent="Vista completa"','$("blind-badge").textContent="Analisi storica"')
    code="const mountAssistant=(()=>{\n"+assistant+"\nreturn mountAssistant;})();\n"+replay
    html_text,n=re.subn(r'<script type="module" src="/replay.mjs"></script>',lambda _:(
        '<script id="pilot-frames" type="application/json">'+payload+'</script><script type="module">'+checked_inline(code)+'</script>'),html_text)
    if n!=1: raise ValueError("unexpected script link")
    return html_text

if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    for name in ("web","gateway","frames","fixture","output"):
        arg.add_argument('--'+name,type=Path,required=True)
    arg.add_argument('--sha256',required=True)
    cfg=arg.parse_args()
    sys.path.insert(0,str(cfg.gateway))
    from replay_gateway import ReplayGateway
    gateway=ReplayGateway(cfg.frames,cfg.sha256,json.loads(cfg.fixture.read_text()))
    # Gateway validates order and strips internal source identifiers/raw data.
    pilot={"fixture":gateway.fixture,"frames":gateway.frames}
    with cfg.output.open('x') as out:
        out.write(build(cfg.web,pilot))
    print(json.dumps({"projected_archived_snapshots":len(gateway.frames),"bytes":cfg.output.stat().st_size,"blind":False,"remote_requests":False}))
