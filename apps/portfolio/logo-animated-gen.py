import math
def gear_d(cx,cy,n,ro,rr):
    pts=[]
    for i in range(n):
        a=2*math.pi*i/n; t=2*math.pi/n
        for da,r in [(-.5*t,rr),(-.28*t,rr),(-.16*t,ro),(.16*t,ro),(.28*t,rr)]:
            pts.append((cx+r*math.cos(a+da),cy+r*math.sin(a+da)))
    return 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
g=gear_d(50,59,10,23,17)
inner=f'''<g class="an-ct"><rect x="4" y="14" width="92" height="78" rx="8" fill="none" stroke="var(--a)" stroke-width="3"/><path d="M4 22a8 8 0 0 1 8-8h76a8 8 0 0 1 8 8v6H4z" fill="var(--a)"/><circle cx="14" cy="21" r="2" fill="var(--bgc)"/><circle cx="21" cy="21" r="2" fill="var(--bgc)"/><circle cx="28" cy="21" r="2" fill="var(--bgc)"/></g>
<g class="an-gear"><path d="{g} M50 52a7 7 0 1 0 0.01 0z" fill="var(--a)" fill-rule="evenodd"/></g>
<path class="an-link" d="M97 59H150" stroke="var(--a)" stroke-width="3" stroke-dasharray="6 5" fill="none"/>
<g class="an-sw"><rect x="150" y="41" width="86" height="36" rx="5" fill="#fff3b0" stroke="var(--ln)" stroke-width="2"/><rect x="159" y="53" width="10" height="10" rx="1.5" fill="#0a0a0a"/><rect x="173" y="53" width="10" height="10" rx="1.5" fill="#0a0a0a"/><rect x="187" y="53" width="10" height="10" rx="1.5" fill="#0a0a0a"/><rect x="201" y="53" width="10" height="10" rx="1.5" fill="#0a0a0a"/><circle class="an-led" cx="224" cy="52" r="3.5" fill="#2f9e44"/></g>'''
css='''.an-gear{transform-box:fill-box;transform-origin:center;animation:spin 4s linear infinite}
.an-link{animation:flow .8s linear infinite}
.an-led{animation:blink 1.2s steps(2,start) infinite}
.an-ct,.an-sw,.an-link{animation-fill-mode:both}
.an-ct{animation:pop .5s ease-out both}.an-sw{animation:pop .5s .35s ease-out both}
.an-link{animation:draw .4s .2s ease-out both,flow .8s .6s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes flow{to{stroke-dashoffset:-22}}
@keyframes draw{from{opacity:0}}
@keyframes blink{to{opacity:.15}}
@keyframes pop{from{opacity:0;transform:translateY(6px)}}
@media (prefers-reduced-motion:reduce){.an-gear,.an-link,.an-led,.an-ct,.an-sw{animation:none}}'''
open('/tmp/logo/anim-inner.svg','w').write(inner)
open('/tmp/logo/anim.css','w').write(css)
for name,a,ln,bgc,bg in [('logo-animated-dark','#ffe97a','#0a0a0a','#0a0a0a','#0a0a0a'),('logo-animated-light','#6b5900','#0a0a0a','#fffdf5','#fffdf5')]:
    open(f'/home/user/homelab/apps/portfolio/k8s/site/{name}.svg','w').write(
      f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 100" width="480" height="200" role="img" aria-label="Container com engrenagem ligado a um switch"><style>svg{{--a:{a};--ln:{ln};--bgc:{bgc}}}\n{css}</style>{inner}</svg>\n')
print('ok')
