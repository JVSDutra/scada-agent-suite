"""Gera intercâmbio CE textual a partir do ST, YAML e um XEF M340 exportado.

Uso: python gerar_importacao_ce.py --base-xef BASE.xef --saida PASTA
O resultado preserva a bomba e adiciona o tanque na mesma MAST de 100 ms.
Não conecta, não compila e não transfere aplicações.
"""
from __future__ import annotations

import argparse
import copy
import re
from pathlib import Path

import yaml
from xml.etree import ElementTree as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def generate(base: Path, output: Path) -> dict[str, Path]:
    output.mkdir(parents=True, exist_ok=True)
    source = (HERE / "tanque_dfb.st").read_text(encoding="utf-8")
    dfb_root = E.Element("FBExchangeFile")
    E.SubElement(dfb_root, "fileHeader", company="MilpaTec", product="Control Expert V16.2",
                 dateTime="date_and_time#2026-12-7-0:0:0", content="Derived Function Blocks source file",
                 DTDVersion="41")
    E.SubElement(dfb_root, "contentHeader", name="TANQUE_PID", version="0.1")
    fb = E.SubElement(dfb_root, "FBSource", nameOfFBType="TANQUE_PID", version="0.1")
    for block, container in (("VAR_INPUT", "inputParameters"), ("VAR_OUTPUT", "outputParameters"),
                             ("VAR", "privateLocalVariables")):
        declaration = re.search(r"^" + block + r"\s*\n(.*?)END_VAR", source, re.M | re.S)
        group = E.SubElement(fb, container)
        for pin, (name, typ, init) in enumerate(re.findall(r"(\w+)\s*:\s*(\w+)(?:\s*:=\s*([^;]+))?;", declaration[1]), 1):
            variable = E.SubElement(group, "variables", name=name, typeName=typ)
            if container != "privateLocalVariables":
                E.SubElement(variable, "attribute", name="PositionPin", value=str(pin))
            if init:
                E.SubElement(variable, "variableInit", value=init.strip())
    body = source.split("END_VAR", 3)[3].split("END_FUNCTION_BLOCK")[0].strip()
    E.SubElement(E.SubElement(fb, "FBProgram", name="Controle"), "STSource").text = body

    project = E.parse(str(base))
    root = project.getroot()
    if root.tag != "FEFExchangeFile":
        raise ValueError("A base deve ser um projeto XEF exportado pelo CE")
    task = root.find("logicConf/resource/taskDesc[@task='MAST']")
    if task is None or root.find("FBSource[@nameOfFBType='TANQUE_PID']") is not None:
        raise ValueError("Base sem MAST ou já contém TANQUE_PID; use uma exportação da bomba")
    task.set("taskType", "periodic")
    task.set("valueType", "100")
    E.SubElement(task, "sectionDesc", name="TanqueControl", SectionOrder="2")
    # Inserir antes de animationTable/settings, respeitando a ordem do schema CE.
    insert_at = next((i for i, e in enumerate(root) if e.tag in ("animationTable", "IOScreen", "Documentation", "settings")), len(root))
    root.insert(insert_at, copy.deepcopy(fb))
    ddt = E.parse(HERE / "tanque_ddt.xdd").find("DDTSource")
    if ddt is not None:
        root.insert(insert_at, copy.deepcopy(ddt))
    data = root.find("dataBlock")
    if data is None:
        data = E.Element("dataBlock")
        root.insert(insert_at, data)
    existing = {v.get("name") for v in data.findall("variables")}
    canonical = yaml.safe_load((ROOT / "Software/sync/tags_canonical.yaml").read_text(encoding="utf-8"))
    for tag in canonical["tags"]:
        if not tag["name_ce"].startswith("Tanque01_") or tag["name_ce"] in existing:
            continue
        variable = E.SubElement(data, "variables", name=tag["name_ce"],
                                typeName="EBOOL" if tag["iec_type"] == "BOOL" else tag["iec_type"],
                                topologicalAddress=tag["ce_address"])
        if tag["name_ce"] in ("Tanque01_Kp", "Tanque01_Ki"):
            E.SubElement(variable, "variableInit", value="2.0" if tag["name_ce"].endswith("_Kp") else "0.1")
    for name, typ in (("CtrlTanque01", "TANQUE_PID"), ("Tanque01_MVInterna", "REAL"),
                      ("Tanque01_AlarmeInterno", "INT")):
        E.SubElement(data, "variables", name=name, typeName=typ)
    program = E.Element("program")
    E.SubElement(program, "identProgram", name="TanqueControl", type="section", task="MAST", SectionOrder="2")
    E.SubElement(program, "STSource").text = (
        "CtrlTanque01(PV := Tanque01_NivelPV, SP := Tanque01_NivelSP,\n"
        " Auto := Tanque01_ModoAuto, Manual := Tanque01_ValvulaMV,\n"
        " Kp := Tanque01_Kp, Ki := Tanque01_Ki, Kd := 0.0,\n"
        " MV => Tanque01_MVInterna, AlarmeWord => Tanque01_AlarmeInterno);\n"
        "Tanque01_ValvulaMV := Tanque01_MVInterna;\n"
        "Tanque01_AlarmeWord := Tanque01_AlarmeInterno;\n")
    root.insert(insert_at, program)
    paths = {"dfb": output / "tanque_pid.xdb", "projeto": output / "bomba_tanque_100ms.xef"}
    for key, tree in (("dfb", E.ElementTree(dfb_root)), ("projeto", project)):
        E.indent(tree, space="  ")
        tree.write(str(paths[key]), encoding="UTF-8", xml_declaration=True)
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-xef", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    for key, path in generate(args.base_xef, args.saida).items():
        print(key, path)
