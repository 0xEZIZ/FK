# FK-2000 — Söweş Dolandyryş Paneli (Simulýator) — Doly Gollanma

Bu gollanma `dolandyrysh_simulator.html` simulýatorynyň **häzirki wagtda hakykatdanam işleýän** ähli
funksiýalaryny, olary **dogry, yzygiderli ulanyşy** (nyşan atmak we ş.m.), şeýle hem **hakyky söweş
maşynyna görä entek ýetmeýän** funksiýalary öz içine alýar.

---

## 1. UMUMY GURLUŞ

Ekran 3 esasy bölekden ybarat:
- **Ýokarky setir (header)** — bölüm düwmeleri + sagat + Аз/ЛПУ/ППУ/Пушка burçlary.
- **Çep sütün** — sazlamalar (Маш/БМ), AZ blok, hadysalar žurnaly (log).
- **Orta sütün** — radar (P-görkeziji) + nyşanlar tablisasy.
- **Sag sütün** — nyşan kartlary + raketa/dolandyryş paneli + ot açyş düwmeleri.

---

## 2. BAŞLANGYÇ — ELEKTRIK ÜPJÜNÇILIGI (КДУ)

Programma açylanda ilki **elektrik paneli** çykýar. Hakyky maşyndaky ýaly — ilki tok, soň dolandyryş.

**Dogry yzygiderlilik:**
1. **ОСН пит** (esasy iýmit) — paneli janlandyrýar, АКБ 24V görkezýär.
2. **Агр** (agregat/generator goýbermek) — dizel işläp başlaýar, naprýaženiýe **0 → 602V** galýar
   (ses: starter → motor tutýar → holostoý hod). LED sary «Пуск» → ýaşyl «Норма».
3. Generator **Норма** bolanda → **27В** we **220В** açyp bolýar (rele «şarňk» sesi).
4. **27В** açylanda → **«ВХОД В БОЕВОЕ УПРАВЛЕНИЕ →»** düwmesi açylýar (ýaşyl, ýanyp-öçýär).
5. Şony bas → dolandyryş paneline geçýär.

**Goşmaça elementler:**
- **Лист** düwmesi — LCD ekranyň 3 sahypasyny aýlaýar (Напряжения / Токи / Температура).
- **Сбр мотор** — motor görkezijisini reset edýär. **Игле** — LCD yşygyny açyp/öçürýär.
- **ИП1** — динамik ses (громкость) tutawajy (basanda aýlanýar, sesi üýtgedýär).
- **Жидк. охлажд.** — suwuk sowadyş (ЖО) wyklýuçateli.
- Aşakdaky **связь** tumberleri — bezeg (basylýar).

> Bellik: dolandyryş panelinde **«Боев вкл»** diňe tok berlen bolsa işleýär. Eger **ОСН пит** öçürilse,
> söweş ulgamy hem togsuzlanýar. Header-däki **⚡ Эл-снаб** bilen islän wagtyň elektrik panele dolanýarsyň.
> **🔊** düwmesi — sesi öçürip/açmak.

---

## 3. ÝOKARKY BÖLÜM DÜWMELERI (header)

| Düwme | Näme açýar | Işleýşi |
|------|-----------|---------|
| **Уст ТП** | Taktiki operasiýa (çepde) | РежРабот, Реж БР, Сос пох, Реж ЦУ, Мет РО, ИскНавиг — radio saýlawlar |
| **УстПарам** | Parametrler (çepde) | ЗЧ, **top oklarynyň sany**, Климат (temp/basyş), башня. «Прием» — simulýatora ulanýar |
| **УстИндик** | Indikasiýa (çepde) | Маш/БМ tablar + Степ БГ, РежРабот, Изл РЛСО we ş.m. |
| **УстТрен** | Türgenleşik (ortada) | **Imitasion nyşan redaktory** — nyşan goşup СТАРТ basýarsyň |
| **Запись данных** | Maglumat ýazgysy (ortada) | Ýazgyny başlat/duruz + taýmer |
| **⚡ Эл-снаб** | Elektrik paneli | КДУ-a dolanmak |
| **🔊 / 🔇** | Ses | Açyp/öçürmek |

