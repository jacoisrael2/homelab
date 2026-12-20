from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import os
SG=TTFont(os.path.expanduser('~/.fonts/SpaceGrotesk.ttf')); SG=instantiateVariableFont(SG,{'wght':700})
JB=TTFont('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf')
def run(font,text,size,x,y):
    gs=font.getGlyphSet(); cmap=font.getBestCmap(); upm=font['head'].unitsPerEm; s=size/upm; d=''
    for ch in text:
        g=cmap[ord(ch)]; pen=SVGPathPen(gs)
        gs[g].draw(TransformPen(pen,(s,0,0,-s,x,y)))
        d+=pen.getCommands(); x+=gs[g].width*s
    return d,x
def mark(cs,ci,cu,ox=0,oy=0):
    # baseline 78, cap height ~ 0.7*size
    d1,x=run(JB,'<',60,ox+0,oy+76)
    x0=x+4
    d2,x=run(SG,'IP',74,x0,oy+78)
    x1=x
    d3,x=run(JB,"/>",60,x1-6,oy+76)
    u=f'<rect x="{x0+2:.1f}" y="{oy+88}" width="{x1-x0-4:.1f}" height="8" rx="2" fill="{cu}"/>'
    return f'<path d="{d1}{d3}" fill="{cs}"/><path d="{d2}" fill="{ci}"/>{u}', x
body,w=mark('#ffe97a','#f6f3e6','#ffe97a')
W=round(w+2); H=100
open('/tmp/logo/dims','w').write(f'{W} {H}')
open('/tmp/logo/logo-dark.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="&lt;IP/&gt;">{body}</svg>\n')
body,_=mark('#6b5900','#0a0a0a','#e6c84a')
open('/tmp/logo/logo-light.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="&lt;IP/&gt;">{body}</svg>\n')
# currentColor version for inline use in HTML (signs + underline follow --ds-emph via class)
body,_=mark('var(--logo-sign)','currentColor','var(--logo-line)')
open('/tmp/logo/logo-inline.svg','w').write(f'<svg class="logo" viewBox="0 0 {W} {H}" role="img" aria-label="&lt;IP/&gt;">{body}</svg>')
# favicon: square
s=88/W; inner,_=mark('#ffe97a','#f6f3e6','#ffe97a')
fav=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="20" fill="#0a0a0a"/><g transform="translate(6 {50-H*s/2+2:.1f}) scale({s:.4f})">{inner}</g></svg>\n'
open('/tmp/logo/favicon.svg','w').write(fav)
print(W,H)
