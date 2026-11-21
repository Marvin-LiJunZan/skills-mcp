# -*- coding: utf-8 -*-
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
from urllib.request import urlopen
import json, sys
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/"vendor"))
import pyarrow as pa,pyarrow.parquet as pq
import h5py,ezdxf
import numpy as np
from PIL import Image
ROOT=Path(r"C:\JunzanLi_project")
URL="http://127.0.0.1:8790"
with TemporaryDirectory(dir=str(BASE/"state"),prefix="formats_") as d:
    p=Path(d);pq.write_table(pa.table({"x":[1,2,3],"y":[4.4,5.5,6.6]}),p/"sample.parquet")
    with h5py.File(p/"sample.h5","w") as f:f.create_dataset("stress",data=np.array([[1,2],[3,4]]))
    doc=ezdxf.new(); m=doc.modelspace();m.add_line((0,0),(100,100));m.add_circle((30,30),20);doc.saveas(p/"sample.dxf")
    Image.new("RGB",(100,80),(90,100,130)).save(p/"sample.tiff")
    for name,expected in [("sample.parquet","table"),("sample.h5","table"),("sample.dxf","svg"),("sample.tiff","image")]:
        rel=(p/name).relative_to(ROOT).as_posix()
        with urlopen(URL+"/api/preview?path="+quote(rel,safe="/"),timeout=15) as res:r=json.loads(res.read())
        if r.get("kind")!=expected:raise RuntimeError(str((name,r)))
        print("PASS",name,expected,flush=True)
    rel=(p/"sample.tiff").relative_to(ROOT).as_posix()
    with urlopen(URL+"/api/image-render?path="+quote(rel,safe="/"),timeout=15) as res:raw=res.read()
    assert raw[:8]==b"\x89PNG\r\n\x1a\n"
    print("PASS TIFF-to-PNG image preview",flush=True)
