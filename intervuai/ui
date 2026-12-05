"""Theme CSS and the animated robot interviewer (browser SpeechSynthesis + countdown)."""
import json

CSS = """<style>
.stApp{background:radial-gradient(700px 420px at 12% 0,rgba(124,140,255,.20),transparent),radial-gradient(600px 420px at 92% 15%,rgba(56,224,196,.12),transparent),#070912}
h1.hero{font-size:3.2rem;line-height:1.05;letter-spacing:-.02em;margin:.2em 0}
.tag{color:#38e0c4;font-size:1.15rem;margin-bottom:1rem}
.card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:18px;backdrop-filter:blur(12px);height:100%}
.pill{display:inline-block;padding:3px 11px;border-radius:99px;background:rgba(255,122,182,.15);border:1px solid rgba(255,122,182,.4);font-size:.82rem;margin:2px 4px 2px 0}
.verdict{display:inline-block;padding:6px 16px;border-radius:99px;background:rgba(56,224,196,.15);border:1px solid #38e0c4;color:#38e0c4;font-weight:700}
div.stButton>button[kind=primary]{background:linear-gradient(135deg,#6572ff,#2fc7b0);border:0;border-radius:12px}
</style>"""


def inject_css():
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)


def pills(items) -> str:
    return "".join(f"<span class='pill'>{i}</span>" for i in items)


TEMPLATE = """<style>
body{margin:0;background:transparent;color:#eef1fb;font-family:system-ui,sans-serif;text-align:center}
.av{position:relative;width:210px;height:210px;margin:6px auto 0;display:grid;place-items:center}
.halo{position:absolute;inset:0;border-radius:50%;background:conic-gradient(#7c8cff,#38e0c4,#ff7ab6,#7c8cff);filter:blur(22px);opacity:.35;animation:spin 8s linear infinite}
.speaking .halo{opacity:.85;animation-duration:2.5s}.listening .halo{opacity:.6}
@keyframes spin{to{transform:rotate(360deg)}}
.face{position:relative;width:150px;height:128px;border-radius:34px;background:linear-gradient(160deg,#2b3360,#10142b);border:2px solid rgba(124,140,255,.55);display:grid;place-items:center;animation:br 4s ease-in-out infinite}
@keyframes br{50%{transform:scale(1.035)}}
.face:before{content:"";position:absolute;top:22px;left:14px;right:14px;height:50px;border-radius:25px;background:#04060d}
.face:after{content:"";position:absolute;top:-26px;left:calc(50% - 6px);width:12px;height:12px;border-radius:50%;background:#ff7ab6;box-shadow:0 0 12px #ff7ab6,0 14px 0 -4px #7c8cff}
.eyes{position:relative;z-index:1;display:flex;gap:30px;margin-top:-34px}
.thinking .eyes{animation:look 1.8s infinite}@keyframes look{50%{transform:translateX(8px)}}
.eye{width:26px;height:15px;border-radius:8px;background:#38e0c4;box-shadow:0 0 14px #38e0c4;animation:bl 5s infinite}
@keyframes bl{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.08)}}
.mouth{position:absolute;bottom:18px;display:flex;gap:4px;align-items:center;height:28px;z-index:1}
.mouth b{width:6px;height:4px;border-radius:3px;background:#38e0c4}
.speaking .mouth b{animation:w .5s ease-in-out infinite alternate}
.mouth b:nth-child(2n){animation-delay:.12s}.mouth b:nth-child(3n){animation-delay:.25s}
@keyframes w{to{height:24px}}
.timer{display:inline-block;margin:12px 0 4px;padding:4px 16px;border:1px solid rgba(255,255,255,.18);border-radius:99px;font:700 22px ui-monospace,monospace}
.q{color:#aab2cf;font-size:14px;padding:0 10px;min-height:36px}
button{background:#1b2040;color:#eef1fb;border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:6px 12px;cursor:pointer;margin-top:6px}
</style>
<div class="av listening" id="av"><div class="halo"></div><div class="face"><div class="eyes"><div class="eye"></div><div class="eye"></div></div><div class="mouth"><b></b><b></b><b></b><b></b><b></b></div></div></div>
<div class="timer" id="t" style="display:none"></div><div class="q" id="cap"></div><button id="re" style="display:none">&#128266; Replay question</button>
<script>
const Q=__Q__, END=__END__, SPEAK=__SPEAK__, av=document.getElementById('av');
document.getElementById('cap').textContent=Q;
function speak(){if(!('speechSynthesis' in window)||!Q)return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(Q);u.rate=.97;
 u.onstart=()=>av.className='av speaking';u.onend=u.onerror=()=>av.className='av listening';speechSynthesis.speak(u)}
if(Q){const b=document.getElementById('re');b.style.display='inline-block';b.onclick=speak;if(SPEAK)setTimeout(speak,350)}
if(END){const t=document.getElementById('t');t.style.display='inline-block';
 const tick=()=>{const s=Math.max(0,Math.round((END-Date.now())/1000));t.textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
  if(s<=60)t.style.color='#ff7ab6';if(s===0)t.textContent="Time's up";};tick();setInterval(tick,1000)}
</script>"""


def robot_html(question: str, end_ts: float = 0, speak: bool = True) -> str:
    q = json.dumps(question).replace("</", "<\\/")
    return (TEMPLATE.replace("__Q__", q).replace("__END__", str(int(end_ts * 1000))).replace("__SPEAK__", "true" if speak else "false"))
