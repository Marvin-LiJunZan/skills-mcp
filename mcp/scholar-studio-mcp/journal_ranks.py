#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Journal Ranking & Partition Engine (CAS 中科院分区 / JCR Q1-Q4 / Impact Factor / CCF)
====================================================================================
Provides instant offline lookup for major SCI/SSCI/EI journals and conferences,
plus dynamic OpenAlex citation impact estimation for unlisted venues.
"""

import re
import json
import urllib.parse
import urllib.request
from typing import Dict, Any, Optional

# Curated high-frequency SCI/CCF journal & conference database
# Fields: cas (中科院分区), top (是否Top), jcr (JCR分区), if_val (影响因子), ccf (CCF等级), abbr (常用缩写), issn
BUILT_IN_JOURNALS: Dict[str, Dict[str, Any]] = {
    "automation in construction": {
        "title": "Automation in Construction",
        "abbr": "AutCon",
        "issn": "0926-5805",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 10.3,
        "ccf": "-",
        "domain": "土木工程 / 智能建造"
    },
    "tunnelling and underground space technology": {
        "title": "Tunnelling and Underground Space Technology",
        "abbr": "TUST",
        "issn": "0886-7798",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.9,
        "ccf": "-",
        "domain": "隧道与地下工程"
    },
    "computer-aided civil and infrastructure engineering": {
        "title": "Computer-Aided Civil and Infrastructure Engineering",
        "abbr": "CACIE",
        "issn": "1093-9687",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 9.6,
        "ccf": "-",
        "domain": "土木工程 / 计算工程"
    },
    "computers and geotechnics": {
        "title": "Computers and Geotechnics",
        "abbr": "CompGeotech",
        "issn": "0266-352X",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.3,
        "ccf": "-",
        "domain": "岩土工程"
    },
    "international journal of rock mechanics and mining sciences": {
        "title": "International Journal of Rock Mechanics and Mining Sciences",
        "abbr": "IJRMMS",
        "issn": "1365-1609",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.2,
        "ccf": "-",
        "domain": "岩石力学与采矿"
    },
    "rock mechanics and rock engineering": {
        "title": "Rock Mechanics and Rock Engineering",
        "abbr": "RMRE",
        "issn": "0723-2632",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.0,
        "ccf": "-",
        "domain": "岩石力学"
    },
    "engineering geology": {
        "title": "Engineering Geology",
        "abbr": "EngGeol",
        "issn": "0013-7952",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.9,
        "ccf": "-",
        "domain": "工程地质"
    },
    "landslides": {
        "title": "Landslides",
        "abbr": "Landslides",
        "issn": "1612-510X",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.7,
        "ccf": "-",
        "domain": "地质灾害 / 岩土"
    },
    "advanced engineering informatics": {
        "title": "Advanced Engineering Informatics",
        "abbr": "AEI",
        "issn": "1474-0346",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 8.0,
        "ccf": "CCF-B",
        "domain": "工程信息学 / AI"
    },
    "engineering applications of artificial intelligence": {
        "title": "Engineering Applications of Artificial Intelligence",
        "abbr": "EAAI",
        "issn": "0952-1976",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.5,
        "ccf": "CCF-C",
        "domain": "人工智能工程应用"
    },
    "cement and concrete research": {
        "title": "Cement and Concrete Research",
        "abbr": "CCR",
        "issn": "0008-8846",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 10.9,
        "ccf": "-",
        "domain": "建筑材料"
    },
    "cement and concrete composites": {
        "title": "Cement and Concrete Composites",
        "abbr": "CCC",
        "issn": "0958-9465",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 10.8,
        "ccf": "-",
        "domain": "建筑材料"
    },
    "construction and building materials": {
        "title": "Construction and Building Materials",
        "abbr": "CBM",
        "issn": "0950-0618",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.4,
        "ccf": "-",
        "domain": "建筑与建材"
    },
    "engineering structures": {
        "title": "Engineering Structures",
        "abbr": "EngStruct",
        "issn": "0141-0296",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.6,
        "ccf": "-",
        "domain": "结构工程"
    },
    "journal of building engineering": {
        "title": "Journal of Building Engineering",
        "abbr": "JBE",
        "issn": "2352-7102",
        "cas": "中科院2区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.7,
        "ccf": "-",
        "domain": "建筑工程"
    },
    "thin-walled structures": {
        "title": "Thin-Walled Structures",
        "abbr": "TWS",
        "issn": "0263-8231",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.7,
        "ccf": "-",
        "domain": "薄壁结构 / 力学"
    },
    "structures": {
        "title": "Structures",
        "abbr": "Structures",
        "issn": "2352-0124",
        "cas": "中科院2区",
        "top": False,
        "jcr": "Q1",
        "if_val": 4.1,
        "ccf": "-",
        "domain": "结构工程"
    },
    "journal of computing in civil engineering": {
        "title": "Journal of Computing in Civil Engineering",
        "abbr": "JCCE",
        "issn": "0887-3801",
        "cas": "中科院2区",
        "top": False,
        "jcr": "Q1",
        "if_val": 5.2,
        "ccf": "-",
        "domain": "土木计算"
    },
    "journal of structural engineering": {
        "title": "Journal of Structural Engineering",
        "abbr": "JSE",
        "issn": "0733-9445",
        "cas": "中科院2区",
        "top": False,
        "jcr": "Q2",
        "if_val": 3.8,
        "ccf": "-",
        "domain": "结构工程"
    },
    "journal of geotechnical and geoenvironmental engineering": {
        "title": "Journal of Geotechnical and Geoenvironmental Engineering",
        "abbr": "JGGE",
        "issn": "1090-0241",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 4.5,
        "ccf": "-",
        "domain": "岩土工程"
    },
    "geotechnique": {
        "title": "Géotechnique",
        "abbr": "Geotechnique",
        "issn": "0016-8505",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.2,
        "ccf": "-",
        "domain": "岩土工程"
    },
    "mechanical systems and signal processing": {
        "title": "Mechanical Systems and Signal Processing",
        "abbr": "MSSP",
        "issn": "0888-3270",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.9,
        "ccf": "-",
        "domain": "机械与信号处理"
    },
    "ndt & e international": {
        "title": "NDT & E International",
        "abbr": "NDTE",
        "issn": "0963-8695",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 4.8,
        "ccf": "-",
        "domain": "无损检测"
    },
    "materials & design": {
        "title": "Materials & Design",
        "abbr": "MatDes",
        "issn": "0264-1275",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.6,
        "ccf": "-",
        "domain": "材料科学"
    },
    "journal of cleaner production": {
        "title": "Journal of Cleaner Production",
        "abbr": "JCLP",
        "issn": "0959-6526",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 9.7,
        "ccf": "-",
        "domain": "环境与可持续发展"
    },
    "resources, conservation and recycling": {
        "title": "Resources, Conservation and Recycling",
        "abbr": "RCR",
        "issn": "0921-3449",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 11.2,
        "ccf": "-",
        "domain": "固废资源化与环境"
    },
    "nature": {
        "title": "Nature",
        "abbr": "Nature",
        "issn": "0028-0836",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 50.5,
        "ccf": "-",
        "domain": "综合顶刊"
    },
    "science": {
        "title": "Science",
        "abbr": "Science",
        "issn": "0036-8075",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 44.7,
        "ccf": "-",
        "domain": "综合顶刊"
    },
    "nature communications": {
        "title": "Nature Communications",
        "abbr": "NatCommun",
        "issn": "2041-1723",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 14.7,
        "ccf": "-",
        "domain": "综合顶刊"
    },
    "ieee transactions on pattern analysis and machine intelligence": {
        "title": "IEEE Transactions on Pattern Analysis and Machine Intelligence",
        "abbr": "TPAMI",
        "issn": "0162-8828",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 20.8,
        "ccf": "CCF-A",
        "domain": "计算机视觉 / AI"
    },
    "international journal of computer vision": {
        "title": "International Journal of Computer Vision",
        "abbr": "IJCV",
        "issn": "0920-5691",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 11.6,
        "ccf": "CCF-A",
        "domain": "计算机视觉"
    },
    "ieee transactions on image processing": {
        "title": "IEEE Transactions on Image Processing",
        "abbr": "TIP",
        "issn": "1057-7149",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 10.8,
        "ccf": "CCF-A",
        "domain": "图像处理"
    },
    "isprs journal of photogrammetry and remote sensing": {
        "title": "ISPRS Journal of Photogrammetry and Remote Sensing",
        "abbr": "ISPRS",
        "issn": "0924-2716",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 10.6,
        "ccf": "-",
        "domain": "测绘遥感 / 点云"
    },
    "expert systems with applications": {
        "title": "Expert Systems with Applications",
        "abbr": "ESWA",
        "issn": "0957-4174",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.5,
        "ccf": "CCF-C",
        "domain": "人工智能与应用"
    },
    "knowledge-based systems": {
        "title": "Knowledge-Based Systems",
        "abbr": "KBS",
        "issn": "0950-7051",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.2,
        "ccf": "CCF-C",
        "domain": "人工智能"
    },
    "underground space": {
        "title": "Underground Space",
        "abbr": "UndergrSpace",
        "issn": "2467-9674",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 6.4,
        "ccf": "-",
        "domain": "地下空间与隧道"
    },
    "journal of rock mechanics and geotechnical engineering": {
        "title": "Journal of Rock Mechanics and Geotechnical Engineering",
        "abbr": "JRMGE",
        "issn": "1674-7755",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 9.4,
        "ccf": "-",
        "domain": "岩石力学与岩土"
    },
    "acta geotechnica": {
        "title": "Acta Geotechnica",
        "abbr": "ActaGeotech",
        "issn": "1861-1125",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.6,
        "ccf": "-",
        "domain": "岩土工程"
    },
    "soil dynamics and earthquake engineering": {
        "title": "Soil Dynamics and Earthquake Engineering",
        "abbr": "SDEE",
        "issn": "0267-7261",
        "cas": "中科院2区",
        "top": True,
        "jcr": "Q1",
        "if_val": 4.2,
        "ccf": "-",
        "domain": "土动力学与抗震"
    },
    "bulletin of engineering geology and the environment": {
        "title": "Bulletin of Engineering Geology and the Environment",
        "abbr": "BEGE",
        "issn": "1435-9529",
        "cas": "中科院2区",
        "top": False,
        "jcr": "Q1",
        "if_val": 3.7,
        "ccf": "-",
        "domain": "工程地质"
    },
    "measurement": {
        "title": "Measurement",
        "abbr": "Measurement",
        "issn": "0263-2241",
        "cas": "中科院2区",
        "top": True,
        "jcr": "Q1",
        "if_val": 5.2,
        "ccf": "-",
        "domain": "精密测量与传感"
    },
    "ieee transactions on geoscience and remote sensing": {
        "title": "IEEE Transactions on Geoscience and Remote Sensing",
        "abbr": "TGRS",
        "issn": "0196-2892",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.5,
        "ccf": "CCF-B",
        "domain": "遥感与地球物理"
    },
    "ieee transactions on intelligent transportation systems": {
        "title": "IEEE Transactions on Intelligent Transportation Systems",
        "abbr": "TITS",
        "issn": "1524-9050",
        "cas": "中科院1区",
        "top": True,
        "jcr": "Q1",
        "if_val": 7.9,
        "ccf": "CCF-B",
        "domain": "智能交通"
    },
    "remote sensing": {
        "title": "Remote Sensing",
        "abbr": "RemoteSens",
        "issn": "2072-4292",
        "cas": "中科院2区",
        "top": False,
        "jcr": "Q1",
        "if_val": 4.2,
        "ccf": "-",
        "domain": "遥感与点云"
    },
    "sensors": {
        "title": "Sensors",
        "abbr": "Sensors",
        "issn": "1424-8220",
        "cas": "中科院3区",
        "top": False,
        "jcr": "Q2",
        "if_val": 3.4,
        "ccf": "-",
        "domain": "传感器"
    },
    "applied sciences": {
        "title": "Applied Sciences",
        "abbr": "ApplSci",
        "issn": "2076-3417",
        "cas": "中科院4区",
        "top": False,
        "jcr": "Q2",
        "if_val": 2.5,
        "ccf": "-",
        "domain": "应用科学"
    }
}

# Build ISSN index for fast exact match
ISSN_INDEX: Dict[str, Dict[str, Any]] = {}
for k, v in BUILT_IN_JOURNALS.items():
    if v.get("issn"):
        ISSN_INDEX[v["issn"].upper()] = v


def normalize_journal_name(name: str) -> str:
    if not name:
        return ""
    s = name.lower().strip()
    s = s.replace("&amp;", "&").replace(" and ", " ")
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


NORMALIZED_INDEX: Dict[str, Dict[str, Any]] = {
    normalize_journal_name(k): v for k, v in BUILT_IN_JOURNALS.items()
}


def format_rank_badge(rank_info: Dict[str, Any]) -> str:
    """Formats rank metadata into a concise badge string like '中科院1区 Top | JCR Q1 | IF: 10.3'."""
    parts = []
    cas = rank_info.get("cas", "")
    if cas and cas != "未知":
        if rank_info.get("top"):
            parts.append(f"{cas} Top")
        else:
            parts.append(cas)
    jcr = rank_info.get("jcr", "")
    if jcr and jcr != "-":
        parts.append(f"JCR {jcr}")
    if_val = rank_info.get("if_val")
    if if_val:
        parts.append(f"IF: {if_val}")
    ccf = rank_info.get("ccf", "")
    if ccf and ccf != "-":
        parts.append(ccf)
    return " | ".join(parts) if parts else "未收录/预印本"


def lookup_journal_rank(journal_name: str = "", issn: str = "", online_fallback: bool = False) -> Dict[str, Any]:
    """
    Looks up journal ranking info by ISSN or journal name.
    Supports conference detection (CVPR, ICCV, NeurIPS, ICML, ICLR, AAAI) and OpenAlex online fallback.
    """
    if issn:
        clean_issn = issn.strip().upper()
        if clean_issn in ISSN_INDEX:
            res = dict(ISSN_INDEX[clean_issn])
            res["badge"] = format_rank_badge(res)
            return res

    if not journal_name:
        return {"cas": "未知", "top": False, "jcr": "-", "if_val": None, "ccf": "-", "abbr": "Paper", "badge": "未知期刊"}

    low = journal_name.lower().strip()

    # Check arXiv / preprints
    if "arxiv" in low or "biorxiv" in low or "medrxiv" in low or "ssrn" in low:
        res = {
            "title": journal_name,
            "abbr": "arXiv",
            "cas": "预印本",
            "top": False,
            "jcr": "-",
            "if_val": None,
            "ccf": "-",
            "domain": "Preprint"
        }
        res["badge"] = "arXiv 预印本"
        return res

    # Check top CS conferences
    ccf_a_confs = [
        ("cvpr", "CVPR", "计算机视觉顶会"),
        ("computer vision and pattern recognition", "CVPR", "计算机视觉顶会"),
        ("iccv", "ICCV", "计算机视觉顶会"),
        ("neurips", "NeurIPS", "机器学习顶会"),
        ("neural information processing systems", "NeurIPS", "机器学习顶会"),
        ("icml", "ICML", "机器学习顶会"),
        ("aaai", "AAAI", "人工智能顶会"),
        ("acl", "ACL", "自然语言处理顶会"),
        ("kdd", "KDD", "数据挖掘顶会"),
    ]
    for kw, abbr, dom in ccf_a_confs:
        if kw in low:
            res = {
                "title": journal_name,
                "abbr": abbr,
                "cas": "顶会",
                "top": True,
                "jcr": "Q1",
                "if_val": None,
                "ccf": "CCF-A",
                "domain": dom
            }
            res["badge"] = f"CCF-A 顶会 ({abbr})"
            return res

    # Exact or normalized lookup
    if low in BUILT_IN_JOURNALS:
        res = dict(BUILT_IN_JOURNALS[low])
        res["badge"] = format_rank_badge(res)
        return res

    norm = normalize_journal_name(journal_name)
    if norm in NORMALIZED_INDEX:
        res = dict(NORMALIZED_INDEX[norm])
        res["badge"] = format_rank_badge(res)
        return res

    # Partial substring match for built-in journals
    for k_norm, info in NORMALIZED_INDEX.items():
        if len(k_norm) > 8 and (k_norm in norm or norm in k_norm):
            res = dict(info)
            res["badge"] = format_rank_badge(res)
            return res

    # Optional OpenAlex source API fallback to estimate Impact Factor (2yr_mean_citedness) & quartile
    if online_fallback:
        try:
            url = f"https://api.openalex.org/sources?search={urllib.parse.quote(journal_name)}&per-page=1"
            req = urllib.request.Request(url, headers={"User-Agent": "JunzanScholarStudio/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                results = data.get("results", [])
                if results:
                    src = results[0]
                    summary = src.get("summary_stats", {}) or {}
                    impact = round(float(summary.get("2yr_mean_citedness", 0.0) or 0.0), 1)
                    h_index = int(summary.get("h_index", 0) or 0)
                    if impact >= 6.0 or h_index >= 130:
                        cas, top, jcr = "中科院1区(估)", True, "Q1"
                    elif impact >= 3.5 or h_index >= 80:
                        cas, top, jcr = "中科院2区(估)", False, "Q1"
                    elif impact >= 2.0 or h_index >= 45:
                        cas, top, jcr = "中科院3区(估)", False, "Q2"
                    elif impact > 0:
                        cas, top, jcr = "中科院4区(估)", False, "Q3"
                    else:
                        cas, top, jcr = "国际期刊", False, "-"

                    words = [w.capitalize() for w in re.findall(r"[a-zA-Z]+", src.get("display_name", journal_name)) if len(w) > 2]
                    abbr = "".join(w[:3] for w in words[:3]) or "Journal"
                    res = {
                        "title": src.get("display_name", journal_name),
                        "abbr": abbr,
                        "issn": src.get("issn_l") or "",
                        "cas": cas,
                        "top": top,
                        "jcr": jcr,
                        "if_val": impact if impact > 0 else None,
                        "ccf": "-",
                        "domain": "OpenAlex 实时测算"
                    }
                    res["badge"] = format_rank_badge(res)
                    return res
        except Exception:
            pass

    words = [w.capitalize() for w in re.findall(r"[a-zA-Z]+", journal_name) if len(w) > 2]
    abbr = "".join(w[:3] for w in words[:3]) or "Journal"
    return {
        "title": journal_name,
        "abbr": abbr,
        "cas": "SCI/学术期刊",
        "top": False,
        "jcr": "-",
        "if_val": None,
        "ccf": "-",
        "badge": "SCI/学术期刊"
    }
