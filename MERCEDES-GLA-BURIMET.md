# Mercedes GLA (H247) – MBUX Kore → Evropë: burimet në një vend

Përmbledhje e kërkimit të 4 dhjetorit 2026: dokumente servisi Mercedes (TSB), manualet zyrtare, portali i hartave, GitHub dhe forume. Të gjitha linqet janë në fund.

## 1. Përfundimet kryesore

1. **GLA-ja jote ka MBUX NTG6 (MBUX gjenerata 1).** VIN-i W1N4N4… dhe viti 2021 tregojnë H247. Burimet e rendisin H247 GLA (2020+) te njësitë NTG6. Njësia e multimedias në dokumentet e servisit quhet **A26/17**.
2. **Mesazhi "Mercedes me connect – Services limited" ka gjasa të vijë nga pajisja në portën OBD.** Sipas një TSB-je zyrtare të Mercedes-it, mesazhi del sa herë që në portën diagnostikuese është i lidhur një aparat diagnostikimi ose adapter i palëve të treta. Tracker-i VL512 që gjete rri gjithmonë në atë portë. Provë: hiqe tracker-in dhe shiko a zhduket mesazhi pas disa ndezjeve.
3. **Hartat e Evropës nuk instalohen thjesht në një NTG6 me rajon korean.** Një shërbim specializuar shkruan se njësitë NTG6 janë të bllokuara sipas rajonit që nga fabrika. Veturat me rajon Kore (edhe importet paralele) nuk pranojnë hartë nga një rajon tjetër, p.sh. Evropa. Rrugët që përmend janë dy: ndryshimi i rajonit të njësisë në punëtori të specializuar, ose zëvendësimi i njësisë me një nga rajoni i synuar. Ky është burim komercial. Konfirmoje me servisin Mercedes.
4. **Duhet edhe "e drejta e navigimit" (Navi license).** Pa të, ikona e navigimit nuk shfaqet dhe asnjë kod hartash nuk e rregullon. Sipas një forumi, hartat EU mund të ngarkohen me dorë vetëm nëse MBUX ka licencën e navigimit aktive, pra nëse butoni Navi duket në ekran.
5. **Rruga zyrtare e hartave:** përditësim online (vetëm në vendet ku shërbimi ofrohet), përditësim manual nga portali Mercedes me në USB (harta e plotë kalon 40 GB), ose në servis. Portali zyrtar ofron harta për Evropën, Amerikën e Veriut, Kinën, Japoninë dhe Korenë.
6. **Kosova:** listat zyrtare të paketave "Europe" të Mercedes-it (për njësi më të vjetra COMAND) e përfshijnë Kosovën. Për paketën NTG6 nuk gjeta listë zyrtare. Konfirmohet me provat në veturë (adresë në Prishtinë, itinerar).

## 2. Çka thonë dokumentet e servisit (TSB)

| Dokumenti | Çka thotë | Pse të intereson |
|---|---|---|
| LI54.30-P-066410 | "Mercedes me connect services limited" del kur në portën OBD është i lidhur aparat diagnostikimi ose adapter i palëve të treta; shërbimet bazë (mirëmbajtja, telediagnoza) punojnë pjesërisht ose aspak. | Shpjegon mesazhin te GLA-ja (tracker-i VL512). |
| LI82.85-P-069961 | "Map data does not match / navigation cannot be activated". Vlen për serinë 247 (dhe 118, 167, 177, 213…). Zgjidhja e servisit: softuer i A26/17 i përditësuar, rivendosje e të dhënave, rinstalim i hartave nga Download Manager, kodim SCN. | Ka gjasa të jetë procedura që servisi ndjek kur hartat nuk aktivizohen. Kodimin SCN e bën vetëm servisi (online me Mercedes). |
| TSB për OTA | Pas një përditësimi OTA të MBUX mund të dalë i njëjti mesazh; zgjidhja: rinstalim i hartave dhe kodim SCN. | I njëjti kufizim: kërkon servis. |

## 3. Mjete open source (GitHub) dhe vlerësimi

| Projekti | Çka është | Licenca | A e përdorim? |
|---|---|---|---|
| mercedes-benz/odxtools | Python; lexon përshkrime diagnostike ODX/PDX dhe dekodon mesazhet UDS | MIT | Jo tani: mungojnë skedarët ODX/PDX të autorizuar për njësitë e GLA-së. |
| pylessard/python-udsoncan | Python; protokolli UDS (ISO 14229), p.sh. ReadDataByIdentifier | MIT | Jo drejtpërdrejt (Python). Të njëjtat lexime standarde (F187/F189/F191) i bën tashmë Auto Diagnostika me ELM327. |
| rnd-ash/OpenVehicleDiag | Rust; platformë diagnostikimi me J2534/SocketCAN; lexon skedarët CBF të Mercedes-it | GPL-3.0 | Jo: kërkon adapter J2534 dhe skedarë CBF. |
| rnd-ash/openStar | Rust; aplikacion diagnostikimi për Daimler, i frymëzuar nga Xentry | – | Jo: kërkon instalim ekzistues të Xentry. |
| jglim/CaesarSuite | Bibliotekë për skedarët CBF të Daimler-it (eksperimentale) | – | Jo. Përmban edhe mjete kodimi dhe zhbllokimi, që moduli ynë i shmang qëllimisht (vetëm lexim). |
| OBDb | Bazë e hapur me parametra OBD dhe kode gabimesh | – | Mund të përdoret më vonë për përshkrime kodesh. |
| KeenLab / Kaspersky (raporte sigurie MBUX) | Arkitektura e NTG6: MMB (Multi Media Board), BB (Base Board), diagnostikimi CAN/UDS | – | Vetëm për kuptim teknik. |

