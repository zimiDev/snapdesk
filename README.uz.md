# snapdesk 🫰

**Barmog'ingizni qarsillating (snap) va ekran bo'shaydi. Yana bir snap qilsangiz, hammasi qaytadi.**

[English](README.md)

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
