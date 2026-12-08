"""Registra assets/fondo_vangogh.png como fondo de TODAS las páginas del .pbix (formato PBIR)."""
import zipfile, json, shutil, sys
SRC = "Dashboard_Retail_Panama.pbix"; IMG = "assets/fondo_vangogh.png"; NAME = "fondo_vangogh.png"
RES = "Report/StaticResources/RegisteredResources/" + NAME
bg = {"background":[{"properties":{
  "image":{"image":{
    "name":{"expr":{"Literal":{"Value":f"'{NAME}'"}}},
    "url":{"expr":{"ResourcePackageItem":{"PackageName":"RegisteredResources","PackageType":1,"ItemName":NAME}}},
    "scaling":{"expr":{"Literal":{"Value":"'Fill'"}}}}},
  "transparency":{"expr":{"Literal":{"Value":"0D"}}}}}]}
zin = zipfile.ZipFile(SRC); out = SRC + ".tmp"
with zipfile.ZipFile(out,"w") as zo:
    for i in zin.infolist():
        data = zin.read(i.filename)
        if i.filename == RES: continue
        if i.filename.endswith("/page.json"):
            j = json.loads(data); j.setdefault("objects",{}).update(bg)
            data = json.dumps(j,separators=(",",":")).encode()
        elif i.filename == "Report/definition/report.json":
            j = json.loads(data)
            items = next(p for p in j["resourcePackages"] if p["name"]=="RegisteredResources")["items"]
            if not any(x["name"]==NAME for x in items):
                items.append({"name":NAME,"path":NAME,"type":"Image"})
            data = json.dumps(j,separators=(",",":")).encode()
        elif i.filename == "[Content_Types].xml":
            s = data.decode("utf-8-sig")
            if 'Extension="png"' not in s:
                s = s.replace('<Default Extension="json"','<Default Extension="png" ContentType="" /><Default Extension="json"')
            data = ("﻿"+s).encode()
        zo.writestr(i, data, compress_type=i.compress_type)
    zo.write(IMG, RES, compress_type=zipfile.ZIP_STORED)
shutil.move(out, SRC); print("OK")
