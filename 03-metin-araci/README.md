# Proje 3: Metin Dönüştürücü Araç (Ders Notu Özetleyici)

Bu araç üniversite 1. sınıf öğrencileri için uzun ders notlarını sınav öncesi hızlı tekrar yapılabilecek maddeli özetlere dönüştürür.

## Nasıl kullanılır?

1. Python 3 yüklü olduğundan emin ol (ek kütüphane kurulumu gerekmez, sadece Python standart kütüphanesi kullanır).
2. `.env.example` dosyasını kopyalayıp repo kökünde veya bu klasörde `.env` dosyası oluştur ve içine Gemini API anahtarını yaz (veya `GEMINI_API_KEY` ortam değişkenini tanımla):
   ```text
   GEMINI_API_KEY=buraya_kendi_api_anahtarini_yaz
   ```
3. Terminalden bir ders notu dosyasını vererek çalıştır:
   ```bash
   python arac.py ornekler/not1_algoritmalar.txt
   ```
   İsteğe bağlı olarak çıktı dosyası (`-o`) ve temperature (`-t`) belirtebilirsin:
   ```bash
   python arac.py ornekler/not1_algoritmalar.txt -t 0 -o ornekler/temp_0_ozet.txt
   ```

**Kenar durumları:**
- Dosya yoksa veya içi boşsa (yalnızca boşluk veya UTF-8 BOM karakteri varsa) API isteği atmadan hata mesajı verip çıkar.
- Metin 3000 karakterden uzunsa satır sonlarından parçalara böler, her parçayı ayrı özetleyip sonunda tek bir özette birleştirir.

## Prompt İyileştirme Süreci (5 Gerçek Ders Notu)

Aracı `ornekler/` altındaki 5 ders notu (`not1_algoritmalar.txt` - `not5_kalkulus_limit.txt`) üzerinde sırayla deneyerek promptu 5 adımda geliştirdim:

1. **v1 (İlk deneme):** Kısa ve anlaşılır özet istedim; model başına `"İşte ders notunun kısa ve anlaşılır özeti:"` cümlesi ve `$O(\log n)$` gibi LaTeX ifadeleri ekledi.
2. **v2:** Maddeli yapı ve önemli terimleri kalın yazmasını istedim; okunması kolaylaştı ama hâlâ giriş cümlesi ve düzensiz alt başlıklar vardı.
3. **v3:** `Ana Fikir`, `Önemli Kavramlar` ve `Sınavda Çıkabilecek Noktalar` başlıklarını sabitledim.
4. **v4:** Giriş/kapanış cümlelerini yasakladım ve madde sayılarını sınırladım (`2` cümle, `6` kavram, `3` sınav noktası).
5. **v5 (Son hal):** Formül, sembol ve kod ifadelerini LaTeX (`$...$`) kullanmadan düz metin olarak korumasını ve notta olmayan bilgi eklememesini söyledim.

## Temperature Deneyi (`0`, `0.5`, `1`)

Aynı `ornekler/not1_algoritmalar.txt` dosyasını üç farklı `temperature` değeriyle çalıştırdım (`temp_0_ozet.txt`, `temp_05_ozet.txt`, `temp_1_ozet.txt`):

- **`temperature = 0`:** En düzenli ve tutarlı sonucu verdi; kavramları sırayla (`O(1)`, `O(log n)`, `O(n)`, `O(n^2)`) aynı düzende listeledi ve nottaki ifadelere sadık kaldı.
- **`temperature = 0.5`:** Başlıkların altındaki maddeleri seçerken yer değiştirmeye başladı (örneğin `Sözde kod` maddesini yukarı alıp `O(1)` bilgisini sınav ipuçlarına kaydırdı ve ekstra yerleri kalın yaptı).
- **`temperature = 1`:** Cümle kuruluşu daha serbest hale geldi (`"izlenen net adımlar dizisi olup"`, `"incelenir"` gibi); prompt kuralları sıkı olduğu için format bozulmasa da kelimeler daha fazla değişti.

**Seçilen değer ve nedeni:** Ders notu özetlerken yaratıcılık değil doğruluk ve her seferinde aynı düzenli format önemli olduğu için varsayılan değeri **`0.2`** seçtim (kesinlik gereken özetler için `0` - `0.2`, hikâye veya beyin fırtınası gibi yaratıcı yazım işleri için ise `1` daha uygundur).

## Örnek Çıktılar

### Örnek 1: `not1_algoritmalar.txt` çıktısı (`not1_algoritmalar_ozet.txt`)

