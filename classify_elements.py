# -*- coding: utf-8 -*-
"""从论文题目和作者关键词里认出催化剂材料、元素和用途。

已经分过类的论文固定在 elements_fixed.json 里，不再重新判断，可以直接改那个文件；这里只处理新文章。
"""
import re

ELEMENTS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd "
            "Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi").split()
KNOWN = set(ELEMENTS)

# 反应物、产物、污染物和缩写，不是催化剂
SKIP = re.compile(r"^(CO2|CO|H2|O2|O3|N2|H2O2?|CH4|C2H4|C2H6|C2|C3|C4|C60|CH3OH|NH3|NH4|NO|NO2|NO3|NOx|N2O|H2S|SO2|SO4|PO4|S2O82?|NaCl|NaOH|KOH|HCl|HCHO|"
                  r"OH|ONOO|U|I|II|III|IV|V|VI|VO|OF|BY|IN|ON|NO|CV|PH|SI|UV|PEC|SPS|POPs|BPA|CN|CNO|COF|COFs|HOF|PCN|BP|OS|AS|HER|OER|NH2NH|FeCl4)$")

# 用文字写出来的材料
WORDS = [(re.compile(p, re.I), f) for p, f in [
    (r"half[- ]?metallic carbon nitride|\bC\(CN\)3", "C4N3"), (r"(?<!half-metallic )(?<!half metallic )carbon nitride|\bCNNTs?\b|\b(?-i:PCN)\b(?!-\d)", "C3N4"), (r"black phosph|phosphorene|\b(?-i:BP)\b", "P"), (r"boron nitride", "BN"), (r"graphene|\br?GO\b", "石墨烯"),
    (r"\bMXenes?\b", "Ti3C2"), (r"\bsilver\b(?! ions)", "Ag"), (r"\bgold\b", "Au"), (r"\bcopper\b(?! ions|\(II\) ions)", "Cu"), (r"\bbismuth\b(?! (?:oxy|vanad|tungst|molyb|ferrit|phosph|subcarb))", "Bi"),
    (r"\bcobalt\b", "Co"), (r"\bnickel\b", "Ni"), (r"\biron\b", "Fe"), (r"\bplatinum\b", "Pt"), (r"\bpalladium\b", "Pd"), (r"\bruthenium\b", "Ru"), (r"\biridium\b", "Ir"), (r"\brhodium\b", "Rh"),
    (r"\bcerium\b|\bceria\b", "CeO2"), (r"titanium dioxide|titania", "TiO2"), (r"molybdenum di?sul(?:f|ph)ide", "MoS2"), (r"zinc oxide", "ZnO"), (r"tungsten (?:tri)?oxide", "WO3"),
    (r"hematite", "Fe2O3"), (r"cadmium sul(?:f|ph)ide", "CdS"), (r"zirconia\b", "ZrO2"), (r"\balumina\b", "Al2O3"), (r"tantalum nitride", "Ta3N5"), (r"bismuth vanadate", "BiVO4"), (r"bismuth tungstate", "Bi2WO6"),
    (r"bismuth molybdate", "Bi2MoO6"), (r"bismuth oxyhalide|BiOX\b", "BiOX"), (r"bismuth oxybromide", "BiOBr"), (r"bismuth oxychloride", "BiOCl"), (r"bismuth oxyiodide", "BiOI"),
    (r"\berbium\b", "Er"), (r"\bindium\b", "In"), (r"\bgadolinium\b", "Gd"), (r"\blanthanum\b", "La"), (r"\bniobium\b", "Nb"), (r"\btantalum\b", "Ta"), (r"\bmanganese\b", "Mn"), (r"\bmolybdenum\b", "Mo"),
    (r"\btungsten\b", "W"), (r"\bvanadium\b", "V"), (r"\bzinc\b", "Zn"), (r"\bcadmium\b", "Cd"), (r"\bantimony\b", "Sb"), (r"\byttrium\b", "Y"), (r"\beuropium\b", "Eu"), (r"\bsamarium\b", "Sm"), (r"\bneodymium\b", "Nd"),
    (r"\bytterbium\b", "Yb"), (r"\bstrontium\b", "Sr"), (r"\bgallium\b", "Ga"), (r"\bgermanium\b", "Ge"), (r"\blithium\b|\bLi-S\b", "Li"),
    (r"\bcovalent organic framework|\bCOFs?\b", "COF"), (r"\bmetal[- ]organic framework|\bMOFs?\b", "MOF"), (r"\bionic liquids?\b", "离子液体"),
]]
# “氮掺杂”“N-doped”“P, O modified”这类写法只记元素，不当成材料
DOPE = [("N", "nitrogen"), ("S", "sul(?:f|ph)ur"), ("P", "phosphorus"), ("B", "boron"), ("O", "oxygen"), ("C", "carbon"), ("F", "fluorine"), ("Cl", "chlorine"), ("Br", "bromine"), ("I", "iodine"), ("Se", "selenium"),
        ("Na", "sodium"), ("K", "potassium"), ("Li", "lithium"), ("Ca", "calcium"), ("Mg", "magnesium"), ("Sn", "tin"), ("Si", "silicon")]
