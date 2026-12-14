import csv
import json
import os

klasor = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(klasor, "veri_seti.json"), "r", encoding="utf-8") as f:
    veri = json.load(f)

with open(os.path.join(klasor, "ham_ciktilar.json"), "r", encoding="utf-8") as f:
    ciktilar = json.load(f)

gecerli_kategoriler = {
    "acil": "Acil",
    "sikayet": "Sikayet",
    "bilgi talebi": "Bilgi Talebi",
    "tesekkur": "Tesekkur",
}

denemeler = ["P1_kisa", "P2_ayrintili", "P3_fewshot", "P4_format", "P1_tekrar"]


def temizle(yazi):
    yazi = yazi.strip().lower()
    for eski, yeni in [("ş", "s"), ("ü", "u"), ("ö", "o"), ("ç", "c"), ("ğ", "g"), ("ı", "i"), ("İ", "i")]:
        yazi = yazi.replace(eski, yeni)
    return " ".join(yazi.split())


def kategoriyi_bul(deneme, ham_cevap):
    metin = ham_cevap.strip()
    if deneme == "P4_format":
        if "```" in metin:
            return "", False
        try:
            veri_json = json.loads(metin)
        except json.JSONDecodeError:
            return "", False
        if not isinstance(veri_json, dict):
            return "", False
        kat = gecerli_kategoriler.get(temizle(str(veri_json.get("kategori", ""))), "")
        gerekce = str(veri_json.get("gerekce", "")).strip()
        if kat and 1 <= len(gerekce.split()) <= 12:
            return kat, True
        return kat, False

    temiz = temizle(metin)
    if temiz in gecerli_kategoriler:
        return gecerli_kategoriler[temiz], True

    if temiz.startswith("kategori:"):
        parca = temiz.split(":", 1)[1].strip()
        if parca in gecerli_kategoriler:
            return gecerli_kategoriler[parca], False

    return "", False


dogru_sayisi = {d: 0 for d in denemeler}
format_sayisi = {d: 0 for d in denemeler}
p1_ayni = 0
satirlar = []

for ornek in veri["ornekler"]:
    oid = ornek["id"]
    gercek = ornek["etiket"]

    p1_raw = ciktilar["P1_kisa"][oid].strip()
    p1_tekrar_raw = ciktilar["P1_tekrar"][oid].strip()
    if p1_raw == p1_tekrar_raw:
        p1_ayni += 1

    satir = {
        "ornek": oid,
        "dogru_etiket": gercek,
        "p1_kisa": p1_raw,
        "p2_ayrintili": ciktilar["P2_ayrintili"][oid].strip(),
        "p3_fewshot": ciktilar["P3_fewshot"][oid].strip(),
        "p4_format": "",
        "p4_json_gecerli": "Hayir",
        "p1_tekrar": p1_tekrar_raw,
    }

    for d in denemeler:
        tahmin, format_ok = kategoriyi_bul(d, ciktilar[d][oid])
        if tahmin == gercek:
            dogru_sayisi[d] += 1
        if format_ok:
            format_sayisi[d] += 1
        if d == "P4_format":
            satir["p4_format"] = tahmin
            satir["p4_json_gecerli"] = "Evet" if format_ok else "Hayir"

    satirlar.append(satir)

toplam = len(veri["ornekler"])
satirlar.append({
    "ornek": "TOPLAM_DOGRU",
    "dogru_etiket": "-",
    "p1_kisa": f"{dogru_sayisi['P1_kisa']}/{toplam}",
    "p2_ayrintili": f"{dogru_sayisi['P2_ayrintili']}/{toplam}",
    "p3_fewshot": f"{dogru_sayisi['P3_fewshot']}/{toplam}",
    "p4_format": f"{dogru_sayisi['P4_format']}/{toplam}",
    "p4_json_gecerli": "-",
    "p1_tekrar": f"{dogru_sayisi['P1_tekrar']}/{toplam}",
})
satirlar.append({
    "ornek": "FORMAT_UYUMU",
    "dogru_etiket": "-",
    "p1_kisa": f"{format_sayisi['P1_kisa']}/{toplam}",
    "p2_ayrintili": f"{format_sayisi['P2_ayrintili']}/{toplam}",
    "p3_fewshot": f"{format_sayisi['P3_fewshot']}/{toplam}",
    "p4_format": f"{format_sayisi['P4_format']}/{toplam}",
    "p4_json_gecerli": f"{format_sayisi['P4_format']}/{toplam}",
    "p1_tekrar": f"{format_sayisi['P1_tekrar']}/{toplam}",
})

sutunlar = ["ornek", "dogru_etiket", "p1_kisa", "p2_ayrintili", "p3_fewshot", "p4_format", "p4_json_gecerli", "p1_tekrar"]
csv_yolu = os.path.join(klasor, "sonuclar.csv")
with open(csv_yolu, "w", encoding="utf-8", newline="") as f:
    yazici = csv.DictWriter(f, fieldnames=sutunlar)
    yazici.writeheader()
    yazici.writerows(satirlar)

for d in denemeler:
    print(f"{d} -> Dogru: {dogru_sayisi[d]}/{toplam} | Format uyumlu: {format_sayisi[d]}/{toplam}")
print(f"P1 tekrar tutarliligi: {p1_ayni}/{toplam} ayni")
