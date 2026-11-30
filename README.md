# Hadis Ansiklopedisi (web)

Türkçe açıklamalı hadisleri telefonda rahat okumak için hazırlanmış ücretsiz, reklamsız bir okuma uygulaması. iPhone'da Safari'den açılıp **Paylaş → Ana Ekrana Ekle** ile uygulama gibi kullanılabilir; bir kez açıldıktan sonra internetsiz de çalışır.

**Adres:** https://gokaykl.github.io/hds/

## Kaynak ve kullanım şartları

**Bu uygulamadaki hadislerin Arapça metni, Türkçe tercümesi, açıklaması (şerhi), faydaları, kelime anlamları, derecesi ve kaynak bilgileri [HadeethEnc.com — Nebevi Hadisler Ansiklopedisi Tercümesi](https://hadeethenc.com/tr) sitesinden, sitenin herkese açık API'si aracılığıyla alınmıştır.** İçeriğin tüm hakları ve sorumluluğu yayıncısına aittir.

HadeethEnc.com'un yeniden yayın şartlarına şu şekilde uyulur:

1. **Değişiklik yok:** İçerik olduğu gibi gösterilir; hiçbir ekleme, çıkarma veya değişiklik yapılmaz. Harekeleri gizleme, yazı boyutu, tema gibi ayarlar yalnızca görünümü değiştirir, metni değiştirmez.
2. **Kaynak belirtilir:** Uygulamanın ana sayfasında, her hadisin altında (hadis numarası ve HadeethEnc.com bağlantısıyla) ve Ayarlar › Hakkında bölümünde kaynak açıkça yazılıdır.
3. **Sürüm bilgisi:** Verinin kaynaktan alındığı tarih uygulamada (Ayarlar) gösterilir.
4. **Güncel tutma:** Veriler her hafta kaynaktan otomatik olarak yeniden alınır.
5. **Geri bildirim:** Tercümelerle ilgili görüş ve düzeltmeler doğrudan kaynağa (hadeethenc.com) iletilmelidir.
6. **Reklam yok:** Uygulamada hiçbir reklam bulunmaz, ücretsizdir ve ticari amaç taşımaz.

Bu proje HadeethEnc.com, IslamHouse.com veya ilgili kuruluşların **resmî uygulaması değildir** ve onlarla bir bağlantısı yoktur. Resmî uygulamalar için: https://hadeethenc.com

Arapça yazı tipi: [Amiri](https://github.com/aliftype/amiri) (SIL Open Font License 1.1).

## Özellikler
- Konulara göre gezinme, alt konular
- Arapça metin (harekeli / harekesiz), Türkçe tercüme, derece ve kaynak
- Açıklama, faydalar, kelime anlamları, Arapça şerh
- Metinde, açıklamada ve Arapçada arama
- Günün hadisi, rastgele hadis, kaldığın yer, okundu işaretleri
- Favoriler ve kişisel notlar (yalnızca kendi cihazında saklanır)
- Sesli okuma (cihazın kendi sesleriyle), açık / sepya / koyu tema

## Yapı
- `web/`: site (tek dosyalık arayüz `index.html`, çevrimdışı çalışma için `sw.js`)
- `tools/fetch_data.py`: yayından önce hadisleri HadeethEnc API'sinden indirir
- GitHub Actions her gönderimde ve her pazartesi siteyi yeniden oluşturup GitHub Pages'e koyar.

Kod kısmı serbestçe kullanılabilir; hadis içeriği bu izne dahil değildir, HadeethEnc.com'un şartlarına tabidir.
