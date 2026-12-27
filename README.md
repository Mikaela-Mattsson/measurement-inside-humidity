# measurement-inside-humidity

Fristående REST API byggt med **Python** och **FastAPI** för att ta emot och hämta den senaste mätningen av **inomhusluftfuktighet**.

## Ansvarsområde
- **Mätområde:** Inomhusluftfuktighet (`type: "humidity"`, `location: "inside"`, enhet `"%"`).
- **Lagring:** Trådsäker minneslagring (`InMemoryInsideHumidityRepository` med `threading.Lock`) som sparar den senast godkända mätningen.
- **Validering och felhantering:**
  - Obligatoriska fält krävs (`deviceId` mappas via alias i request-modellen och får inte vara tomt eller bara blanksteg).
  - `value` måste vara ett ändligt tal inom intervallet `0.0–100.0` (inklusive gränserna).
  - `unit` måste matcha `"%"`.
  - `timestamp` måste vara en giltig tidpunkt med tidszonsinformation.
  - Ogiltiga anrop avvisas med felsvar och ersätter **inte** den senast giltiga mätningen.
- **Verifiering:** Ingen dashboard ingår i den individuella uppgiften; API:et verifieras manuellt med **Postman** (eller `/docs`) mot `POST`- och `GET`-endpoints.

## Systemöversikt

Tjänsten tar emot mätdata via HTTP, kontrollerar att värdena är rimliga och exponerar den senast godkända mätningen.

### Dataflöde
`Datakällor → Relay → API (POST) → Repository/Service → API (GET) → Postman`

## Endpoints

- `POST /api/measurements/inside/humidity` – tar emot och validerar en ny luftfuktighetsmätning
- `GET /api/measurements/inside/humidity/latest` – hämtar senast godkända mätningen (eller motsvarande status vid saknad data)

## Komma igång

1. Skapa och aktivera `.venv` och installera beroenden från `requirements.txt`.
2. Starta FastAPI-servern med Uvicorn: `uvicorn src.main:app --reload --port 8000`.
3. Öppna Postman och skicka en giltig `POST`-förfrågan mot `/api/measurements/inside/humidity` (kontrollera t.ex. `201 Created` / förväntad status), följt av en `GET`-förfrågan mot `/api/measurements/inside/humidity/latest` för att verifiera att mätningen sparats.
4. Testa valideringen i Postman med en ogiltig `POST` (t.ex. värde utanför `0–100 %`, fel enhet eller ogiltig tidsstämpel) och skicka därefter `GET .../latest` igen för att bekräfta att den senast godkända mätningen inte skrevs över.

## Tekniska val, AI-användning och begränsningar

- **Arkitektur och uppdelning:** Koden är uppdelad i modeller, validering/tjänstelager, repository och endpoints för att hålla HTTP-lagret tunt och lätt att testa.
- **AI-användning:** AI har använts som stöd för strukturering, testfall, kodförklaringar och felsökning i Git; all kod och verifiering har granskats manuellt.
- **Begränsningar:** Minnesbaserad lagring innebär att sparade mätningar nollställs vid omstart av servern.

---

## Dokumentation och testfall

**Testfall-ID:** TC-01

**Rubrik:** Ta emot och hämta giltig luftfuktighetsmätning inomhus

**Syfte:** Verifiera att giltiga mätningar (inklusive gränsvärdena `0` och `100 %`), enhet `%` och giltig tidszon accepteras, sparas i `InMemoryInsideHumidityRepository` och kan hämtas via `GET`.

**Förutsättningar:** FastAPI-servern körs lokalt med `InMemoryInsideHumidityRepository` redo.

**Testdata:** `{"deviceId": "humidity-inside-01", "type": "humidity", "location": "inside", "value": 48.5, "unit": "%", "timestamp": "2026-12-14T10:30:00+01:00"}` (testa även `0` och `100`).

**Teststeg:**
1. Skicka `POST` till `/api/measurements/inside/humidity` i Postman med JSON-payloaden ovan.
2. Skicka `GET` till `/api/measurements/inside/humidity/latest`.

**Förväntat resultat:** `POST` returnerar `201 Created` (eller motsvarande godkänd status) och `GET` returnerar `200 OK` med samma `deviceId`, `value`, `unit` och `timestamp`.

**Faktiskt resultat:** `POST` returnerade `201 Created` och `GET` returnerade `200 OK` med samma `deviceId`, `value`, `unit` och `timestamp`.

**Status:** Godkänd

---

**Testfall-ID:** TC-02

**Rubrik:** Ogiltigt mätvärde avvisas utan att skriva över senaste värde

**Syfte:** Verifiera att ogiltig indata avvisas och inte ersätter den senast godkända mätningen i minnet.

**Förutsättningar:** En giltig mätning (t.ex. `48.5 %`) finns redan lagrad.

**Testdata:** `{"deviceId": "humidity-inside-01", "type": "humidity", "location": "inside", "value": 105.0, "unit": "%", "timestamp": "2026-12-14T10:35:00+01:00"}` (testa även negativt värde, fel `unit`, tomt `deviceId` eller saknad tidszon).

**Teststeg:**
1. Starta med tom lagring.
2. Skicka en giltig `POST` till `/api/measurements/inside/humidity`.
3. Skicka `GET` till `/api/measurements/inside/humidity/latest`.
4. Skicka `POST` till `/api/measurements/inside/humidity` med `value: 105`.
5. Skicka `GET` till `/api/measurements/inside/humidity/latest`.

**Förväntat resultat:** `POST` avvisas med `400 Bad Request` och `GET` returnerar fortfarande `200 OK` med den tidigare giltiga mätningen.

**Faktiskt resultat:** `GET` visade `200 OK` med den giltiga mätningen och `105` skrev inte över den.

**Status:** Godkänd

---

**Testfall-ID:** TC-03

**Rubrik:** Hantera `GET .../latest` vid tomt minne innan första giltiga mätningen

**Syfte:** Kontrollera att API:et svarar kontrollerat utan `500 Internal Server Error` när inget värde har sparats (t.ex. direkt efter omstart).

**Förutsättningar:** Servern är nystartad och minnet är tomt.

**Testdata:** Inga (tomt repository).

**Teststeg:**
1. Skicka `GET` till `/api/measurements/inside/humidity/latest` i Postman.

**Förväntat resultat:** Tydligt felsvar (`404 Not Found`) utan krasch.

**Faktiskt resultat:** `404 Not Found` – `"Ingen mätning sparad"`

**Status:** Godkänd

---

**Testfall-ID:** TC-04

**Rubrik:** Relay-integration

**Syfte:** Verifiera att mätningar skickade via `ClimateRelay.exe` tas emot utan anslutningsfel.

**Förutsättningar:** FastAPI-servern körs lokalt på `http://localhost:8000` och `ClimateRelay.exe` är tillgänglig.

**Testdata:** `type: inside-humidity`, URL: `http://localhost:8000/api/measurements/inside/humidity`.

**Teststeg:**
1. Kör `.\ClimateRelay.exe -type inside-humidity -url "http://localhost:8000/api/measurements/inside/humidity"`.

**Förväntat resultat:** Mätningar tas emot utan anslutningsfel.

**Faktiskt resultat:** mätningen togs emot utan anslutningsfel och syntes vid 'GET'.

**Status:** Godkänd
