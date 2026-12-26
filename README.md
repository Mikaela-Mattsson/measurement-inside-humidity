# measurement-inside-humidity

Backend-projekt för att ta emot, validera och visa mätvärden för luftfuktighet inomhus (`0–100 %`), byggt med FastAPI.

## Systemöversikt

Tjänsten tar emot mätdata via HTTP, kontrollerar att värdena är rimliga och exponerar den senast godkända mätningen.

### Dataflöde
` Datakällor → Relay → API (POST) → Repository/Service → API (GET) → Postman`

- Indata och validering: Kontrollerar att fuktigheten ligger i intervallet `0–100 %` (inklusive gränsvärden), att enheten är `%` samt att enhets-ID och tidsstämpel med tidszon är giltiga; ogiltiga anrop avvisas utan att skriva över senast godkända mätning.
- Lagring och API: Hanterar senaste godkända mätning via repository/tjänstelager (`InMemoryInsideHumidityRepository`) och exponerar den via `GET` och `POST`.
- Postman: Hämtar senaste mätvärde via API:et och visar namn, värde, enhet, tidpunkt samt tydlig status vid saknad data eller fel.

## Endpoints

- `POST /api/measurements/inside/humidity` – tar emot och validerar en ny luftfuktighetsmätning
- `GET /api/measurements/inside/humidity/latest` – hämtar senast godkända mätningen (eller motsvarande status vid saknad data)

## Komma igång

1.	Skapa och aktivera .venv och installera beroenden från requirements.txt.
2.	 Starta FastAPI-servern med Uvicorn (enligt projektets startfil: main:app).

3.	Öppna Postman och skicka en giltig POST-förfrågan mot /api/measurements/inside/humidity (kontrollera t.ex. 201 Created / förväntad status), följt av en GET-förfrågan mot /api/measurements/inside/humidity/latest för att verifiera att mätningen sparats.

4.	Testa valideringen i Postman med en ogiltig POST (t.ex. värde utanför 0–100 %, fel enhet eller ogiltig tidsstämpel) och skicka därefter GET .../latest igen för att bekräfta att den senast godkända mätningen inte skrevs över.

## Tekniska val, AI-användning och begränsningar

- **Arkitektur och uppdelning:** Koden är uppdelad i modeller, validering/tjänstelager, repository och endpoints för att hålla HTTP-lagret tunt och lätt att testa.
- **AI-användning:** AI har använts som stöd för strukturering, testfall, kodförklaringar och felsökning i Git; all kod och verifiering har granskats manuellt.

## Dokumentation och testfall

Testfalls-ID: TC-IH-01
Rubrik: Ta emot och hämta giltig luftfuktighetsmätning inomhus.

Syfte: Verifiera att giltiga mätningar (inklusive gränsvärdena 0 och 100 %), enhet `%` och giltig tidszon accepteras, sparas i `InMemoryInsideHumidityRepository` och kan hämtas via `GET`.

Förutsättningar: FastAPI-servern körs lokalt med `InMemoryInsideHumidityRepository` redo.

Testdata: `{"deviceId": "inside-humi-dht11", "type": "humidity", "location": "inside", "value": 48.5, "unit": "%", "timestamp": "2026-12-14T10:30:00+01:00"}` (testa även `0` och `100`).

Teststeg:
1. Skicka `POST` till `/api/measurements/inside/humidity` i Postman med JSON-payloaden ovan.

2. Skicka `GET` till `/api/measurements/inside/humidity/latest`.

Förväntat resultat: `POST` returnerar `201 Created` (eller motsvarande godkänd status) och `GET` returnerar `200 OK` med samma `deviceId`, `value`, `unit` och `timestamp`.

Faktiskt resultat:

Status:

---

Testfalls-ID: TC-IH-02

Rubrik: Avvisa ogiltig luftfuktighetsmätning (`400 Bad Request`) utan att skriva över senaste värde

Syfte: Verifiera att ogiltig indata avvisas och inte ersätter den senast godkända mätningen i minnet.

Förutsättningar: En giltig mätning (t.ex. `48.5 %`) finns redan lagrad.

Testdata: `{"deviceId": "inside-humi-dht11", "type": "humidity", "location": "inside", "value": 105.0, "unit": "%", "timestamp": "2026-12-14T10:35:00+01:00"}` (testa även negativt värde, fel `unit`, tomt `deviceId` eller saknad tidszon).

Teststeg:

1. Skicka `POST` till `/api/measurements/inside/humidity` i Postman med ogiltig payload.

2. Skicka `GET` till `/api/measurements/inside/humidity/latest`.

Förväntat resultat: `POST` avvisas med `400 Bad Request` och `GET` returnerar fortfarande `200 OK` med den tidigare giltiga mätningen.

Faktiskt resultat:

Status:

---

Testfalls-ID: TC-IH-03

Rubrik: Hantera `GET .../latest` vid tomt minne innan första giltiga mätningen

Syfte: Kontrollera att API:et svarar kontrollerat utan `500 Internal Server Error` när inget värde har sparats (t.ex. direkt efter omstart).

Förutsättningar: Servern är nystartad och minnet är tomt.

Testdata: Inga (tomt repository).

Teststeg:

1. Skicka `GET` till `/api/measurements/inside/humidity/latest` i Postman.

2. 

Förväntat resultat: Tydligt svar (t.ex. `404 Not Found` eller tomstatus enligt implementation) utan krasch.

Faktiskt resultat:

Status:


