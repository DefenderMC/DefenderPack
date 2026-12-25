"""The big text on the radio's screen and on the train is drawn with Arial Black and Arial Bold, which come with Windows. The fonts are not in this repository, only pictures of the text.
Without them another font is used and the text looks different. A font file of your own: set DEFENDER_FONT to its path."""
import os
from PIL import ImageFont
def font(size,name='ariblk'):
    for p in(os.environ.get('DEFENDER_FONT'),os.path.join(os.environ.get('WINDIR',''),'Fonts',name+'.ttf')):
        if p and os.path.isfile(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default(size)
