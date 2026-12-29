<div align="center">

# 🫰 snapdesk

### Barmog'ingizni qarsillating. Ish stolingiz kulga aylanadi.

**Bitta snap ekranni bo'shatadi. Yana biri hammasini qaytaradi.** Klaviaturasiz, sichqonchasiz.

[![CI](https://github.com/zimiDev/snapdesk/actions/workflows/ci.yml/badge.svg)](https://github.com/zimiDev/snapdesk/actions/workflows/ci.yml)
![Windows](https://img.shields.io/badge/Windows-supported-0078D4)
![Linux GNOME 50](https://img.shields.io/badge/Linux-GNOME%2050-E8772E)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[**Windows'ga o'rnatish**](#windowsga-ornatish) · [**Linux'ga o'rnatish**](README.md#install-on-linux-gnome-50) · [English](README.md)

<img src="https://media1.tenor.com/m/b6kW91rBZokAAAAC/thanos-thanos-snap.gif" width="600" alt="Thanos snapping his fingers">

<sub>Thanos, <i>Avengers: Endgame</i> © Marvel · GIF Tenor orqali. snapdesk — muxlislar ruhida yaratilgan loyiha, Marvel'ga aloqasi yo'q.</sub>

</div>

## Qanday ishlaydi

Xo'jayin yaqinlashyaptimi? Ekran oynalarga to'lib ketdimi? Yoki shunchaki o'zingizni Thanosdek his qilmoqchimisiz? **Snap qiling.**

<div align="center">

<img src="assets/demo.gif" width="700" alt="Oynalar birma-bir kulga aylanib, keyin qaytadi">

<sub>Linux (GNOME) dagi kul effektining chizma tasviri. Windows'da oynalar shunchaki yig'iladi.</sub>

</div>

## Nega snapdesk

| | |
|---|---|
| 🫰 **Qo'l tekkizmasdan** | Snapni mikrofon eshitadi |
| ✨ **Kinodagidek** | Linux'da oynalar birma-bir kulga aylanadi, ovozi bilan |
| 🧠 **Snapingizni o'rganadi** | Bir marta o'rgatasiz, snapni qarsakdan ajratadi |
| 🔒 **Maxfiy** | Hech narsa yozib olinmaydi va yuborilmaydi |
| 🆓 **Bepul** | Ochiq kodli, MIT litsenziyasi |

## Windows'ga o'rnatish

1. Shu sahifada yashil **Code** tugmasini, keyin **Download ZIP** ni bosing.
2. Yuklangan faylni sichqonchaning o'ng tugmasi bilan bosib, **Extract All** ni tanlang.
3. Papkani ochib, **install.bat** ni ikki marta bosing.
4. Savollarga javob bering (`Y` = ha, `N` = yo'q). Til so'ralganda o'zbekcha uchun `U` ni bosing.

"Windows protected your PC" degan oyna chiqsa, **More info**, keyin
**Run anyway** ni bosing. Bu fayl imzolanmagani uchun chiqadi. Xohlasangiz,
avval `install.bat` ni Notepad'da ochib ko'ring.

O'chirish uchun **uninstall.bat** ni ikki marta bosing.

## Snap qilganda nima bo'ladi

| Tizim | Natija |
|---|---|
| Windows | barcha oynalar yig'iladi (Win+D kabi) |
| Linux (GNOME) | oynalar birma-bir kulga aylanadi |

Linux'ga o'rnatish: [inglizcha qo'llanmada](README.md#install-on-linux-gnome-50).

## Ovoz

Har snapda qisqa "kul sochilishi" ovozi chiqadi. O'chirish yoki qayta yoqish uchun
**sound.bat** ni ikki marta bosing (Windows) yoki `snapsound off` / `snapsound on`
deb yozing (`snapsound` o'zi holatni almashtiradi).
Darhol kuchga kiradi. O'z ovozingizni qo'ymoqchi bo'lsangiz, uni `custom.wav` nomi
bilan (2 soniyadan qisqa) `%APPDATA%\snapdesk` yoki `~/.local/share/snapdesk` ga qo'ying.

## Snapingizni o'rgatish

Har kimning qo'li va mikrofoni har xil. O'rnatish paytida snap qilasiz, qarsak
chalasiz va oddiy shovqin qilasiz, dastur farqini o'rganadi. Taxminan 5 daqiqa.
O'tkazib yuborsa ham bo'ladi, lekin unda ba'zi qarsaklar snap deb olinadi.

## Muammo bo'lsa

| Muammo | Yechim |
|---|---|
| Snapni eshitmayapti | Mikrofonga ruxsat borligini tekshiring (Settings → Privacy → Microphone) va qayta o'rgating |
| Boshqa tovushlarga ham ishlayapti | O'rnatishda "ikki marta snap" ni tanlang yoki qayta o'rgating |

Javoblarni o'zgartirish yoki qayta o'rgatish uchun `install.bat` ni yana ishga tushiring.

## Maxfiylik

Tovush faqat kompyuteringizda qayta ishlanadi, **yozib olinmaydi va hech qayerga yuborilmaydi**.
Faqat mashq tovushlarini tavsiflovchi raqamlar saqlanadi.

---

<div align="center">

**Yoqdimi? Repo'ga ⭐ bosing. 🫰**

</div>
