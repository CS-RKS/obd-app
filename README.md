# Auto Diagnostika

Aplikacion web OBD-II për iPhone/iPad (hapet në Bluefy), për adapter ELM327 BLE.
Panel live, defekte, skanim modulesh, udhëtime, shpenzime, servis, raport, garazh.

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

Hosting: Cloudflare Pages → obd.cs-rks.com (pa build, direktoria rrënjë `/`).