Çepde açylýan oknolar **ýapyşdyrylan panel**, ortada açylýanlar **aýratyn okno**. Ýapmak: `✕` / `Esc`.

---

## 4. ÇEP SÜTÜN

### 4.1. Sazlamalar (Маш / БМ2…Сосед tablary)
Her parametriň **Сост** (häzirki ýagdaý) we **ВелУпр** (dolandyryş buýrugy) bahasyna basanyňda
**hakyky saýlaw menýusy** açylýar:
- **Степ БГ** — söweş taýýarlyk derejesi: Уров 1/2/3
- **РежРабот** — iş tertibi: ТО / БР / ИМ / ЭМ / ИР  *(БР saýlasaň ulgam söweş tertibine geçýär)*
- **Изл РЛСО** — gözleg RLS şöhlelenmesi: Излуч / Молч / Неэф
- **РежОбна** — gözleg zonasy: ПолВП / В полупр / Н полупр
- **Изл РЛСН / Реж РЛСН** — naprawleniýe RLS sazlamalary

### 4.2. AZ blok
Saýlanan nyşanyň «РезРаспр» maglumaty (R/H/B/V/E/P).

### 4.3. Žurnal (log) — tablar bilen filtrlenýär
УказИнф · сообщения · Внеш Ц · Отв сект · Эфф стр · Пров — her tab degişli ýazgylary görkezýär.

---

## 5. ORTA SÜTÜN — RADAR

**Radarda görünýänler:**
- Aralyk halkalary (5–30 km), azimut şkalasy.
- **Ýaşyl halka** — pusk rugsat berlen zona (1.5–25 km).
- **Narynç çyzykly halka** — top zonasy (~4 km).
- **РЛСН sektory** — saýlanan nyşana öwrülýän sopровождeniýe sektory.
- Aýlanýan şöhle (sweep).

**Nyşan belgileri (görnüş boýunça, hereket ugruna öwrülip):**
- ✈️ Истребитель · 🚁 Вертолёт · 🚀 Крыл.ракета · ▢ БПЛА (kwadrokopter)
- Reňk: **TGT1**=açyk-gök, **TGT2**=sary, dron=narynç, duşman=ýaşyl, **Свой**=gök.

**Nyşan bellemek:**
- **Çep-klik** radarda nyşana → **TGT1** kanaly.
- **Sag-klik** → **TGT2** kanaly. *(diňe РЛСН açyk bolanda)*
- Ýa-da tablisada hatara basmak.

**Nyşanlar tablisasy** (radaryň aşagy, 150px, scroll bilen):
Н угроз (howp reýtingi), Принад Ц (Свой/Чужой/Неизв), Тип, kanal, NД (aralyk), азимут, beýiklik,
kurs parametri, tizlik, ş.m. **Sag-klik hatara → kontekst menýu** (aşakda).

---

## 6. SAG SÜTÜN

### 6.1. Nyşan kartlary (Маш/БМ2… tablary)
Tgt1/Tgt2 kanallarynyň jikme-jik maglumaty: R/H/B/P/E/V, görnüş, IFF, **РазрПуск/Непуск/Свой самолёт**,
uçýan raketanyň fazasy. **Sag-klik → sopровождeniýä gatyşmak menýusy:**
- **Назн стр** (atyş bellemek) · **Отк сопр** (sopровождeniýeden ýüz öwürmek) · **Дубл** (iki kanala)
- **ЦУ ОЭО** (ОЭО-a bermek) · **ВрПосл** · **МетодНав** · **Мет РО** · **Способ пуска**

