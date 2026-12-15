from pathlib import Path
from PIL import Image, ImageDraw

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
# Upper and lower diamond halves, separated and shifted horizontally.
poly([(55.5,47),(45.5,59),(64,59)], '#fffef1')
poly([(52,63),(70.5,63),(60.5,76)], '#ffffff')
im = im.resize((124,124),Image.Resampling.LANCZOS)
im.save(root/'ComfyUI/input/gold_hexagon_reference.png')

script=(root/'prepare_icon_workflow.py').read_text()
script=script.replace("shutil.copyfile(Path(__file__).parent / 'dds_reference.png', root / 'input/agenda_reference.png')",'')
script=script.replace('agenda_reference.png','gold_hexagon_reference.png')
script=script.replace('small mint green science fiction strategy game interface icon, geometric diamond emblem, pale turquoise circuitry, flat monochrome symbol, crisp angular lines, centered, black background','pale gold hexagon game interface icon, white broken diamond in the center, split diamond with horizontally offset halves, flat geometric science fiction symbol, sharp clean edges, cream gold and white, black background')
script=script.replace("'denoise':0.32","'denoise':0.16")
script=script.replace('agenda_similar_124','gold_hexagon_124').replace('agenda_icon_124.json','gold_hexagon_124.json')
exec(compile(script,str(root/'prepare_icon_workflow.py'),'exec'))