**Përfundim:** asnjë projekt open source nuk jep rrugë zyrtare për Kore → Evropë. Vlera e tyre për ne është leximi standard UDS dhe interpretimi me ODX, kur të ketë skedarë të autorizuar.

## 4. Kujdes me tregun

- Në eBay dhe faqe të tjera shiten "Map update + activation code PIN" për NTG6 Europe. Këto janë jozyrtare. Për një njësi me rajon korean, sipas burimit të mësipërm, kodi refuzohet derisa të ndryshojë rajoni. Mos blej kod para se të konfirmosh rajonin dhe licencën e navigimit.
- Shërbimet që "gjenerojnë" kode jashtë Mercedes-it nuk janë rrugë e mbështetur nga prodhuesi.

## 5. Çka të bësh tani (renditja)

1. **Hiq tracker-in VL512** nga porta OBD dhe shiko a zhduket "Services limited". Nëse nuk e ke vendosur ti, pyet shitësin kujt i përket.
2. **Shiko ekranin e MBUX:** a ka ikonë navigimi? Nëse po, çka shfaqet kur e hap (version harte, mesazh gabimi)? Bëj foto.
3. **OBDeleven → Control Units → njësia e multimedias (A26/17 / Head Unit):** screenshot i identifikimit (numri i pjesës, HW, SW) dhe i gabimeve. Importoji te `obd.cs-rks.com/mercedes.html`.
4. **Pyet servisin Mercedes me këto të dhëna:** cili është rajoni i A26/17, a ka vetura licencë navigimi, a kërkohet ndryshim rajoni ose njësi tjetër, sa kushton, dhe a e bëjnë ata kodimin SCN. Shkarko raportin nga tabi "MBUX Kore → Evropë" dhe jepjau.
5. **Pas servisit:** importo skanimin e ri, krahasoji dy skanimet dhe bëj tri provat (paketa EU njihet, adresë në Prishtinë, itinerar).

## 6. Burimet

- Mercedes TSB LI54.30-P-066410 ("Mercedes me connect services limited"): https://static.nhtsa.gov/odi/tsbs/2019/MC-10162203-9999.pdf
- Mercedes TSB LI82.85-P-069961 ("Map data does not match"): https://static.nhtsa.gov/odi/tsbs/2022/MC-10208745-0001.pdf
- Mercedes TSB për OTA dhe hartat: https://static.nhtsa.gov/odi/tsbs/2021/MC-10206067-0001.pdf
- Manual zyrtar Mercedes: përditësimi i hartave në MBUX: https://moba.i.mercedes-benz.com/baix/cars/223.0_mbux_2020_a/en_GB/page/5dd2374b4c8f11e59d7bdbd2949fc776.html
- Portali zyrtar i hartave, udhëzuesi Online Map Update: https://mapupdate-ece.mercedes-benz.com/mapupdate/manuals/OnlineMapUpdate_en_GB.pdf
- Mercedes Store: paketa Europe me Kosovën (njësi COMAND më e vjetër): https://store.mercedes-benz.sk/Navigation-update-COMAND-APS-Europe-Version-2018-2019-FINAL-VERSION/A2048270800
- NTG6, rajonet dhe licenca e navigimit (burim komercial): https://mbretrofit.it/guides/map-code/ntg/ntg6
- Konvertimi i rajonit (burim komercial): https://mbretrofit.it/guides/vehicle-coding/region-conversion
- Forum: hartat EU kërkojnë licencën e navigimit: https://mbworld.org/forums/audio-electronics/903380-mbux-mercedes-me-app-problem.html
- Forum: gjeneratat NTG6/NTG7: https://mbworld.org/forums/gle-class-v167/927577-2026-online-map-update-available.html
- odxtools: https://github.com/mercedes-benz/odxtools
- python-udsoncan: https://github.com/pylessard/python-udsoncan
- OpenVehicleDiag: https://github.com/rnd-ash/OpenVehicleDiag
- openStar: https://github.com/rnd-ash/openStar
- CaesarSuite: https://github.com/jglim/CaesarSuite
- OBDb: https://github.com/OBDb
- Kaspersky, kërkim sigurie i MBUX: https://securelist.com/mercedes-benz-head-unit-security-research/115218/
- KeenLab, raport sigurie Mercedes: https://keenlab.tencent.com/en/whitepapers/Mercedes_Benz_Security_Research_Report_Final.pdf
- Jimi VL512 (tracker GPS): https://www.navixy.com/devices/jimi-iot-concox/jimi-vl512