### 6.2. Raketa/dolandyryş paneli (tablar)
- **Сос обор** — 12 kömekçi ulgamyň ýagdaýy (БР, РЛСО, РЛСН, ОЭО, Пушка, ЛПУ/ППУ, Серво, Связь, ЭП, Шасси).
- **Сост ракеты** — ЛПУ/ППУ raketa öýjükleri. **Öýjüge basmak**: загружена → подготовка → готова (sary).
- **ПараСтрел** — atyş parametrleri, РазрПуск ýagdaýy, «Просмотр» (atyş netijesi).
- **ЗЗС** — azimut boýunça atyş gadagan zonalary.
- **Заряжение** — boş öýjükleri «Заряд» bilen täzeden ýüklemek.

### 6.3. Dolandyryş düwmeleri
**Боев вкл** (ulgam) · **БД** (söweş tertibi) · **РЛСО вкл** (gözleg) · **РЛСН вкл** (naprawleniýe) ·
**ОЭО вкл** (optiki) · **Подг ЛПУ / Подг ППУ** (raketa taýýarlamak) · **Дето Р** (predohranitel aýyrmak) ·
**Помеха РЭБ** (REB böwet).

### 6.4. Ot açyş düwmeleri
**▲ ПУСК TGT1 (ЛПУ)** · **▲ ПУСК TGT2 (ППУ)** · **🔥 ПУШКА ОГОНЬ**.

---

## 7. NYŞAN ATMAK — DOLY DOGRY YZYGIDERLILIK

### A) Raketa bilen (esasy usul)
1. **Elektrik**: ОСН пит → Агр → 27В → ВХОД.
2. **Боев вкл** — ulgamy işlet.
3. **БД** — söweş tertibine geç (РежРабот «ТО»→«БР-БД» bolýar).
4. **РЛСО вкл** — gözleg radary işleýär. **Nyşanlar awtomat çykmaýar** — olary özüň çykarmaly:
   **УстТрен** → nyşan goş (görnüş/azimut/aralyk/beýiklik/tizlik) → **СТАРТ**.
   *(Diňe **БД söweş nobatçylygynda (боевое дежурство)** käwagt garaşylmadyk nyşan öz-özi peýda
   bolýar — 30–70 sek aralykda, seýrek we tötänleýin. БД ýapyk wagty awtomat nyşan ýok.)*
5. **РЛСН вкл** — naprawleniýe (sopровождeniýe) radaryny işlet.
6. **Nyşany РЛСН-a belle (celeуказание)** — awtomat bellenmeýär, **özüň bellemeli**:
   radarda nyşana **çep-klik** → TGT1, **sag-klik** → TGT2; ýa-da tablisada/sag-klik menýu →
   **«Назн стр»**. (Hakyky maşyndaky «Индикаторное наведение» = nyşany РЛСН-a ugrukdyrmak.)
   *РЛСН öçse bellenen kanallar ýitýär.*
7. **Подг ЛПУ** we/ýa **Подг ППУ** — raketany taýýarla (öýjük ýaşyl→sary «ГОТОВА»).
8. **Дето Р** — predohraniteli aýyr (howpsuzlyk).
9. Nyşan **pusk zonasyna** (1.5–25 km) girip, **Свой däl** bolanda → kartda **РазрПуск** ýanýar.
10. **▲ ПУСК TGT1** (ýa TGT2) bas → raketa uçýar (Передающее→Отрыв→Захват→Встр) → urýar → netije.

> Pusk şertleri: tok + Боев вкл + БД + **РЛСН açyk + nyşan РЛСН-a bellenen** + **Дето Р** +
> taýýar raketa + nyşan zonada + Свой däl.

### B) Top bilen (ýakyn nyşan / dron)
1. **ОЭО вкл** — optoelektron ulgamy işlet.
2. **Nyşany ОЭО-a belle** — nyşana **sag-klik → «ЦУ ОЭО»** (celeуказание на ОЭО). Awtomat tutmaýar.
3. Nyşan **≤4 km** zona girende **🔥 ПУШКА ОГОНЬ** bas — top diňe ОЭО-a bellenen nyşana atýar.
- Dronlara garşy aýratyn täsirli.

### C) REB (elektron böwet) bilen (dronlara garşy)
- **Помеха РЭБ** bas — 14 km içindäki dronlar dolandyryşy ýitirip, peselip ýykylýar.