SPECIAL = {"石墨烯": ["C"], "BiOX": ["Bi", "O"], "AgX": ["Ag"], "COF": ["C"], "MOF": [], "离子液体": []}
# 不带数字也能认的化学式；其他不带数字的大写组合多半是缩写
BARE = re.compile(r"^(BiO(?:Br|Cl|I)|BN|BCN|CdS|CdSe|CdTe|ZnO|ZnS|ZnSe|CuO|CuS|NiO|NiS|CoO|CoS|CoP|CoN|NiP|FeS|FeP|AgBr|AgCl|AgI|PbS|InP|SnS|TiC|TiN|"
                  r"(?:Pd|Pt|Au|Ag|Cu|Ni|Co|Fe|Mo|Ti|Ru|Ir|Rh|Cd|Cr|Sb|Bi|Zn|Mn|V|W|In|Sn){2,4})$")
SINGLE = re.compile(r"^(Ag|Au|Pt|Pd|Cu|Fe|Co|Ni|Bi|Ru|Ir|Rh|Zn|Ce|Mn|Sn|Mo|Ti|Nb|Ta|La|Gd|Er|Eu|Sm|Nd|Yb|Zr|Sb|Li)$")
SUBSCRIPTS = "₀₁₂₃₄₅₆₇₈₉"