```text
- Ana Fikir: Algoritma, bir problemi çözmek için izlenen sonlu adımlar dizisidir ve bu adımların hızı donanımdan bağımsız olarak Big-O gösterimi ile ölçülür. Kod yazmadan önce akış diyagramı veya sözde kod kullanmak mantık hatalarını azaltır.

- Önemli Kavramlar:
- **Algoritma**: Bir problemi çözmek için izlenen sonlu ve net adımlar dizisi.
- **Sözde kod (pseudocode)**: Kod yazmadan önce adımları planlamayı sağlayan gösterim.
- **Big-O (Buyuk O)**: Algoritma hızını donanımdan bağımsız ölçmek için kullanılan gösterim.
- **O(1) (Sabit zaman)**: Girdi boyutundan bağımsız, indeksle erişim gibi işlemler.
- **O(log n) (Logaritmik zaman)**: Her adımda arama alanını yarıya indiren işlemler.
- **O(n^2) (Karesel zaman)**: İç içe iki döngü içeren, büyük verilerde çok yavaşlayan işlemler.

- Sınavda Çıkabilecek Noktalar:
- İkili Arama (Binary Search) yalnızca sıralı dizilerde çalışır, sırasız dizide doğru sonuç vermez.
- O(log n) zaman karmaşıklığına sahip İkili Arama, 1 milyon elemanlı bir dizide en fazla ~20 adımda sonuca ulaşır.
- İç içe iki for döngüsü kullanan Bubble Sort ve Selection Sort gibi basit siralama algoritmaları O(n^2) karesel zaman karmaşıklığına sahiptir.
```

### Örnek 2: `not2_python_veri_yapilari.txt` çıktısı (`not2_python_veri_yapilari_ozet.txt`)

```text
- Ana Fikir
Python'da birden fazla veriyi bir arada saklamak için kullanılan list, tuple, set ve dict olmak üzere dört temel yerleşik veri yapısı bulunur. Bu yapıların seçimi; verinin değiştirilebilirliği, sıralı olup olmaması ve hızlı arama ihtiyacı gibi özelliklere göre belirlenir.

- Önemli Kavramlar
- **list**: Köşeli parantezle [] tanımlanan, sıralı ve değiştirilebilir (**mutable**) veri yapısıdır.
- **tuple**: Normal parantezle () tanımlanan, sıralı ancak değiştirilemez (**immutable**) veri yapısıdır.
- **set**: Süslü parantezle {} tanımlanan, sırasız, benzersiz elemanlar tutan ve tekrar eden verileri temizleyen küme yapısıdır.
- **dict**: Anahtar-değer (key-value) çiftleri tutan, anahtarları benzersiz olan sözlük yapısıdır.
- **mutable**: Elemanları sonradan değiştirilebilen yapıları ifade eder.
- **immutable**: Oluşturulduktan sonra değiştirilemeyen, sabit veri tiplerini ifade eder.

- Sınavda Çıkabilecek Noktalar
- Boş bir küme oluşturmak için {} kullanılamaz; çünkü {} ifadesi boş bir sözlük (dict) oluşturur, bunun yerine set() yazılmalıdır.
- Set ve dict yapılarında arama veya anahtar üzerinden okuma işlemleri ortalama O(1) sürede gerçekleşir.
- Tuple yapısı, listeye göre daha az bellek kaplar ve sabit kalması gereken veriler için güvenlik amacıyla tercih edilir.
```

## Ne öğrendim?

`argparse` kullanarak terminalden dosya adı ve `temperature` gibi parametreleri alan basit bir CLI aracı yazmayı öğrendim. Türkçe karakterlerin ve Windows'tan gelebilen gizli BOM karakterinin sorun çıkarmaması için dosyaları `utf-8-sig` ile okuyup `utf-8` ile yazmanın önemini gördüm. Boş dosya ve 3000 karakterden uzun metinler gibi kenar durumlarını kodda kontrol etmenin aracı gerçek kullanımda çok daha sağlam hale getirdiğini fark ettim. Modelin verdiği çıktılara bakıp promptu tek tek düzenleyince gereksiz giriş cümleleri ve `$...$` gibi LaTeX işaretleri kaybolup daha temiz sınav özetleri çıkmaya başladı. `temperature` denemelerinde 0 ve 0.2 gibi düşük değerlerin ders notu özetlerken daha tutarlı kaldığını, daha yüksek değerlerin ise yaratıcı yazım gibi işlerde daha uygun olduğunu anladım.

## Proje Sonu Sohbet Soruları

**1) Dosyadan metin okuyup yeni dosyaya nasıl yazarsın?**  
Python'da `with open(dosya_yolu, "r", encoding="utf-8-sig") as f:` ile dosyayı okuyup `with open(cikti_yolu, "w", encoding="utf-8") as f:` ile yeni dosyaya yazarım; `with` bloğu dosyayı iş bitince otomatik kapatır, `encoding` ise Türkçe karakterlerin bozulmasını önler.

**2) Temperature yükselince ne değişir?**  
Modelin cevap üretirken daha az olası kelimeleri seçme ihtimali artar; yani `0` civarında aynı girdiye neredeyse hep aynı ve kurallı cevapları verirken, `1` seviyesinde cümle yapısı ve madde seçimi daha değişken ve serbest hale gelir.

**3) Araç boş dosyayla ne yapıyor?**  
Dosyayı okuyup `.lstrip("\ufeff").strip()` ile temizledikten sonra metin boşsa API'ye hiç istek atmadan `"Hata: Dosya bos, ozetlenecek metin yok."` uyarısını ekrana basıyor ve çıkış kodu `1` ile programı durduruyor.
