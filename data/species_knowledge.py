"""实蝇种类知识库

参考来源：中国农业大学农业昆虫学、海关检疫实蝇鉴定手册、FAO/IAEA 实蝇防控指南
"""

SPECIES_KNOWLEDGE = {
    "瓜实蝇": {
        "scientific_name": "Bactrocera cucurbitae",
        "common_names": ["melon fly", "瓜蝇", "葫芦实蝇"],
        "description": "成虫体长6-8mm，翅透明有褐色斑纹，中胸背板有黄色纵带。幼虫蛆状，体长8-10mm。蛹为围蛹，黄褐色，长约5mm。雌虫产卵于幼果皮下，每孔产卵数粒至数十粒。",
        "habitat": "广泛分布于亚洲热带和亚热带地区，包括中国南方各省、东南亚、印度、非洲及太平洋岛屿。适生温度25-30°C。",
        "host_plants": "主要为害葫芦科作物：黄瓜、南瓜、冬瓜、丝瓜、苦瓜、西瓜、甜瓜等，也可为害番茄、辣椒、豆类等。",
        "damage_symptoms": "幼虫蛀食果实内部，造成果实腐烂、脱落。受害果表面可见产卵孔，切开后可见幼虫和蛀道。严重时果实损失率可达50%-80%。",
        "control_measures": "1. 套袋防护：幼果期套袋，阻隔成虫产卵\n2. 性诱剂诱杀：使用Cue-lure诱芯配合诱捕器\n3. 清除虫果：及时摘除受害果并深埋处理\n4. 化学防治：果实发育期喷施高效低毒农药\n5. 生物防治：释放不育雄虫（SIT技术）",
        "threat_level": "high",
    },
    "柑橘大实蝇": {
        "scientific_name": "Bactrocera minax",
        "common_names": ["Chinese citrus fly", "橘大实蝇", "柑蛆"],
        "description": "成虫体长10-13mm，体黄褐色，翅透明有褐色斑纹。幼虫体长14-18mm，乳白色。蛹为围蛹，黄褐色。一年发生1代，以蛹在土壤中越冬。",
        "habitat": "分布于中国长江流域及以南柑橘产区，包括四川、重庆、湖北、湖南、贵州、云南等地。",
        "host_plants": "专性为害柑橘属植物：甜橙、脐橙、柚子、橘子、柠檬、枸橼等。",
        "damage_symptoms": "幼虫蛀食柑橘果肉，造成果实内部腐烂和早期落果。受害果在未成熟时即变黄脱落，俗称「蛆柑」。严重发生区果实受害率可达30%-80%。",
        "control_measures": "1. 成虫诱杀：使用蛋白诱饵或糖醋液诱杀成虫\n2. 地面处理：成虫羽化期地面喷施农药\n3. 果实套袋：经济价值高的品种可套袋\n4. 落果处理：收集落地果深埋或水煮\n5. 检疫防控：疫区柑橘禁止外运",
        "threat_level": "high",
    },
    "橘小实蝇": {
        "scientific_name": "Bactrocera dorsalis",
        "common_names": ["Oriental fruit fly", "东方果实蝇", "果蛆"],
        "description": "成虫体长7-8mm，胸背黄褐色到黑褐色，具有2条黄色纵条纹。腹部黄色到橙褐色，有T形黑斑。幼虫蛆状，成熟幼虫体长约10mm。一年可发生3-10代。",
        "habitat": "原产于东南亚，现已扩散至亚洲、非洲、美洲、大洋洲等多个国家和地区。在中国分布于南方各省区，近年有北扩趋势。",
        "host_plants": "寄主范围极广，可危害250余种植物。主要为害芒果、番石榴、杨桃、莲雾、枇杷、桃、梨、苹果、枣、番荔枝等多种热带和亚热带水果。",
        "damage_symptoms": "雌虫产卵于果皮下，孵化后幼虫取食果肉，造成果实腐烂、软化、落果。受害果表面有产卵痕迹，内部变褐腐烂。是世界上最重要的农业害虫之一。",
        "control_measures": "1. 甲基丁香酚诱杀雄虫\n2. 蛋白诱饵诱杀雌雄成虫\n3. 果实套袋\n4. 清除虫落果\n5. 释放不育雄虫（SIT）\n6. 化学防治：使用阿维菌素、多杀菌素等\n7. 检疫措施：疫区水果需经检疫处理",
        "threat_level": "high",
    },
    "南亚果实蝇": {
        "scientific_name": "Bactrocera tau",
        "common_names": ["pumpkin fruit fly", "南瓜实蝇"],
        "description": "成虫体长7-9mm，体色黄褐色。胸部有3条黄色纵带，腹部黄褐色。翅透明，前缘有褐色带。幼虫体长约9mm。形态与瓜实蝇相似，可通过翅脉特征区分。",
        "habitat": "分布于中国南方、东南亚、南亚等地区。在中国分布于云南、广西、广东、海南、福建等地。",
        "host_plants": "主要为害葫芦科作物（南瓜、黄瓜、丝瓜等），也可为害番茄、茄子等茄科作物。",
        "damage_symptoms": "幼虫在果实内部取食，造成腐烂和落果。症状与瓜实蝇为害相似。",
        "control_measures": "1. Cue-lure诱杀雄虫\n2. 果实套袋\n3. 清除虫果\n4. 性诱剂大量诱杀\n5. 合理轮作，避开高发季节",
        "threat_level": "medium",
    },
    "地中海实蝇": {
        "scientific_name": "Ceratitis capitata",
        "common_names": ["Mediterranean fruit fly", "Medfly", "地中海果蝇"],
        "description": "成虫体长4-5mm，体色鲜艳。胸部黑色有白色斑点，腹部黄色有两条银灰色横带。翅透明，有三条黄褐色横带。雌虫产卵管突出。幼虫体长7-9mm。",
        "habitat": "原产于非洲撒哈拉以南地区，现已扩散至欧洲南部、中东、中南美洲、澳大利亚西部、夏威夷等地。中国尚未有稳定种群，为重要检疫性害虫。",
        "host_plants": "寄主范围极广，可危害300余种植物。主要包括柑橘类、桃、李、杏、苹果、梨、葡萄、咖啡、辣椒等多种水果和蔬菜。",
        "damage_symptoms": "雌虫产卵于果皮下，幼虫取食果肉造成腐烂和落果。是全球最重要的农业害虫之一，许多国家将其列为头号检疫对象。",
        "control_measures": "1. 严格检疫：入境水果需经检疫处理\n2. 性诱剂监测和诱杀\n3. SIT不育技术：大规模释放不育雄虫\n4. 化学防治：蛋白诱饵+农药喷洒\n5. 生物防治：寄生蜂释放",
        "threat_level": "high",
    },
    "番石榴实蝇": {
        "scientific_name": "Bactrocera correcta",
        "common_names": ["guava fruit fly", "番石榴果蝇"],
        "description": "成虫体长6-8mm，胸部红褐色，有两条黄色纵带。腹部黄褐色。幼虫体长约8mm。与橘小实蝇形态相似。",
        "habitat": "分布于南亚、东南亚。在中国分布于云南、广西等边境地区，有传入扩散风险。",
        "host_plants": "主要为害番石榴、芒果、莲雾、桃、枣等热带水果。",
        "damage_symptoms": "幼虫在果实内部取食，导致果实腐烂脱落。症状与橘小实蝇类似。",
        "control_measures": "1. 甲基丁香酚诱杀雄虫\n2. 果实套袋\n3. 清除虫果\n4. 检疫监测\n5. 化学防治",
        "threat_level": "medium",
    },
    "蜜柑大实蝇": {
        "scientific_name": "Bactrocera tsuneonis",
        "common_names": ["Japanese orange fly", "蜜柑实蝇"],
        "description": "成虫体长11-14mm，体色黄褐色。翅透明，前缘有褐色斑纹。幼虫体长15-18mm，乳白色。一年发生1代。",
        "habitat": "分布于日本、中国（台湾、四川、云南等地）。",
        "host_plants": "专性为害柑橘类植物，以蜜柑、柑橘为主。",
        "damage_symptoms": "幼虫蛀食柑橘果实，引起落果。症状与柑橘大实蝇相似，但成虫形态和发生期有差异。",
        "control_measures": "1. 成虫诱杀\n2. 落果处理\n3. 套袋保护\n4. 检疫防控",
        "threat_level": "medium",
    },
    "具条实蝇": {
        "scientific_name": "Bactrocera scutellata",
        "common_names": ["striped fruit fly", "Scutellata fruit fly"],
        "description": "成虫体长7-9mm，体色黄褐色至黑褐色。中胸背板有3条黑色纵带，小盾片黄色。翅透明，前缘有褐色带。腹部黄褐色，第3-5背板各有黑色横带。幼虫蛆状，体长约8-10mm。",
        "habitat": "分布于中国（长江流域及以南地区）、日本、朝鲜半岛。在中国分布于四川、重庆、湖北、湖南、贵州、云南、广西等地。",
        "host_plants": "主要为害葫芦科植物（南瓜、黄瓜、冬瓜等），也可为害番茄、辣椒等。",
        "damage_symptoms": "幼虫蛀食果实内部，造成腐烂和落果。受害果表面可见产卵孔，切开可见幼虫和蛀道。",
        "control_measures": "1. Cue-lure诱杀雄虫\n2. 果实套袋\n3. 清除虫果\n4. 化学防治：果实发育期喷施高效低毒农药\n5. 生物防治：释放不育雄虫",
        "threat_level": "medium",
    },
    "三点实蝇": {
        "scientific_name": "Dacus trimacula",
        "common_names": ["three-spot fruit fly", "三斑实蝇"],
        "description": "成虫体长6-8mm，体色红褐色。中胸背板有3个明显的暗色斑点，这是本种的重要鉴别特征。翅透明，前缘有淡褐色带。腹部红褐色，各背板后缘有暗色横带。幼虫蛆状，体长约7-9mm。",
        "habitat": "分布于东南亚、南亚地区。在中国分布于云南、广西、海南等热带地区。",
        "host_plants": "主要为害葫芦科作物（黄瓜、南瓜、丝瓜等），偶尔为害番茄、茄子等茄科作物。",
        "damage_symptoms": "幼虫在果实内部蛀食，造成果实腐烂和落果。受害果表面有产卵痕迹，切开可见幼虫。为害症状与瓜实蝇相似，但发生量通常较少。",
        "control_measures": "1. Cue-lure诱杀雄虫\n2. 果实套袋保护\n3. 清除受害果和落果\n4. 化学防治：必要时喷施低毒农药\n5. 加强检疫监测，防止扩散",
        "threat_level": "low",
    },
    "未识别到实蝇": {
        "scientific_name": "",
        "common_names": [],
        "description": "",
        "habitat": "",
        "host_plants": "",
        "damage_symptoms": "",
        "control_measures": "",
        "threat_level": "",
    },
}


def get_all_species():
    """Return all known fruit fly species names (Chinese common names)."""
    return [name for name in SPECIES_KNOWLEDGE if name != "未识别到实蝇"]


def get_knowledge(species_name: str):
    """Look up knowledge entry by Chinese name. Returns dict or None."""
    return SPECIES_KNOWLEDGE.get(species_name)


# 学名 -> 中文名 映射（用于模型输出的英文名匹配）
SCIENTIFIC_TO_CHINESE = {
    info["scientific_name"]: chinese_name
    for chinese_name, info in SPECIES_KNOWLEDGE.items()
    if info.get("scientific_name")
}
