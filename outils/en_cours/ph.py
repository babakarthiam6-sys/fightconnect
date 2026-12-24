import json,os,sys,urllib.request,concurrent.futures as cf
R='/root/travail/untrusted/scans/';H={'User-Agent':'Mozilla/5.0'}
def get(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if os.path.exists(p) and os.path.getsize(p):return 0
    d=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read();open(p,'wb').write(d);return len(d)
J=[]
def modele(a,res='1k'):
    f=R+f'f_{a}.json'
    if not os.path.exists(f):get(f'https://api.polyhaven.com/files/{a}',f)
    g=json.load(open(f))['gltf'][res]['gltf'];J.append((g['url'],R+f'm/{a}/{a}.gltf'))
    for k,v in g['include'].items():
        if '..' in k or k.startswith('/'):raise SystemExit('chemin refusé '+k)
        J.append((v['url'],R+f'm/{a}/{k}'))
def texture(a,res='2k',cartes=('Diffuse','Rough','nor_gl','Displacement','AO')):
    f=R+f'f_{a}.json'
    if not os.path.exists(f):get(f'https://api.polyhaven.com/files/{a}',f)
    d=json.load(open(f))
    for c in cartes:
        if c in d:
            e=d[c][res];e=e.get('jpg') or e.get('png');J.append((e['url'],R+f't/{a}_{c}.'+e['url'].rsplit('.',1)[1]))
def hdri(a,res='2k'):
    f=R+f'f_{a}.json'
    if not os.path.exists(f):get(f'https://api.polyhaven.com/files/{a}',f)
    J.append((json.load(open(f))['hdri'][res]['hdr']['url'],R+f't/{a}.hdr'))
for a in ('fern_02','rock_moss_set_01','rock_moss_set_02','moss_01','dead_tree_trunk','dead_tree_trunk_02','tree_stump_01','tree_stump_02','root_cluster_01','dry_branches_medium_01','bark_debris_01','nettle_plant','grass_medium_02','single_root','lion_head','bull_head','street_rat','namaqualand_boulder_02','rock_07','shrub_04'):modele(a)
for a in ('brown_mud_leaves_01','forrest_ground_01','pine_bark','mossy_rock','brown_leather','bark_willow'):texture(a)
for a in ('misty_pines','mossy_forest','dark_autumn_forest','monks_forest','rainforest_trail'):hdri(a)
with cf.ThreadPoolExecutor(8) as ex:
    n=sum(ex.map(lambda x:get(*x),J))
print(len(J),'fichiers',round(n/1e6,1),'Mo')