---

## 8. SESLER
Wyklýuçatel «klak» · dizel motor (start/holostoý/ýük astynda) · elektrik gowurdysy (hum) ·
rele «şarňk» · taýýarlyk «beep». Ses **🔊** bilen öçürilýär, **ИП1** bilen sazlanýar.

---

## 9. ENTEK ÝETMEÝÄN FUNKSIÝALAR (hakyky maşyna görä backend ýetmezçilikleri)

Bular hakyky FK-2000-de bar, ýöne simulýatorda **entek ýok ýa-da diňe görnüş (bezeg)**:

**Aňsat goşup bolýan (logika ýeterlik):**
1. **ЗЗС güýje girizmek** — häzir zona tablisasy bar, ýöne nyşan gadagan azimutda bolsa pusk-y **hakykatda
   bloklamaýar**. Goşup bolar.
2. **Способ пуска (Залп/Одиночный)** — saýlanýar, ýöne залп hakykatda **2 raketa bir wagtda** atanok.
3. **Зона защиты (З защ)** — goralýan zona howp hasaplamasyna täsir etmeli (häzir howp umumy formula).
4. **Метеопараметры** ballistika täsiri — temp/basyş giriz, ýöne raketa/top ýoluna täsir etmeýär.
5. **BIT / самоконтроль** — ulgamlaryň öz-özüni barlagy, «Неисправность» imitasiýasy (häzir hemmesi «Норма»).

**Orta çylşyrymlylyk:**
6. **Синхронизация турели (Вкл/Выкл синхр)** — башня saýlanan nyşana awtomat öwrülmegi + azimut LED.
   Häzir башня wizual aýlanmaýar.
7. **Распределение целей на ведомые БМ** — nyşany БМ2…БМ6-a paýlamak (kontekst menýuda «Распределение
   целей»). Häzir kartlar diňe «данные не получены» görkezýär — **hakyky tor alyş-çalşy ýok**.
8. **РЛСО 4 sektor sazlamasy** — her sektora aýratyn РежОбна (gollanma 06). Häzir bir umumy režim.
9. **Воспроизведение (playback)** — ýazgy diňe at/dowamlylyk saklaýar, **hakyky gaýtadan oýnatmak ýok**.

**Çuňňur / strukturaly (uly iş):**
10. **ОЭО aýratyn ekran** — gündiz/gije kamera görnüşi, лазер dальномер, фокус, поле зрения dolandyryşy
    (gollanma 11). Häzir diňe awtomat «захват».
11. **Связь ulgamy** — IP parametrler, «КОВО-КУБР/АРМ-КУБР» liniýa indikatorlary, БМ-ler arasy hakyky
    maglumat alyş-çalşy (gollanma 09). Häzir bezeg.
12. **Raketanyň 1/2 basgançak bölünişi**, hakyky naprawleniýe usuly (ВнешНав/АвтонтОбн) täsiri.
13. **IFF запрос-ответ (ЗЫ)** — hakyky «свой-чужой» soramak. Häzir IFF tötänleýin bellenýär.
14. **Частоты наведения/обнаружения (1-8/1-6)** we **адресный код** hakyky täsiri.
15. **Эффективность стрельбы** — траektoriýa gyşarmasy boýunça awtomat ýok edişi bahalamak (gollanma 08,
    §«Оценка эффекта стрельбы»). Häzir ýönekeý «поражена/промах».

---

## 10. ÇALT MASLAHAT
Synap görmek üçin iň çalt ýol:
**Raketa:** ОСН пит → Агр → 27В → ВХОД → Боев вкл → БД → УстТрен (nyşan goş, СТАРТ) → РЛСН вкл →
**nyşana çep-klik (TGT1 belle)** → Подг ЛПУ → Дето Р → (РазрПуск ýananda) ПУСК TGT1.

**Top (dron/ýakyn):** … → БД → ОЭО вкл → nyşana **sag-klik → ЦУ ОЭО** → (≤4 km) 🔥 ПУШКА ОГОНЬ.
