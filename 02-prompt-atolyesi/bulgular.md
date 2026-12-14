# Proje 2: Prompt Mühendisliği Atölyesi

Bu projede 10 tane müşteri e-postasını 4 farklı kategoriye (`Acil`, `Sikayet`, `Bilgi Talebi`, `Tesekkur`) ayırmak için 4 farklı prompt denedim. Her seferinde tek bir şeyi değiştirip sonucun nasıl etkilendiğini ölçtüm.

## Dosyalar ve Çalıştırma

- `veri_seti.json`: Kendi hazırladığım 10 örnek e-posta ve doğru etiketleri.
- `promptlar.json`: Sırayla geliştirilen 4 prompt.
- `ham_ciktilar.json`: Modelin her örnek için verdiği ham cevaplar.
- `test_calistir.py`: Cevapları kontrol edip `sonuclar.csv` dosyasını oluşturan Python scripti.
- `sonuclar.csv`: Örnek bazlı sonuçlar ve toplam puanlar.
- `bulgular.md`: Deney notları, 5 cümlelik yorum ve proje sonu soruları.

Çalıştırmak için:

```bash
python test_calistir.py
```

## Denenen 4 Prompt (Her Seferinde Tek Değişiklik)

1. **`P1_kisa`:** Sadece görevi ve 4 kategoriyi yazdım.
2. **`P2_ayrintili`:** Her kategori için kısa tanımlar ve öncelik kuralları ekledim (örneğin kibar yazılmış acil durumlar yine `Acil` olmalı gibi).
3. **`P3_fewshot`:** Ayrıntılı promptun üstüne 4 tane örnek e-posta ve cevabını ekledim.
4. **`P4_format`:** Örnekli prompta çıktıyı kod bloğu olmadan tek bir JSON nesnesi (`kategori` ve en fazla 12 kelimelik `gerekce`) olarak verme kuralı ekledim.
- **`P1_tekrar`:** Tutarlılığı görmek için `P1_kisa` promptunu aynı 10 e-posta için bir kez daha çalıştırdım.

## Ölçüm Sonuçları

| Prompt | Doğru | Format Uyumu | Not |
| :--- | :---: | :---: | :--- |
| `P1_kisa` | 10/10 | 10/10 | Hepsinde sadece kategori adını döndürdü. |
| `P2_ayrintili` | 10/10 | 10/10 | Hem doğruluk hem format tam kaldı. |
| `P3_fewshot` | 10/10 | 7/10 | `E03`, `E05` ve `E07` cevaplarında başında `Kategori:` yazdı. |
| `P4_format` | 10/10 | 10/10 | 10 cevabın tamamı geçerli JSON olarak geldi. |
| `P1_tekrar` | 10/10 | 10/10 | İlk çalıştırma ile 10/10 birebir aynı cevapları verdi. |

## Neden Böyle Oldu? (5 Cümlelik Yorum)

Kısa ve ayrıntılı promptlarda model 10 e-postanın hepsini doğru bildi ve sadece kategori adını yazdı. Örnekli (few-shot) promptta doğruluk yine 10/10 kaldı ama 3 e-postada model örneklerdeki "Kategori:" yazısını taklit ettiği için format bozuldu. Dördüncü promptta çıktıyı sadece JSON olarak isteyince bu sorun düzeldi ve 10 cevabın tamamı hatasız JSON geldi. İlk promptu iki kez denediğimde tüm cevapların birebir aynı çıkması, bu kadar basit bir sınıflandırma işinde modelin tutarlı davrandığını gösterdi. Tüm promptlar 10/10 doğru yaptığı için doğruluğu kıyaslamak zor oldu ama sadece 10 örnekte bile prompttaki küçük bir detayın çıktı formatını nasıl etkilediğini görmüş oldum.

## Aynı Promptu İki Kez Çalıştırma (Temperature Gözlemi)

`P1_kisa` promptunu ikinci kez çalıştırdığımda (`P1_tekrar`) 10 e-postanın tamamında (`E01`-`E10`) harfi harfine aynı cevabı aldım. Seçeneklerin net olduğu böyle kısa bir görevde model tutarlı davrandı. Daha açık uçlu bir görevde ya da daha yüksek temperature ayarlarında cevapların iki deneme arasında değişme ihtimali daha yüksek olurdu.

## Proje Sonu Sohbet Soruları

**1) Few-shot örnekler neden bazen sonucu iyileştirir?**  
Kuralları uzun uzun anlatmak yerine birkaç örnek vermek, modelin özellikle arada kalınan durumlarda nasıl karar vermesi gerektiğini daha kolay anlamasını sağlar. Benim testimde model zaten örneksiz de 10/10 yaptığı için doğruluk artmadı; aksine 3 e-postada (`E03`, `E05`, `E07`) örneklerin başındaki `Kategori:` yazısını kopyalayıp formatı bozdu.

**2) Neden aynı anda tek değişiklik yapıyoruz?**  
Aynı anda birden fazla şeyi değiştirirsek sonucun neden iyileştiğini ya da bozulduğunu anlayamayız. Ben `P3_fewshot` adımında sadece örnekleri, `P4_format` adımında ise sadece JSON kuralını eklediğim için `Kategori:` sorununun örneklerden geldiğini ve JSON şemasıyla çözüldüğünü net bir şekilde görebildim.

**3) 10 örnek bir sonuç için yeterli mi, neden?**  
Hızlı bir deneme yapmak için yeterli (hatta `P3_fewshot`'taki format sorununu yakalamaya yetti) ama kesin bir sonuç çıkarmak için yeterli değil. Bütün promptlar 10/10 aldığı için aralarındaki farkı ölçemedim; ayrıca kategori başına sadece 2-3 örnek düştüğünden tek bir hata bile başarı oranını %10 değiştiriyor, bu yüzden daha fazla örnekle test etmek gerekir.
