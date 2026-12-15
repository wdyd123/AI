from pathlib import Path
from PIL import Image, ImageDraw
import math

root = Path(__file__).parent
scale = 8
im = Image.new('RGBA', (124*scale, 124*scale), (0,0,0,0))
d = ImageDraw.Draw(im)
def poly(points, color):
    d.polygon([(round(x*scale),round(y*scale)) for x,y in points], fill=color)

# The same small footprint as the reference, with an entirely new silhouette.
poly([(58,40),(77,51),(77,73),(58,84),(39,73),(39,51)], '#ead69a')
poly([(58,42),(75,52),(75,72),(58,82),(41,72),(41,52)], '#9f8e58')
poly([(58,43),(74,52.5),(74,71.5),(58,81),(42,71.5),(42,52.5)], '#cbbb83')
poly([(58,43),(74,52.5),(58,62),(42,52.5)], '#e6d7a3')
poly([(42,52.5),(58,62),(58,81),(42,71.5)], '#bdac73')
# Clockwise rotated square outline; cut through the upper-right edge at 1/4.
angle = math.radians(25)
def rotate(x, y):
    return (58+x*math.cos(angle)-y*math.sin(angle),
            62+x*math.sin(angle)+y*math.cos(angle))
corners = [rotate(-9,-9),rotate(9,-9),rotate(9,9),rotate(-9,9)]
cut_x = corners[0][0] + (corners[1][0]-corners[0][0])*0.25
cut_y = corners[0][1] + (corners[1][1]-corners[0][1])*0.25
outline = Image.new('RGBA', im.size)
od = ImageDraw.Draw(outline)
od.line([(round(x*scale),round(y*scale)) for x,y in corners+[corners[0]]], fill='#ffffff', width=round(1.7*scale), joint='curve')
left = Image.new('RGBA',im.size)
right = Image.new('RGBA',im.size)
for y in range(45*scale,79*scale):
    for x in range(42*scale,75*scale):
        pixel = outline.getpixel((x,y))
        if not pixel[3]:
            continue
        distance = x/scale-cut_x+(y/scale-cut_y)*math.tan(math.radians(15))
        if distance < -0.65:
            left.putpixel((x,y-scale),pixel)
        elif distance > 0.65:
            right.putpixel((x,y+scale),pixel)
im = Image.alpha_composite(Image.alpha_composite(im,left),right)
im = im.resize((124,124),Image.Resampling.LANCZOS)
im.save(root/'ComfyUI/input/gold_hexagon_reference_v2.png')

script=(root/'prepare_icon_workflow.py').read_text()
script=script.replace("shutil.copyfile(Path(__file__).parent / 'dds_reference.png', root / 'input/agenda_reference.png')",'')
script=script.replace('agenda_reference.png','gold_hexagon_reference_v2.png')
script=script.replace('small mint green science fiction strategy game interface icon, geometric diamond emblem, pale turquoise circuitry, flat monochrome symbol, crisp angular lines, centered, black background','pale gold hexagon game interface icon, white broken diamond in the center, split diamond with horizontally offset halves, flat geometric science fiction symbol, sharp clean edges, cream gold and white, black background')
script=script.replace('white broken diamond in the center, split diamond with horizontally offset halves','white hollow tilted square outline, two narrow cuts in the border, subtly vertically displaced halves')
script=script.replace("'denoise':0.32","'denoise':0.08")
script=script.replace('agenda_similar_124','gold_hexagon_v2_124').replace('agenda_icon_124.json','gold_hexagon_v2_124.json')
exec(compile(script,str(root/'prepare_icon_workflow.py'),'exec'))
