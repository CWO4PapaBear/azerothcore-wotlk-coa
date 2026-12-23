from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionDummyFixPriest.cpp').read_text();reset=block(source,'void ResetMindBlast(');callback=block(source[source.index('class spell_dummyfix_priest_mind_blast_reset'):],'    void HandleDummy(')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=next(row['all_ranks'] for row in queue if row['key']=='ability:2897');r=records['965738']['fields'];assert r[71:74]==[3,6,6] and r[96:98]==[108,42] and r[117]==0 and r[118]==965739 and r[111]==14 and r[81]+1==-100+4294967296
assert records['965739']['fields'][71]==3
code=Path(__file__).with_name('harness.cpp').read_text().replace('@RESET@',reset).replace('@CALLBACK@',callback).replace('@RANKS@',','.join(str(id)+'u' for id in ranks))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native ResetMindBlast +exactdummy callback for965738initial/965739next-cast pulse: allcurrent ranks cooldowns cleared, unrelated cooldown retained, null/nonplayer boundaries; Area52 no legacy delayed aura removal, legacy1ms behavior preserved. Actual E1-100percentmana and E2->965739descriptor/bindings/CASTonecharge proc independentlychecked; spell/cooldown/event transport adapted.')
