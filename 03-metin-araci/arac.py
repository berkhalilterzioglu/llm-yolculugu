import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

PROMPT_SABLONU = """Aşağıdaki ders notunu sınav öncesi hızlı tekrar için şu üç başlık altında özetle:
- Ana Fikir (en fazla 2 cümle)
- Önemli Kavramlar (en fazla 6 madde, önemli terimleri **kalın** yaz)
- Sınavda Çıkabilecek Noktalar (en fazla 3 madde)

Kurallar:
- Giriş veya kapanış cümlesi ("İşte özetiniz:" vb.) yazma, doğrudan başlıklarla başla.
- Formülleri, sembolleri ve kod ifadelerini notta geçtiği gibi düz metin olarak koru; LaTeX ($...$) kullanma ve notta olmayan bilgi ekleme.

Ders Notu:
{metin}"""

PARCA_LIMTI = 3000


def api_anahtari_bul():
    anahtar = os.environ.get("GEMINI_API_KEY", "").strip()
    if anahtar:
        return anahtar

    betik_klasoru = os.path.dirname(os.path.abspath(__file__))
    aday_yollar = [
        os.path.join(os.getcwd(), ".env"),
        os.path.join(betik_klasoru, ".env"),
        os.path.join(os.path.dirname(betik_klasoru), ".env"),
    ]
    for yol in aday_yollar:
        if os.path.exists(yol):
            with open(yol, "r", encoding="utf-8-sig") as f:
                for satir in f:
                    satir = satir.strip()
                    if satir.startswith("GEMINI_API_KEY="):
                        deger = satir.split("=", 1)[1].strip().strip('"').strip("'")
                        if deger:
                            return deger
    return ""


def metni_parcala(metin, limit=PARCA_LIMTI):
    if len(metin) <= limit:
        return [metin]

    parcalar = []
    guncel = ""
    for satir in metin.splitlines(keepends=True):
        if len(guncel) + len(satir) <= limit:
            guncel += satir
        else:
            if guncel.strip():
                parcalar.append(guncel.strip())
            if len(satir) > limit:
                for i in range(0, len(satir), limit):
                    parcalar.append(satir[i : i + limit].strip())
                guncel = ""
            else:
                guncel = satir
    if guncel.strip():
        parcalar.append(guncel.strip())
    return parcalar


def gemini_cagir(prompt, api_key, model, temp):
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    veri = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temp},
    }
    govde = json.dumps(veri, ensure_ascii=False).encode("utf-8")
    istek = urllib.request.Request(
        url,
        data=govde,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    for deneme in range(2):
        try:
            with urllib.request.urlopen(istek, timeout=60) as yanit:
                cevap = json.loads(yanit.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as hata:
            detay = hata.read().decode("utf-8", errors="replace")
            if hata.code in (429, 503) and deneme == 0:
                time.sleep(2)
                continue
            print(f"API hatasi (HTTP {hata.code}): {detay}", file=sys.stderr)
            sys.exit(1)
        except urllib.error.URLError as hata:
            print(f"Baglanti hatasi: {hata.reason}", file=sys.stderr)
            sys.exit(1)

    adaylar = cevap.get("candidates", [])
    if not adaylar:
        print("API bos yanit dondurdu.", file=sys.stderr)
        sys.exit(1)
    parcalar = adaylar[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parcalar).strip()


def not_ozetle(metin, api_key, model, temp):
    parcalar = metni_parcala(metin)
    if len(parcalar) == 1:
        return gemini_cagir(PROMPT_SABLONU.format(metin=parcalar[0]), api_key, model, temp)

    ara_ozetler = []
    for idx, parca in enumerate(parcalar, 1):
        print(f"Uzun metin: {idx}/{len(parcalar)}. parca ozetleniyor...")
        ara_ozet = gemini_cagir(PROMPT_SABLONU.format(metin=parca), api_key, model, temp)
        ara_ozetler.append(ara_ozet)

    birlesik_metin = "\n\n".join(ara_ozetler)
    return gemini_cagir(PROMPT_SABLONU.format(metin=birlesik_metin), api_key, model, temp)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Ders notlarini maddeli sekilde ozetleyen CLI araci.")
    parser.add_argument("dosya", help="Ozetlenecek .txt ders notu dosyasi")
    parser.add_argument("-o", "--cikti", help="Ozetin kaydedilecegi dosya (varsayilan: <dosya>_ozet.txt)")
    parser.add_argument("-t", "--temp", type=float, default=0.2, help="Temperature degeri (0-2, varsayilan: 0.2)")
    parser.add_argument("--model", default="gemini-3.5-flash-lite", help="Kullanilacak Gemini modeli")
    args = parser.parse_args()

    if not os.path.exists(args.dosya):
        print(f"Hata: '{args.dosya}' dosyasi bulunamadi.")
        sys.exit(1)

    with open(args.dosya, "r", encoding="utf-8-sig") as f:
        metin = f.read().lstrip("\ufeff").strip()

    if not metin:
        print("Hata: Dosya bos, ozetlenecek metin yok.")
        sys.exit(1)

    api_key = api_anahtari_bul()
    if not api_key:
        print("Hata: GEMINI_API_KEY bulunamadi (.env dosyasini veya ortam degiskenini kontrol edin).")
        sys.exit(1)

    ozet = not_ozetle(metin, api_key, args.model, args.temp)

    cikti_yolu = args.cikti
    if not cikti_yolu:
        kok, uzanti = os.path.splitext(args.dosya)
        cikti_yolu = f"{kok}_ozet{uzanti or '.txt'}"

    with open(cikti_yolu, "w", encoding="utf-8") as f:
        f.write(ozet + "\n")

    print(f"Ozet kaydedildi: {cikti_yolu}")


if __name__ == "__main__":
    main()
