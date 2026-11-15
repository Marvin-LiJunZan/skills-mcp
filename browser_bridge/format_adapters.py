# -*- coding: utf-8 -*-
"""Additional research-file adapters; never execute content from uploaded files."""
import html
import math
import struct
import sys
from pathlib import Path

VENDOR=Path(__file__).resolve().parent/"vendor"
if VENDOR.is_dir() and str(VENDOR) not in sys.path:sys.path.insert(0,str(VENDOR))

def preview(path,rel,q):
    ext=path.suffix.lower()
    common={"path":rel,"name":path.name,"ext":ext,"size":path.stat().st_size}
    if ext==".parquet":
        import pyarrow.parquet as pq
        pf=pq.ParquetFile(path)
        batch=next(pf.iter_batches(batch_size=250),None)
        data=batch.to_pydict() if batch is not None else {}
        cols=list(pf.schema_arrow.names)
        rows=[[data[c][i] for c in cols] for i in range(batch.num_rows)] if batch is not None else []
        return {**common,"kind":"table","columns":cols,"rows":rows,"truncated":pf.metadata.num_rows>len(rows),"dimensions":[pf.metadata.num_rows,len(cols)],"size_human":human(path.stat().st_size)}
    if ext in {".h5",".hdf5"} or (ext==".mat" and path.open("rb").read(8)==bytes.fromhex("894844460d0a1a0a")):
        import h5py
        info=[]
        with h5py.File(path,"r") as f:
            def visitor(name,item):
                if len(info)>150:return
                if isinstance(item,h5py.Dataset):
                    line={"name":name,"type":"dataset","shape":list(item.shape),"dtype":str(item.dtype)}
                    try:
                        val=item[()] if item.shape==() else item[:min(3,item.shape[0])]
                        line["preview"]=str(val)[:500]
                    except Exception:pass
                else:line={"name":name,"type":"group"}
                info.append(line)
            f.visititems(visitor)
        return {**common,"kind":"table","columns":["name","type","shape","dtype","preview"],"rows":[[v.get(c,"") for c in ["name","type","shape","dtype","preview"]] for v in info],"truncated":len(info)>150,"size_human":human(path.stat().st_size)}
    if ext==".dxf":
        import ezdxf
        doc=ezdxf.readfile(path)
        lines=[]
        count=0
        for e in doc.modelspace():
            count+=1
            if len(lines)>12000:break
            try:
                k=e.dxftype()
                if k=="LINE":lines.append(((float(e.dxf.start.x),float(e.dxf.start.y)),(float(e.dxf.end.x),float(e.dxf.end.y))))
                elif k=="LWPOLYLINE":
                    pts=[(float(x),float(y)) for x,y,*rest in e.get_points()]
                    lines.extend(zip(pts,pts[1:]))
                    if e.closed and len(pts)>2:lines.append((pts[-1],pts[0]))
                elif k=="CIRCLE":
                    x,y=float(e.dxf.center.x),float(e.dxf.center.y);r=e.dxf.radius
                    pts=[(x+r*math.cos(i*math.tau/36),y+r*math.sin(i*math.tau/36)) for i in range(37)]
                    lines.extend(zip(pts,pts[1:]))
                elif k=="ARC":
                    x,y=float(e.dxf.center.x),float(e.dxf.center.y);r=e.dxf.radius;a=e.dxf.start_angle;b=e.dxf.end_angle
                    if b<a:b+=360
                    pts=[(x+r*math.cos(math.radians(a+(b-a)*i/32)),y+r*math.sin(math.radians(a+(b-a)*i/32))) for i in range(33)]
                    lines.extend(zip(pts,pts[1:]))
            except Exception:pass
        if not lines:return {**common,"kind":"info","note":"DXF 实体已读取，但没有 LINE/POLYLINE/CIRCLE/ARC 可用几何。","size_human":human(path.stat().st_size)}
        coords=[p for a,b in lines for p in (a,b)]
        xmin=min(v[0] for v in coords);xmax=max(v[0] for v in coords)
        ymin=min(v[1] for v in coords);ymax=max(v[1] for v in coords)
        sx=1100/max(1e-9,xmax-xmin);sy=740/max(1e-9,ymax-ymin);scale=min(sx,sy)
        def mappt(pt):
            return round(50+(pt[0]-xmin)*scale,2),round(790-(pt[1]-ymin)*scale,2)
        parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="840" viewBox="0 0 1200 840"><rect width="1200" height="840" fill="#111b29"/><g fill="none" stroke="#a3d5ff" stroke-width="1.3">']
        for a,b in lines[:12000]:
            x1,y1=mappt(a);x2,y2=mappt(b)
            parts.append('<path d="M %.2f %.2f L %.2f %.2f"/>'%(x1,y1,x2,y2))
        parts.append("</g></svg>")
        return {**common,"kind":"svg","svg":"".join(parts),"entity_count":count,"segment_count":len(lines),"size_human":human(path.stat().st_size)}
    if ext==".stl":
        with path.open("rb") as f:
            head=f.read(84)
        if len(head)>=84:
            triangles=struct.unpack("<I",head[80:84])[0]
            if 84+triangles*50==path.stat().st_size:
                return {**common,"kind":"json","data":{"format":"Binary STL","triangles":triangles,"bytes":path.stat().st_size},"size_human":human(path.stat().st_size)}
        return {**common,"kind":"info","note":"ASCII STL 模型可下载后在三维软件查看；浏览器三维渲染暂未接入。","size_human":human(path.stat().st_size)}
    if ext==".dwg":
        header_ver = ""
        try:
            with path.open("rb") as f:
                head = f.read(6).decode("ascii", errors="ignore")
            versions = {
                "AC1032": "AutoCAD 2018 / 2021 / 2024+",
                "AC1027": "AutoCAD 2013 / 2015 / 2017",
                "AC1024": "AutoCAD 2010 / 2011 / 2012",
                "AC1021": "AutoCAD 2007 / 2008 / 2009",
                "AC1018": "AutoCAD 2004 / 2005 / 2006",
                "AC1015": "AutoCAD 2000 / 2002",
                "AC1014": "AutoCAD Release 14",
                "AC1012": "AutoCAD Release 13",
            }
            header_ver = versions.get(head, f"未知DWG格式头 ({head})")
        except Exception: pass
        note = f"AutoCAD 二进制图纸格式【版本标识: {header_ver}】。\nDWG 为专有格式，浏览器无法原生直接渲染。推荐查看方式：\n1. 在 CAD 软件中「另存为 DXF 格式」，本工作台可直接在浏览器内渲染交互矢量预览；\n2. 或在 CAD 中「导出为 PDF」，本工作台支持原生 PDF 阅读器查看；\n3. 或直接复制本文件路径并在本机 CAD 中打开编辑。"
        return {**common,"kind":"special_cad","cad_type":"AutoCAD DWG","header_ver":header_ver,"note":note,"size_human":human(path.stat().st_size)}
    if ext in {".opju",".opj"}:
        note = f"OriginLab 数据分析工程文件 ({ext.upper()})。\n建议查看方式：\n1. 在 OriginLab 中打开并将工作表导出为 Excel (.xlsx) 或 CSV，工作台即可直接预览交互表格；\n2. 将图表导出为 SVG/PDF/PNG 可直接在线查看；\n3. 或使用 Python `originpro` 库进行批量数据提取与转换。"
        return {**common,"kind":"special_cad","cad_type":f"OriginLab {ext.upper()}","header_ver":"Origin Project","note":note,"size_human":human(path.stat().st_size)}
    if ext==".odb":
        note = "Abaqus 有限元分析输出数据库 (Output Database)。\n包含有限元网格、节点场输出、历程输出与应力应变结果。建议：\n1. 通过 Abaqus/CAE 原生打开查看云图与变形；\n2. 或通过 Abaqus Python 脚本（abaqus python ...）提取指定场变量为 CSV/文本。"
        return {**common,"kind":"special_cad","cad_type":"Abaqus ODB","header_ver":"Abaqus Database","note":note,"size_human":human(path.stat().st_size)}
    return None

def human(n):
    if n<1024:return str(n)+" B"
    if n<1024**2:return "%.1f KB"%(n/1024)
    if n<1024**3:return "%.1f MB"%(n/1024**2)
    return "%.2f GB"%(n/1024**3)