def plain(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    s = re.sub("[₀-₉]", lambda m: str(SUBSCRIPTS.index(m[0])), s)
    return re.sub("[‐-―−]", "-", s.replace("&amp;", "&").replace("ﬁ", "fi")).replace("Ti-3C2", "Ti3C2")


def parse(f):
    """化学式 → 元素；不是化学式返回 None"""
    t = re.sub(r"\(([^)]+)\)\d*", r"\1", f)
    q = re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", t)
    if not q or "".join(a + b for a, b in q) != t or any(a not in KNOWN for a, _ in q):
        return None
    return list(dict.fromkeys(a for a, _ in q))


def _join(s):
    """“ZnIn 2 S 4”这种下标被空格拆开的写法先拼回去"""
    def f(m):
        x = m[0].replace(" ", "")
        e = parse(x)
        return x if e and len(e) > 1 and not re.match(r"(OF|BY|IN|ON|CO|NO)\d", x) else m[0]
    return re.sub(r"\b[A-Z][A-Za-z]* \d+(?: ?[A-Z][a-z]?(?: \d+)?)*(?![a-z]|-[A-Za-z])", f, s)


def materials(text):
    t = re.sub(r"\bCo-?(?=[Cc]atalyst|[Dd]ecorat|[Mm]odif|[Pp]olymer|[Aa]dsor|[Ee]xist)", "co", text)  # Co-catalyst 是“助催化剂”，不是钴
    t = re.sub(r"(of|for|trace)( \w+)? (copper|iron|silver|Cu|Fe|Ag)( ?\(I+\)|\d?\+)? ions?", "", _join(plain(t)), flags=re.I)
    out, extra = {}, []
    for rx, f in WORDS:
        if rx.search(t):
            out[f] = SPECIAL.get(f) if f in SPECIAL else parse(f)
    for w in re.findall(r"[A-Za-z][A-Za-z0-9().]*", t):
        f = w.rstrip(".")
        if f.count("(") != f.count(")"):
            f = re.sub(r"[()].*$", "", f)
        if not f or SKIP.match(f) or re.search(r"\((I|II|III|IV|V|VI|\d|CN)\)", f):
            continue
        if f in SPECIAL:
            out[f] = SPECIAL[f]
            continue
        e = parse(f)
        if not e:
            continue
        if len(e) == 1:
            if not SINGLE.match(f):
                continue
        elif not re.search(r"\d", f) and not BARE.match(f):
            continue
        out[f] = e
    for sym, name in DOPE:
        if re.search(rf"(?<![A-Za-z]){sym}(?:[,/] ?[A-Z][a-z]?)*[- ]?(?:co)?-?(?:doped|doping|modified|dopant|substituted)\b|\b(?i:{name})[- ](?i:(?:self-?|co-?)?(?:doped|doping|modified|dopant|rich|incorporat\w+|substitut\w+))|(?i:(?:doped|modified|doping) (?:with|of|by) {name}\b)", t):
            extra.append(sym)
    # 碳点、碳纳米管只记碳元素
    if re.search(r"\b(?i:carbon (?:quantum )?dots?|carbon nanotubes?|nanocarbons?|biomass carbon|porous carbon)\b|\bCQDs?\b|\b(?:MW|SW)?CNTs?\b", t):
        extra.append("C")
    # “Al-doped”“Mg-loaded”：金属符号加掺杂、负载、修饰
    for sym in re.findall(r"(?<![A-Za-z\d])([A-Z][a-z]?)[- ](?:doped|loaded|modified|deposited|decorated|incorporated|dopant)\b", t):
        if sym in KNOWN and sym not in ("I", "As", "In", "No", "He", "Co"):
            extra.append(sym)
    return out, extra


USES = [("h2", "制氢", r"hydrogen (evolution|production|generation)|h2[- ](evolution|production|generation)|water[- ]splitting|\bHER\b|water reduction|solar hydrogen|(production|evolution|generation) of (hydrogen|h2)\b"),
        ("o2", "水氧化析氧", r"oxygen evolution|o2 evolution|\bOER\b|water oxidation|oxygen production"),
        ("co2", "二氧化碳转化", r"co2[- ](photo|electro)?-?(reduc|conver|methan|fixation|activation|cycloadd|hydrogenat|electrol)|carbon dioxide (reduc|conver|photoreduc|electroreduc)|reduction of (co2|carbon dioxide)|co2rr|co2.{0,60}(reduction|electroreduction|photoreduction|conversion|electrolysis|to c2)|(conversion|electrolysis|reducing|utilization|transformation) (of|for) (diluted |atmospheric )?co2"),
        ("env", "污染物降解", r"degrad|pollutant|contaminant|wastewater|\bdyes?\b|antibiotic|tetracycline|ciprofloxacin|bisphenol|rhodamine|methyl(ene)? (blue|orange)|decontamin|mineraliz|purification|cr\(vi\)|mercury|\bvocs?\b|\bno removal|chlorophenol"),
        ("bac", "杀菌消毒", r"antibacterial|antibacterium|bacteri(a|cid)|disinfect|steriliz|e\. ?coli|inactivation"),
        ("h2o2", "制过氧化氢", r"(h2o2|hydrogen peroxide) (production|evolution|generation|synthesis)|(production|synthesis|generation|photosynthesis) of (h2o2|hydrogen peroxide)"),
        ("n2", "固氮", r"nitrogen (fixation|reduction)|n2 (fixation|reduction)|ammonia synthesis|\bNRR\b"),
        ("sense", "光电传感", r"sensor|sensing|aptasens|immunosens|biosens|detection of|determination of"),
        ("desulf", "燃料脱硫", r"desulfuri[sz]|dibenzothiophene"),
        ("pv", "太阳能电池", r"solar cells?\b|photovoltaic|hole transport"),
        ("store", "电池和电容", r"batter(y|ies)|supercapacit|oxygen reduction|\bORR\b|fuel cell")]


def classify(title, keywords=(), abstract=""):
    main = plain(" ; ".join([title, *keywords]))
    mats, extra = materials(main)
    els = {e for v in mats.values() for e in (v or [])} | set(extra)
    use = [k for k, _, rx in USES if re.search(rx, main, re.I)]
    if not use and abstract:
        use = [k for k, _, rx in USES if re.search(rx, plain(abstract), re.I)]
    return {"mats": list(mats), "els": [e for e in ELEMENTS if e in els], "use": use}
