import json
import shutil
import urllib.request
from pathlib import Path

root = Path(__file__).parent / 'ComfyUI'
shutil.copyfile(Path(__file__).parent / 'dds_reference.png', root / 'input/agenda_reference.png')
prompt = {
 '1': {'class_type':'CheckpointLoaderSimple','inputs':{'ckpt_name':'v1-5-pruned-emaonly-fp16.safetensors'}},
 '2': {'class_type':'LoadImage','inputs':{'image':'agenda_reference.png'}},
 '3': {'class_type':'ImageScale','inputs':{'image':['2',0],'upscale_method':'nearest-exact','width':512,'height':512,'crop':'disabled'}},
 '4': {'class_type':'VAEEncode','inputs':{'pixels':['3',0],'vae':['1',2]}},
 '5': {'class_type':'CLIPTextEncode','inputs':{'text':'small mint green science fiction strategy game interface icon, geometric diamond emblem, pale turquoise circuitry, flat monochrome symbol, crisp angular lines, centered, black background','clip':['1',1]}},
 '6': {'class_type':'CLIPTextEncode','inputs':{'text':'text, letters, watermark, photograph, colorful, red, blurry','clip':['1',1]}},
 '7': {'class_type':'KSampler','inputs':{'model':['1',0],'positive':['5',0],'negative':['6',0],'latent_image':['4',0],'seed':271127,'steps':20,'cfg':6.0,'sampler_name':'euler','scheduler':'normal','denoise':0.32}},
 '8': {'class_type':'VAEDecode','inputs':{'samples':['7',0],'vae':['1',2]}},
 '9': {'class_type':'ImageScale','inputs':{'image':['8',0],'upscale_method':'lanczos','width':124,'height':124,'crop':'disabled'}},
 '10': {'class_type':'JoinImageWithAlpha','inputs':{'image':['9',0],'alpha':['2',1]}},
 '11': {'class_type':'SaveImage','inputs':{'images':['10',0],'filename_prefix':'agenda_similar_124'}}
}
info=json.load(urllib.request.urlopen('http://127.0.0.1:8188/object_info'))
positions=[(0,0),(0,350),(350,350),(700,350),(350,0),(700,0),(1050,0),(1400,0),(1750,0),(2100,0),(2450,0)]
nodes=[]
links=[]
for (key, item), pos in zip(prompt.items(),positions):
    spec=info[item['class_type']]
    inputs=[]
    widgets=[]
    for name, val in item['inputs'].items():
        if isinstance(val,list):
            kind=spec['input']['required'][name][0]
            link_id=len(links)+1
            links.append([link_id,int(val[0]),val[1],int(key),len(inputs),kind])
            inputs.append({'name':name,'type':kind,'link':link_id})
        else:
            widgets.append(val)
            if name=='seed': widgets.append('fixed')
    if item['class_type']=='LoadImage': widgets.append('image')
    outputs=[{'name':name,'type':kind,'links':[]} for name,kind in zip(spec.get('output_name',spec['output']),spec['output'])]
    nodes.append({'id':int(key),'type':item['class_type'],'pos':list(pos),'size':[300,310],'flags':{},'order':int(key)-1,'mode':0,'inputs':inputs,'outputs':outputs,'properties':{'Node name for S&R':item['class_type']},'widgets_values':widgets})
for link in links:
    nodes[link[1]-1]['outputs'][link[2]]['links'].append(link[0])
workflow={'last_node_id':11,'last_link_id':len(links),'nodes':nodes,'links':links,'groups':[],'config':{},'extra':{},'version':0.4}
dest=root/'user/default/workflows'
dest.mkdir(parents=True,exist_ok=True)
(dest/'agenda_icon_124.json').write_text(json.dumps(workflow,indent=2),encoding='utf-8')
req=urllib.request.Request('http://127.0.0.1:8188/prompt',data=json.dumps({'prompt':prompt,'extra_data':{'extra_pnginfo':{'workflow':workflow}}}).encode(),headers={'Content-Type':'application/json'})
try:
    result=json.load(urllib.request.urlopen(req))
except urllib.error.HTTPError as error:
    print(error.read().decode())
    raise
print(json.dumps(result))
(Path(__file__).parent/'icon_generation_job.json').write_text(json.dumps(result),encoding='utf-8')
