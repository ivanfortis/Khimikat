from pathlib import Path
import re
from kompas3d_mcp.adapter import connected
with connected(True) as a:
 m=a.api5
 for f in Path.cwd().glob('*/*.step'):
  dest=f.parent/'M3D'/f.with_suffix('.m3d').name
  dest.parent.mkdir(exist_ok=True)
  d=m.ksDocument3D(a.app5.Document3D()); assert d.Create(False,True)
  p=m.ksPart(d.GetPart(-1)); xy=m.ksEntity(p.GetDefaultEntity(1))
  pts=[]; count=0
  for line in f.read_text().splitlines():
   if 'CARTESIAN_POINT(' in line: pts.append(tuple(map(float,line.split(',((')[-1].split(',(')[-1].split('))')[0].split(','))))
   if 'FACETED_BREP(' not in line: continue
   base=pts[:len(pts)//2]; z=base[0][2]; h=pts[-1][2]-z; pts=[]; plane=xy
   if z:
    plane=m.ksEntity(p.NewEntity(14)); pd=m.ksPlaneOffsetDefinition(plane.GetDefinition()); pd.SetPlane(xy); pd.offset=z; pd.direction=True; assert plane.Create()
   e=m.ksEntity(p.NewEntity(5)); sk=m.ksSketchDefinition(e.GetDefinition()); sk.SetPlane(plane); assert e.Create()
   dr=m.ksDocument2D(sk.BeginEdit())
   if len(base)>4:
    x=sum(t[0] for t in base)/len(base); y=sum(t[1] for t in base)/len(base); dr.ksCircle(x,y,round(((base[0][0]-x)**2+(base[0][1]-y)**2)**.5,5),1)
   else:
    for i,(x,y,_) in enumerate(base):
     X,Y,_=base[(i+1)%len(base)]; dr.ksLineSeg(x,y,X,Y,1)
   assert sk.EndEdit()
   fe=m.ksEntity(p.NewEntity(24)); ex=m.ksBaseExtrusionDefinition(fe.GetDefinition()); ex.SetSketch(e); ex.SetSideParam(True,0,h,0,False); fe.name=line.split("'")[1]; assert fe.Create(),fe.name
   count+=1
  bodies=m.ksBodyCollection(p.BodyCollection()).GetCount(); assert bodies==count,(bodies,count)
  assert d.SaveAs(str(dest)); print(dest.name,bodies,flush=True)
