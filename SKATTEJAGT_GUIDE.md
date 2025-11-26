# 🏴‍☠️ Skattejagt Guide for Voksne

**Guide til at hjælpe piraterne gennem API Skattejagten**

---

## 📋 Oversigt

Skattejagten lærer børnene om HTTP-metoder (GET, POST, PUT, DELETE) ved at guide dem gennem en pirathistorie.

**Vigtigt:** Alle kald skal inkludere headeren:
```
X-Crew-Id: [holdnavn]
```

---

## 🗺️ Komplet Løsning - Trin for Trin

### **Trin 1: GET /map**
**Hvad gør pirater her?**
- 🗺️ Finder et krøllet kort i kaptajnens kajute
- 📜 Får et hint om logbogen

**Svar/Hint fra API:**
- Hemmeligheden til logbogen er base64 for ordet "rum"
- **Det rigtige svar:** `cnVt`

**Hvordan finder man svaret?**
- Børnene skal kode ordet "rum" til base64
- De kan bruge en online base64 encoder eller Python:
  ```python
  import base64
  base64.b64encode(b"rum").decode()  # Giver 'cnVt'
  ```

---

### **Trin 2: POST /logbook**
**Hvad gør pirater her?**
- 📖 Åbner skibets logbog med hemmeligheden fra forrige trin

**Korrekt POST body:**
```json
{
  "pirateName": "[et navn]",
  "secret": "cnVt"
}
```

**Hvis det er forkert:**
- API returnerer: "Forkert hemmelighed! En blæksprutte griner af dig…"
- Hint: base64('rum')

**Når det lykkes:**
- Logbogen åbnes
- Pirater får besked om at skibet er i stykker

---

### **Trin 3: PUT /ship**
**Hvad gør pirater her?**
- 🔧 Reparerer det ødelagte skib

**Korrekt PUT body:**
```json
{
  "status": "fixed"
}
```

**Vigtigt:**
- Status skal være præcis "fixed" (små bogstaver)
- Hvis de sender noget andet, får de fejl

**Når det lykkes:**
- Skibet er repareret
- Men der er stadig en forbandelse…

---

### **Trin 4: DELETE /curse**
**Hvad gør pirater her?**
- ⚡ Fjerner den gamle forbandelse fra skibet

**Metode:**
- Simpelt DELETE kald til `/curse`
- Ingen body nødvendig

**Når det lykkes:**
- Forbandelsen brydes
- **Pirater får kodeordet:** `BLACKPEARL`
- Dette er nøglen til skatten!

---

### **Trin 5: POST /treasure**
**Hvad gør pirater her?**
- 🎁 Åbner skattekisten med kodeordet

**Korrekt POST body:**
```json
{
  "codeword": "BLACKPEARL"
}
```

**Når det lykkes:**
- Skatten åbnes! 🎉
- Pirater får:
  - 999 guldmønter
  - Ædelstene (rubin, smaragd, safir)
  - Badge: 🏴‍☠️ API-Certificeret Pirat

---

## 🔑 Hurtig Reference - Alle Svar

| Trin | Endpoint | Metode | Svar/Body |
|------|----------|--------|-----------|
| 1 | /map | GET | - |
| 2 | /logbook | POST | `{"pirateName":"navn", "secret":"cnVt"}` |
| 3 | /ship | PUT | `{"status":"fixed"}` |
| 4 | /curse | DELETE | - |
| 5 | /treasure | POST | `{"codeword":"BLACKPEARL"}` |

---

## 🆘 Almindelige Problemer og Løsninger

### Problem 1: "Mangler X-Crew-Id i headeren"
**Løsning:** Tilføj header til alle kald:
```
X-Crew-Id: mycrew
```

### Problem 2: "Du har ikke fundet kortet endnu"
**Løsning:** Start med GET /map først

### Problem 3: "Forkert hemmelighed til logbogen"
**Løsning:** 
- Brug præcis: `cnVt`
- Det er base64 for ordet "rum"

### Problem 4: "Forkert status" ved ship
**Løsning:** 
- Brug små bogstaver: `"fixed"`
- Ikke "FIXED" eller "Fixed"

### Problem 5: "Skibet er stadig utæt!"
**Løsning:** Skal have gjort PUT /ship først

### Problem 6: "Bryd forbandelsen først"
**Løsning:** Skal have gjort DELETE /curse først

### Problem 7: "Forkert kodeord til kisten"
**Løsning:** 
- Brug store bogstaver: `BLACKPEARL`
- Ikke "blackpearl" eller "BlackPearl"

---

## 📊 Hjælpe-Endpoints

### Tjek fremskridt:
```
GET /state
```
Viser hvor langt holdet er kommet.

### Se alle hold:
```
GET /scoreboard
```
Viser pointtavle for alle hold.

### Reset et hold:
```
POST /reset_all
Body: {"password": "pirat123"}
```
⚠️ Sletter ALT for ALLE hold - brug med forsigtighed!

---

## 🎯 Pædagogiske Tips

### For de yngste (8-10 år):
- Hjælp med at forstå base64-konceptet
- Vis hvordan man bruger en online encoder
- Forklar forskellen på GET, POST, PUT, DELETE

### For de ældre (11-13 år):
- Lad dem selv research base64
- Opfordr til at eksperimentere med forkerte svar
- Diskuter hvorfor forskellige HTTP-metoder bruges

### Generelt:
- Lad dem fejle - det er læring!
- Hjælp kun hvis de er helt stuck i +5 minutter
- Fejlmeddelelser giver gode hints
- Fejr når de finder løsninger selv

---

## 🔧 Teknisk Info for Undervisere

**Start serveren:**
```bash
python api_skattejagt_flask.py
```

**Server URL:**
```
http://127.0.0.1:5000
```

**Test med curl (Windows PowerShell):**
```powershell
# GET /map
curl -X GET http://127.0.0.1:5000/map -H "X-Crew-Id: testcrew"

# POST /logbook
curl -X POST http://127.0.0.1:5000/logbook -H "X-Crew-Id: testcrew" -H "Content-Type: application/json" -d '{\"pirateName\":\"Ada\",\"secret\":\"cnVt\"}'

# PUT /ship
curl -X PUT http://127.0.0.1:5000/ship -H "X-Crew-Id: testcrew" -H "Content-Type: application/json" -d '{\"status\":\"fixed\"}'

# DELETE /curse
curl -X DELETE http://127.0.0.1:5000/curse -H "X-Crew-Id: testcrew"

# POST /treasure
curl -X POST http://127.0.0.1:5000/treasure -H "X-Crew-Id: testcrew" -H "Content-Type: application/json" -d '{\"codeword\":\"BLACKPEARL\"}'
```

---

## 🎓 Læringsmål

Efter skattejagten kan eleverne:
- ✅ Forstå forskellen på GET, POST, PUT, DELETE
- ✅ Bruge HTTP headers
- ✅ Arbejde med JSON data
- ✅ Decode base64
- ✅ Følge en progression gennem en API
- ✅ Læse og forstå fejlmeddelelser

---

**God fornøjelse med skattejagten! 🏴‍☠️⚓**
