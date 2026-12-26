"""
教学用种子图：对应 data/docs 的理想抽取结果。

真实 GraphRAG 会用 LLM 从 TextUnit 抽出实体和关系。
本实验先用人工对齐的种子图，保证离线可复现，把注意力放在：
索引产物长什么样、Local Search 如何沿边扩展、和向量检索差在哪里。
"""
from __future__ import annotations

# 每个 TextUnit 对应一篇样例文档，便于对照原文。
TEXT_UNITS = [
    {
        "id": "tu_org",
        "source": "01_组织架构.txt",
        "text": (
            "星河科技设有差旅产品部、采购部和财务部。"
            "王芳是差旅产品部经理。李雷是差旅产品部工程师，向王芳汇报，负责星河差旅系统。"
            "赵敏是采购部经理。陈晨是财务部审核专员，负责差旅报销单据复核。"
        ),
    },
    {
        "id": "tu_sys",
        "source": "02_系统与供应商.txt",
        "text": (
            "星河差旅系统提供出差申请、酒店查询和行程同步。"
            "酒店库存接口由云栈科技提供，合同 HT-2024-09。"
            "途安信息是备用供应商。系统负责人是李雷；供应商切换要走采购流程。"
        ),
    },
    {
        "id": "tu_inc",
        "source": "03_故障记录.txt",
        "text": (
            "INC-2026-1220：星河差旅系统酒店查询失败。"
            "根因是云栈科技接口证书过期。临时方案是切换到途安信息。"
            "切换供应商属于紧急采购，不能只由系统负责人自行决定。"
        ),
    },
    {
        "id": "tu_proc",
        "source": "04_采购政策.txt",
        "text": (
            "紧急采购：核心系统中断时，允许先启用备用供应商，但必须由采购部经理批准。"
            "赵敏作为采购部经理，是紧急采购的批准人。合同变更需法务会签。"
        ),
    },
    {
        "id": "tu_travel",
        "source": "05_差旅报销.txt",
        "text": (
            "一线城市住宿每晚上限 600 元，其他城市上限 400 元。"
            "餐饮补助：早餐 30、午餐 50、晚餐 50。报销需在 7 个工作日内提交。"
            "陈晨负责复核报销单据。"
        ),
    },
]

ENTITIES = [
    {"id": "e_xinghe", "title": "星河科技", "type": "ORG", "aliases": [], "description": "本批内部资料所属公司。", "text_unit_ids": ["tu_org"]},
    {"id": "e_travel_dept", "title": "差旅产品部", "type": "ORG", "aliases": [], "description": "负责差旅产品线的部门。", "text_unit_ids": ["tu_org"]},
    {"id": "e_proc_dept", "title": "采购部", "type": "ORG", "aliases": [], "description": "负责供应商、合同与采购流程的部门。", "text_unit_ids": ["tu_org", "tu_sys", "tu_proc"]},
    {"id": "e_fin_dept", "title": "财务部", "type": "ORG", "aliases": [], "description": "负责报销审核的部门。", "text_unit_ids": ["tu_org"]},
    {"id": "e_wangfang", "title": "王芳", "type": "PERSON", "aliases": [], "description": "差旅产品部经理。", "text_unit_ids": ["tu_org"]},
    {"id": "e_lilei", "title": "李雷", "type": "PERSON", "aliases": [], "description": "差旅产品部工程师，星河差旅系统负责人，向王芳汇报。", "text_unit_ids": ["tu_org", "tu_sys"]},
    {"id": "e_zhaomin", "title": "赵敏", "type": "PERSON", "aliases": [], "description": "采购部经理，紧急采购批准人。", "text_unit_ids": ["tu_org", "tu_proc"]},
    {"id": "e_chenchen", "title": "陈晨", "type": "PERSON", "aliases": [], "description": "财务部审核专员，复核差旅报销单据。", "text_unit_ids": ["tu_org", "tu_travel"]},
    {"id": "e_sys", "title": "星河差旅系统", "type": "SYSTEM", "aliases": ["差旅系统"], "description": "员工出差申请、酒店查询和行程同步系统。", "text_unit_ids": ["tu_org", "tu_sys", "tu_inc"]},
    {"id": "e_yunzhan", "title": "云栈科技", "type": "VENDOR", "aliases": ["云栈"], "description": "当前酒店库存接口供应商，合同 HT-2024-09。", "text_unit_ids": ["tu_sys", "tu_inc"]},
    {"id": "e_tuan", "title": "途安信息", "type": "VENDOR", "aliases": ["途安"], "description": "酒店库存接口的备用供应商。", "text_unit_ids": ["tu_sys", "tu_inc"]},
    {"id": "e_contract", "title": "HT-2024-09", "type": "CONTRACT", "aliases": [], "description": "云栈科技酒店库存接口合同，2026-12-31 到期。", "text_unit_ids": ["tu_sys"]},
    {"id": "e_incident", "title": "酒店查询失败", "type": "EVENT", "aliases": ["INC-2026-1220", "酒店查询故障"], "description": "2026-12-20 星河差旅系统无法检索一线城市酒店库存。", "text_unit_ids": ["tu_inc"]},
    {"id": "e_urgent", "title": "紧急采购", "type": "POLICY", "aliases": [], "description": "核心系统中断时可先启用备用供应商，但必须由采购部经理批准。", "text_unit_ids": ["tu_inc", "tu_proc"]},
    {"id": "e_hotel_cap", "title": "一线城市住宿上限", "type": "POLICY", "aliases": ["一线城市酒店", "住宿上限", "一线城市住宿"], "description": "一线城市住宿每晚上限 600 元。", "text_unit_ids": ["tu_travel"]},
]

