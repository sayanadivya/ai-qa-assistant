import pathlib, html, re, json
order=['01-business-case','02-user-problems-and-solutions','03-user-personas-and-interview-guide','04-product-requirements','05-architecture','06-production-readiness','07-security-and-compliance','08-evaluation-plan','09-demo-script','10-decisions','technical-architecture','free-stack-and-deployment-plan','internal-access-plan','security-audit-2026-12-24','research-update-2026-12-24','saved-concepts-applied-2026-12-24','human-language-policy']
def inline(x):
    x=html.escape(x)
    x=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',x)
    x=re.sub(r'`([^`]+)`',r'<code>\1</code>',x)
    x=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',x)
    return x
def md2html(md):
    out=[]; inlist=False; incode=False; table=[]
    def flush_table():
        if not table: return
        out.append('<div class="twrap"><table>')
        for i,row in enumerate(table):
            tag='th' if i==0 else 'td'
            out.append('<tr>'+''.join(f'<{tag}>{inline(c)}</{tag}>' for c in row)+'</tr>')
        out.append('</table></div>'); table.clear()
    for line in md.splitlines():
        if line.startswith('```'):
            flush_table()
            out.append('</code></pre>' if incode else '<pre><code>'); incode=not incode; continue
        if incode: out.append(html.escape(line)); continue
        s=line.strip()
        if s.startswith('|') and s.endswith('|'):
            cells=[c.strip() for c in s.strip('|').split('|')]
            if all(set(c)<=set('-: ') for c in cells): continue
            table.append(cells); continue
        flush_table()
        if not s:
            if inlist: out.append('</ul>'); inlist=False
            continue
        if s.startswith('### '): out.append('<h4>'+inline(s[4:])+'</h4>')
        elif s.startswith('## '): out.append('<h3>'+inline(s[3:])+'</h3>')
        elif s.startswith('# '): out.append('<h2>'+inline(s[2:])+'</h2>')
        elif s.startswith(('- ','* ')) or re.match(r'\d+\. ',s):
            if not inlist: out.append('<ul>'); inlist=True
            out.append('<li>'+inline(re.sub(r'^(-|\*|\d+\.)\s+','',s))+'</li>')
        elif s.startswith('> '): out.append('<blockquote>'+inline(s[2:])+'</blockquote>')
        elif s in ('---','***'): out.append('<hr>')
        else: out.append('<p>'+inline(s)+'</p>')
    flush_table()
    if inlist: out.append('</ul>')
    if incode: out.append('</code></pre>')
    return '\n'.join(out)
def flow(boxes):
    parts=[]
    for b in boxes:
        cls='box gate' if b.startswith('!') else 'box db' if b.startswith('+') else 'box'
        parts.append(f'<span class="{cls}">{html.escape(b.lstrip("!+"))}</span>')
    return '<div class="flow">'+'<span class="arr">→</span>'.join(parts)+'</div>'
