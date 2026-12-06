# Auto Diagnostika

Aplikacion web OBD-II për iPhone/iPad (hapet në Bluefy), për adapter ELM327 BLE.
Panel live, **Sensorë** (të gjithë PID-të e mbështetur me zbulim automatik), defekte, **Freeze frame**, **Mode 06** (teste me PASS/FAIL), VIN + Calibration ID/CVN/emri i modulit, skanim modulesh me opsion **të zgjeruar**, identifikues UDS (F187/F189/F191), udhëtime, shpenzime, servis, raport, garazh.

## Krahasimi i konfigurimeve (`config.html`)

Mjet vetëm për lexim dhe krahasim të skanimeve/backup-eve OBDeleven para dhe pas ndryshimeve.
Nuk lidhet me veturën dhe nuk dërgon të dhëna në internet; gjithçka ruhet në shfletues.

- Ngjit tekst nga OBDeleven, ngarko TXT/CSV, ose shto rreshta manualisht (moduli, kanali, vlera, data). Teksti origjinal ruhet.
- Krahasim sipas modulit dhe kanalit: vlera para, vlera pas, statusi, burimi. Pa skanim "Pas" → "E pakonfirmuar".
- Long Coding: dallime sipas byte/bit; interpretim vetëm me dokumentacion për të njëjtin part number + version.
- Pamje për Wireless CarPlay: prova me kabllo/wireless, WLAN, adaptations, licenca, DTC.
- Raport: CSV (`;`, UTF-8), përmbledhje TXT, printim/PDF.

### Mercedes-Benz
Rastet ndahen sipas markës (selektori "Rasti"). Për Mercedes shtohen:
- **Çka ka vetura**: VIN, shasia (H247/X156), sistemi i multimedias, PN, HW/SW, rajoni, hartat, aktivizimi, gabimet – secila me burim; "E panjohur" + ku merret. Plotësim automatik nga raporti XENTRY i importuar.
- **Çka duhet ndryshuar**: paketa Europe/ECE, rajoni, aktivizimi, mbulimi i Kosovës (Gjendja aktuale / Çka duhet bërë / Pse / Burimi / Si verifikohet) dhe hapi i radhës. Përputhshmëria vlen vetëm me dokument për PN + SW (Dokumentacioni), përndryshe "Përputhshmëria e pakonfirmuar".
- **Provat**: paketa EU njihet, adresë në Prishtinë, itinerari deri në Prishtinë (para/pas).
- Raporti përmban seksionet për servisin. Leximi është vetëm diagnostik; ndryshimet i kryen servisi.

### Nisja
- Online: https://obd.cs-rks.com/config.html
- Lokalisht: hap `config.html` me dy klikime në Chrome/Edge (punon pa internet).
- Te "Të dhënat": demot Audi A6 2020 dhe Mercedes GLA 2020 rivendosen këtu; "Import testues XENTRY (fiktiv)" krijon një rast testues Mercedes; "Shto shembullin testues (Long Coding)" (të dhëna fiktive me dallim Long Coding në byte 2 bit 3 dhe byte 4 bit 3).

### Formati CSV
`moduli;emri;kanali;vlera;data` ose me kokë: `module;channel;value;date`.

## Mercedes → Diagnostikë & MBUX (`mercedes.html`)
Vetëm lexim. Profil i editueshëm i veturës (vlera origjinale + korrigjimi me datë), lista e njësive (ECU) me kërkim, filtra, detaje, kode gabimesh dhe të dhëna të papërpunuara, import CSV/JSON/tekst (OBDeleven, XENTRY, ekrani i MBUX), futje manuale, import nga leximi i Auto Diagnostika (ELM327: VIN, DTC dhe identifikuesit UDS F187/F189/F191 të moduleve 7E0–7E7), krahasim i dy skanimeve dhe analiza "MBUX — Kore → Evropë" (E konfirmuar vetëm me dokument për PN + firmware; përndryshe "Kërkon verifikim"). Tabi **Firmware / Versionet** (PN/HW/SW për çdo njësi, me burim, i shkarkueshëm) dhe shikuesi **Baza (DBC/ODX)** — hap vetëm-lexim skedarë DBC/ODX/XML/JSON që përdoruesi i ka të autorizuar, pa sjellë asnjë të dhënë Mercedes dhe pa prodhuar vlera kodimi. Statuset: Lexuar nga vetura / Importuar / Futur manualisht / E panjohur. Nuk ka modul konvertimi rajoni, variant coding, shkrim, flash, DoIP apo J2534 — jashtë mundësive të shfletuesit dhe jashtë qëllimit të mjetit. Nuk ka komanda për kodim, flash, rajon, fshirje gabimesh ose licenca. odxtools nuk aktivizohet: projekti nuk ka skedarë ODX/PDX të autorizuar.

Hosting: Cloudflare Pages → obd.cs-rks.com (pa build, direktoria rrënjë `/`).

## Backend lokal (PC/Mac) – analizë databazash
Në rrënjën e repository:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r backend/requirements.txt
python backend/server.py
```
Hap http://127.0.0.1:8765/mercedes.html → Backend ODX/PDX.
Importo vetëm skedarë të besuar që ke të drejtë t'i përdorësh. Rezultati përmban inventar ECU/shërbimesh ose CAN/sinjalesh, SHA-256, filtër dhe eksport JSON. Nuk është provë për përputhshmërinë me firmware.
Backend-i lidhet vetëm me loopback; nuk është i ekspozuar në LAN ose Cloudflare Pages. Nuk lidh veturën dhe nuk kryen kodim, flash, apo aktivizim licence. SMR-D nuk mbështetet ende. Lidhja live kërkon identifikimin e adapterit dhe transportit.

### Adapterët e përdoruesit
- HH OBD Advanced: adapter i tipit ELM327, Bluetooth Classic/BLE i pakonfirmuar; përdoret për OBD-II bazë vetëm nëse transporti është kompatibil. Qasja MBUX nuk është verifikuar.
- OBDeleven 2 NextGen: vazhdon për Audi/VW; mbështetja zyrtare Mercedes kërkon OBDeleven 3 (https://obdeleven.com/blog/post/FR/EUR/introducing-mercedes-benz). Nuk është transport live i integruar në backend.