RELATIONSHIPS = [
    {"id": "r01", "source": "e_xinghe", "target": "e_travel_dept", "rel": "设有", "description": "星河科技设有差旅产品部。", "text_unit_ids": ["tu_org"]},
    {"id": "r02", "source": "e_xinghe", "target": "e_proc_dept", "rel": "设有", "description": "星河科技设有采购部。", "text_unit_ids": ["tu_org"]},
    {"id": "r03", "source": "e_xinghe", "target": "e_fin_dept", "rel": "设有", "description": "星河科技设有财务部。", "text_unit_ids": ["tu_org"]},
    {"id": "r04", "source": "e_wangfang", "target": "e_travel_dept", "rel": "经理", "description": "王芳是差旅产品部经理。", "text_unit_ids": ["tu_org"]},
    {"id": "r05", "source": "e_lilei", "target": "e_travel_dept", "rel": "属于", "description": "李雷是差旅产品部工程师。", "text_unit_ids": ["tu_org"]},
    {"id": "r06", "source": "e_lilei", "target": "e_wangfang", "rel": "汇报给", "description": "李雷向王芳汇报。", "text_unit_ids": ["tu_org"]},
    {"id": "r07", "source": "e_lilei", "target": "e_sys", "rel": "负责", "description": "李雷负责星河差旅系统。", "text_unit_ids": ["tu_org", "tu_sys"]},
    {"id": "r08", "source": "e_zhaomin", "target": "e_proc_dept", "rel": "经理", "description": "赵敏是采购部经理。", "text_unit_ids": ["tu_org", "tu_proc"]},
    {"id": "r09", "source": "e_chenchen", "target": "e_fin_dept", "rel": "属于", "description": "陈晨是财务部审核专员。", "text_unit_ids": ["tu_org"]},
    {"id": "r10", "source": "e_sys", "target": "e_yunzhan", "rel": "当前供应商", "description": "酒店库存接口目前由云栈科技提供。", "text_unit_ids": ["tu_sys"]},
    {"id": "r11", "source": "e_sys", "target": "e_tuan", "rel": "备用供应商", "description": "途安信息可作为酒店库存接口的切换对象。", "text_unit_ids": ["tu_sys", "tu_inc"]},
    {"id": "r12", "source": "e_yunzhan", "target": "e_contract", "rel": "签署", "description": "云栈科技合同编号 HT-2024-09。", "text_unit_ids": ["tu_sys"]},
    {"id": "r13", "source": "e_incident", "target": "e_sys", "rel": "发生于", "description": "酒店查询失败发生在星河差旅系统。", "text_unit_ids": ["tu_inc"]},
    {"id": "r14", "source": "e_incident", "target": "e_yunzhan", "rel": "根因", "description": "根因是云栈科技接口证书过期。", "text_unit_ids": ["tu_inc"]},
    {"id": "r15", "source": "e_incident", "target": "e_tuan", "rel": "临时方案", "description": "临时方案是切换到途安信息。", "text_unit_ids": ["tu_inc"]},
    {"id": "r16", "source": "e_incident", "target": "e_urgent", "rel": "触发", "description": "切换供应商属于紧急采购。", "text_unit_ids": ["tu_inc"]},
    {"id": "r17", "source": "e_urgent", "target": "e_zhaomin", "rel": "批准人", "description": "紧急采购由采购部经理赵敏批准。", "text_unit_ids": ["tu_proc"]},
    {"id": "r18", "source": "e_urgent", "target": "e_proc_dept", "rel": "归口", "description": "紧急采购由采购部经理批准。", "text_unit_ids": ["tu_proc"]},
    {"id": "r19", "source": "e_hotel_cap", "target": "e_chenchen", "rel": "复核人", "description": "陈晨复核住宿等报销标准。", "text_unit_ids": ["tu_travel"]},
    {"id": "r20", "source": "e_sys", "target": "e_proc_dept", "rel": "采购流程", "description": "供应商切换要走采购流程。", "text_unit_ids": ["tu_sys"]},
]

# 教学用社区：按主题手工划分，对应 GraphRAG 里 Leiden 聚类后的社区。
COMMUNITIES = [
    {
        "id": "c_org",
        "title": "组织与人员",
        "level": 0,
        "entity_ids": ["e_xinghe", "e_travel_dept", "e_proc_dept", "e_fin_dept", "e_wangfang", "e_lilei", "e_zhaomin", "e_chenchen"],
        "report": "星河科技下设差旅产品部、采购部和财务部。王芳管理差旅产品部，李雷负责系统并向王芳汇报。赵敏管理采购部，陈晨负责财务复核。",
    },
    {
        "id": "c_sys",
        "title": "系统与供应商",
        "level": 0,
        "entity_ids": ["e_sys", "e_yunzhan", "e_tuan", "e_contract", "e_lilei", "e_proc_dept"],
        "report": "星河差旅系统的酒店库存接口当前由云栈科技提供，合同 HT-2024-09。途安信息是备用供应商。李雷负责技术切换，供应商切换需走采购流程。",
    },
    {
        "id": "c_inc",
        "title": "故障与处置",
        "level": 0,
        "entity_ids": ["e_incident", "e_sys", "e_yunzhan", "e_tuan", "e_urgent"],
        "report": "INC-2026-1220 中，星河差旅系统酒店查询失败，根因是云栈科技证书过期，临时方案是切换到途安信息。该切换属于紧急采购。",
    },
    {
        "id": "c_policy",
        "title": "制度与审批",
        "level": 0,
        "entity_ids": ["e_urgent", "e_zhaomin", "e_proc_dept", "e_hotel_cap", "e_chenchen"],
        "report": "紧急采购须由采购部经理赵敏批准。一线城市住宿每晚上限 600 元，报销单据由陈晨复核。",
    },
]