diagrams={
'01-business-case':('<h3>Value flow</h3>'+flow(['Requirement','Typed test cases','Coverage visible','!Human approval','Export ready'])),
'04-product-requirements':('<h3>Product flow</h3>'+flow(['Upload / paste','Generate','Review','!Approve','CSV / YAML export'])),
'05-architecture':('<h3>System architecture</h3>'+flow(['Browser app','Cloudflare Pages','/api/generate Function','Groq AI','Cases + coverage'])+
 '<h3>Component at every level</h3><div class="levels">'
 '<div><b>L1 User</b><span>Browser, upload Excel/Word/CSV/TXT, paste</span></div>'
 '<div><b>L2 Frontend</b><span>Static app on Cloudflare Pages, no framework</span></div>'
 '<div><b>L3 API</b><span>Pages Functions: /api/generate, /api/admin-docs</span></div>'
 '<div><b>L4 AI</b><span>Groq gpt-oss-20b, mock fallback</span></div>'
 '<div><b>L5 Data</b><span>Supabase Postgres + Auth + RLS (next)</span></div>'
 '<div><b>L6 Observe</b><span>PostHog counts only (next), Cloudflare logs</span></div></div>'),
'07-security-and-compliance':('<h3>Security layers</h3>'+flow(['Synthetic only','PII / injection flags','!Approval gate','Secrets in Cloudflare','Admin password'])),
'08-evaluation-plan':('<h3>Eval flow</h3>'+flow(['Golden set','Generate','Score coverage','Compare','Ship / fix'])),
'technical-architecture':('<h3>Service map</h3>'+flow(['GitHub private','Cloudflare Pages','Pages Functions','Groq','+Supabase','+PostHog'])),
'free-stack-and-deployment-plan':('<h3>Free stack</h3>'+flow(['Cloudflare $0','Groq $0','Supabase $0','PostHog $0','!No card anywhere'])),
'internal-access-plan':('<h3>Access flow</h3>'+flow(['Public demo only','!Admin password','Docs inside','Secrets server-side'])),
}
nav='<a href="#diagrams">Architecture &amp; flows</a>'; sections=''
hero='''<section class="doc" id="diagrams"><div class="tag">Start here</div><h2>Architecture, services &amp; flows</h2>
<h3>System architecture</h3>'''+flow(['User browser','Cloudflare Pages','/api/generate','Groq AI','Review + approve','Export'])+'''
<h3>Every service, what it does</h3><div class="levels">
<div><b>Cloudflare Pages</b><span>Hosts app + admin, auto-deploy from GitHub, $0</span></div>
<div><b>Pages Functions</b><span>Backend API, secrets stay server-side</span></div>
<div><b>Groq</b><span>Real test-case generation, free tier</span></div>
<div><b>Supabase</b><span>Login + saved projects, next phase</span></div>
<div><b>PostHog</b><span>Usage counts only, never requirement text</span></div>
<div><b>GitHub</b><span>Private repo, source of truth</span></div></div>

<h3>2.1 Component diagram</h3><div class="levels">
<div><b>Browser</b><span>UI + in-browser mock demo (labelled)</span></div>
<div><b>Cloudflare</b><span>Pages + Worker API: auth, rate limit, validate, routing, export gate</span></div>
<div><b>Supabase</b><span>Auth magic link + Postgres RLS</span></div>
<div><b>Providers</b><span>Groq, then Workers AI, then mock (labelled)</span></div>
<div><b>Observability</b><span>PostHog, Sentry, Langfuse, Uptime, Resend</span></div>
<div><b>GitHub</b><span>Private repo + Actions CI eval gate</span></div></div>
'''+flow(['UI','Pages','Worker API','Groq / fallback','Review','Export'])+'''

<h3>2.2 Data-flow + trust boundaries</h3>
<div class="levels"><div><b>Zone 1 - User device</b><span>Synthetic requirement, max 8,000 chars</span></div>
<div><b>Zone 2 - Our server</b><span>PII scan, prompt as DATA, router, re-validate, score, approval gate</span></div>
<div><b>Zone 3 - Data / third parties</b><span>Supabase RLS, LLM synthetic only, logs IDs/counts only</span></div></div>
'''+flow(['User','UI + JWT','Worker scan','Provider router','!Human approval','CSV / YAML export'])+'''
<p><b>Rule:</b> browser never holds provider or service-role keys. Requirement text never goes into logs, analytics, or traces.</p>
<h3>2.3 Sequence: generate, review, approve, export</h3>
'''+flow(['Paste requirement','POST /generations','JWT + rate limit','LLM generate','Re-validate + score','Review cases','!Approve','Export approved only'])+'''
<h3>Deployment flow</h3>'''+flow(['Push GitHub','Cloudflare build','Live ~1 min'])+'</section>'
for name in order:
    p=pathlib.Path('docs')/(name+'.md')
    if not p.exists(): continue
    md=p.read_text(); title=md.splitlines()[0].lstrip('# ').strip()
    nav+=f'<a href="#{name}">{html.escape(title)}</a>'
    sections+=f'<section id="{name}" class="doc"><div class="tag">{name}</div>{diagrams.get(name,"")}{md2html(md)}</section>'
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI QA Assistant — Admin docs</title><meta name="robots" content="noindex,nofollow">
<style>
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.65 -apple-system,"Segoe UI",Roboto,Arial,sans-serif;background:#f4f7fb;color:#14202f}}
header{{background:linear-gradient(120deg,#0a1f3a,#123a63 60%,#0e7c86);color:#fff;padding:24px 28px;position:sticky;top:0;z-index:5}}
header h1{{margin:0;font-size:26px}}header p{{margin:4px 0 0;color:#cfe2f5}}
.layout{{display:grid;grid-template-columns:250px minmax(0,1fr);gap:22px;max-width:1240px;margin:0 auto;padding:22px}}
nav{{position:sticky;top:110px;align-self:start;background:#fff;border:1px solid #dde5ee;border-radius:16px;padding:14px;max-height:calc(100vh - 130px);overflow:auto}}
nav a{{display:block;padding:7px 10px;border-radius:8px;color:#0f2a4a;text-decoration:none;font-size:13.5px;font-weight:600}}
nav a:hover{{background:#e6f4f5}}main{{min-width:0}}
.doc{{display:none;background:#fff;border:1px solid #dde5ee;border-radius:18px;padding:26px 30px;margin-bottom:20px;box-shadow:0 10px 28px rgba(15,42,74,.07);overflow-wrap:break-word}}
.tag{{font-size:11.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#0e7c86}}
h2{{color:#0f2a4a;font-size:25px;margin:6px 0 12px}}h3{{color:#0f2a4a;margin:24px 0 8px}}h4{{color:#123a63}}
code{{background:#eef3f9;padding:1px 6px;border-radius:6px;font-size:.92em}}
pre{{background:#0f2a4a;color:#eaf4ff;padding:16px;border-radius:12px;overflow-x:auto;max-width:100%}}pre code{{background:none;color:inherit}}
.twrap{{overflow-x:auto;margin:14px 0;border:1px solid #dde5ee;border-radius:12px}}
table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{text-align:left;padding:10px 12px;border-bottom:1px solid #dde5ee;vertical-align:top}}
th{{background:#eef3f9;color:#0f2a4a}}tr:last-child td{{border-bottom:none}}
blockquote{{border-left:4px solid #9a6a12;background:#fdf3dd;margin:12px 0;padding:10px 16px;border-radius:0 12px 12px 0}}
.flow{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0}}
.flow .box{{background:#e6f4f5;border:1.5px solid #0e7c86;color:#0f2a4a;border-radius:14px;padding:11px 15px;font-weight:700;font-size:13.5px;text-align:center}}
.flow .box.gate{{background:#fdf3dd;border-color:#9a6a12}}.flow .box.db{{background:#e7f5ec;border-color:#1c7a3f}}
.flow .arr{{color:#0e7c86;font-weight:800}}
.levels{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0}}
.levels div{{background:#f1f6fb;border:1px solid #dde5ee;border-radius:14px;padding:14px}}
.levels b{{display:block;color:#0f2a4a}}.levels span{{font-size:13.5px;color:#5a6b7d}}
@media(max-width:860px){{.layout{{grid-template-columns:minmax(0,1fr)}}nav{{position:static;max-height:none}}.doc{{padding:20px}}}}
.doc.active{{display:block}}nav a.on{{background:#0e7c86;color:#fff}}</style></head><body>
<header><h1>AI QA Assistant — Admin</h1><p>Product documentation · Divya only</p></header>
<div class="layout"><nav>{nav}</nav><main>{hero}{sections}</main></div>
<script>
function show(id){{document.querySelectorAll('.doc').forEach(d=>d.classList.toggle('active',d.id===id));
document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+id));
window.scrollTo({{top:0,behavior:'instant'}});document.documentElement.scrollTop=0;document.body.scrollTop=0;history.replaceState(null,'','#'+id)}}
document.querySelectorAll('nav a').forEach(a=>a.onclick=e=>{{e.preventDefault();show(a.getAttribute('href').slice(1))}});
show((location.hash||'#diagrams').slice(1));
</script></body></html>'''
func='''export async function onRequestPost(context){
  const pw=context.request.headers.get("x-admin-password")||"";
  if(!context.env.ADMIN_PASSWORD) return new Response(JSON.stringify({error:"admin password not set"}),{status:503,headers:{"content-type":"application/json"}});
  if(pw!==context.env.ADMIN_PASSWORD) return new Response(JSON.stringify({error:"wrong password"}),{status:401,headers:{"content-type":"application/json"}});
  return new Response(HTML,{headers:{"content-type":"text/html; charset=utf-8","cache-control":"no-store","x-robots-tag":"noindex"}});
}
const HTML='''+json.dumps(page)+';\n'
pathlib.Path('functions/api/admin-docs.js').write_text(func)
print('admin v2',len(page))
