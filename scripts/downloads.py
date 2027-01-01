"""Enable badges only for assets present in a published release."""
from pathlib import Path
import re,sys
def render(names):
    template=Path('docs/downloads.template').read_text(encoding='utf8')
    def link(m):
        asset=m[1]
        if asset.endswith('.apk') and asset not in names:
            preview=asset[:-4]+'-preview.apk'
            if preview in names:
                return m[0].replace(asset,preview)+' <sub>آزمایشی</sub>'
        if asset in names:
            return m[0]
        return m[2]+' <sub>در انتظار انتشار</sub>'
    return re.sub(r'<a href="[^"]+/download/([^"]+)">(<img [^>]+>)</a>',link,template)
if __name__=='__main__':
    p=Path('README.md')
    text=p.read_text(encoding='utf8')
    a,b=text.split('<!-- downloads -->')
    tail=b.split('<!-- end-downloads -->')[1]
    p.write_text(a+'<!-- downloads -->\n'+render(set(sys.argv[1:]))+'\n<!-- end-downloads -->'+tail,encoding='utf8')
