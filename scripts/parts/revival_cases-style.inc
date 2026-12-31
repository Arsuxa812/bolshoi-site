<style>
*{box-sizing:border-box}
body{margin:0 auto;padding:24px;max-width:970px;background:#090b10;color:#f5f6fa;font:16px/1.48 'Segoe UI',sans-serif}
header,nav,.row,#choices{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
header,.row{justify-content:space-between}
header{padding-bottom:18px;border-bottom:1px solid #333645;font-size:14px}
a{color:#ffcf24;text-decoration:none}a:hover{text-decoration:underline}
h1,h2,p{margin:0}
h1{font-size:clamp(30px,5vw,46px);margin:29px 0 0;letter-spacing:-.04em}
p,small{color:#b4bacc}
button{color:inherit;background:#202433;border:1px solid #3c4254;font:600 15px 'Segoe UI',sans-serif;border-radius:12px;padding:12px 16px;cursor:pointer}
button:hover{border-color:#ffcf24}
button:focus-visible,a:focus-visible{outline:3px solid #63baff;outline-offset:3px}
button[aria-pressed=true],#choices button:first-child{background:#ffcf24;color:#13161e;border-color:#ffcf24}
nav{margin:24px 0}
main{display:grid;grid-template-columns:1.55fr 1fr;border:1px solid #303541;border-radius:20px;overflow:hidden}
section,aside{padding:24px;background:#13161e}
aside{background:#1b1f2c}
h2{font-size:20px}
#chat{display:grid;gap:12px;margin:18px 0;max-height:380px;overflow:auto;padding-right:6px;scrollbar-color:#454c62 transparent}
.bubble{padding:12px 15px;max-width:90%;background:#272c3c;border-radius:16px 16px 16px 3px;justify-self:start}
.mine{background:#183b58;border-radius:16px 16px 3px 16px;justify-self:end}
.bubble b{display:block;color:#9ad5ff;font-size:13px;margin-bottom:4px}
#status{margin:18px 0 8px;font-size:22px;font-weight:650;color:#ffcf24}
#details{margin-top:22px;padding-top:18px;border-top:1px solid #40465b;color:#f0f3ff}
#reset{padding:8px 12px;font-size:14px}
footer{padding-top:18px;font-size:14px;color:#b4bacc}
@media(max-width:720px){body{padding:15px}main{grid-template-columns:1fr}section,aside{padding:16px}nav{gap:7px}nav button{font-size:14px;padding:10px}#chat{max-height:295px}.bubble{max-width:96%}#status{margin-top:6px}}
</style>
