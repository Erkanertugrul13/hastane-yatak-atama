# Tanı riski puanlama ölçütü

Puanlayan: büyük dil modeli (Claude Opus 5.5, model kimliği `claude-opus-5-5`), 12 Aralık 2026.
Puanlar klinik karar değildir; simülasyon için araştırma varsayımıdır. Hekim kontrolü yapılmalıdır.

Her CCSR tanısı için, o tanıyla yatış bekleyen **tipik** bir hasta düşünülür ve şu soru sorulur:
"Bu hastanın yatışı / tedavisi gecikirse ne olur?"

## 1. Ölüm riski (1–10)
| Puan | Anlamı |
|---|---|
| 1 | Gecikme ölüm riskini artırmaz |
| 2–3 | Aylarca gecikme riski hafifçe artırabilir |
| 4–5 | Haftalar içinde gecikme riski anlamlı artırır |
| 6–7 | Günler içinde gecikme riski belirgin artırır |
| 8–9 | Saatler ile birkaç gün arasında gecikme yüksek ölüm riski taşır |
| 10 | Dakikalar / saatler içinde müdahale gerekir (ör. kardiyak arest, şok) |

## 2. Kalıcı hasar riski (1–10)
Ölüm dışında kalıcı sonuçlar: uzuv kaybı (ampütasyon), felç, görme / işitme kaybı, organ işlev kaybı, kalıcı nörolojik hasar.
| Puan | Anlamı |
|---|---|
| 1 | Kalıcı hasar beklenmez |
| 2–3 | Aylarca gecikmede hafif kalıcı işlev kaybı olasılığı |
| 4–5 | Haftalar içinde gecikmede kalıcı hasar olasılığı |
| 6–7 | Günler içinde gecikmede organ / uzuv / işlev kaybı olasılığı |
| 8–10 | Saatler içinde kalıcı hasar (ör. inme, akut uzuv iskemisi, omurilik basısı) |

## 3. Veriyle gözden geçirme
Ölüm puanları, eğitim kümesinde 70 yaş altı hastaların hastane içi vefat oranıyla karşılaştırıldı.
70 yaş altı seçildi, çünkü ileri yaştaki ve palyatif hastalardaki ölümler gecikmenin etkisini göstermiyor.

| Vefat oranı (70 yaş altı) | Kural |
|---|---|
| %2–5 | ölüm puanı en az 4 |
| %5–10 | ölüm puanı en az 6 |
| %10 ve üstü | ölüm puanı en az 7 |
| %0,5'in altı ve puan 8 veya üstü | puan 1 düşürülür |

100'den az kayıt olan tanılara uygulanmadı. Birkaç tanıda vefat gecikmeden kaynaklanmadığı için puan elle belirlendi; nedeni tablodaki `veri_notu` sütununda.
Son puanlar: `tani_riski_tablosu_v2.csv` (`olum_llm` ilk puan, `olum` son puan).

## 4. Simülasyonda kullanım (ek senaryo)
Öncelik sınıfları değişmez (acil/travma > acele > planlı). Riskli tanılara bekleme sınırı konur:

| Tanı | Sınır |
|---|---|
| Ölüm puanı 9–10 | 2 gün |
| Ölüm puanı 7–8 veya kalıcı hasar 8 ve üstü | 7 gün |
| Diğerleri | sınır yok |

Sınırı aşan hasta kendi öncelik sınıfında öne alınır.

## 5. Sınırlılıklar
- CCSR grupları geniş; aynı grupta farklı aciliyette hastalar var. Puan tipik hastaya göre.
- Puanlar tek bir model tarafından tek seferde verildi.
- Hekim kontrolü yapılmadı. Gerçek hastada kullanılmamalı.
