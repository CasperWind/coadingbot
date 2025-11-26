# 🏴‍☠️ Treasure Hunt Guide for Adults

**Guide to help pirates through the API Treasure Hunt**

---

## 📋 Overview

The treasure hunt teaches children about HTTP methods (GET, POST, PUT, DELETE) by guiding them through a pirate story.

**Important:** All requests must include the header:
```
X-Crew-Id: [team name]
```

---

## 🗺️ Complete Solution - Step by Step

### **Step 1: GET /map**
**What do pirates do here?**
- 🗺️ Find a crumpled map in the captain's cabin
- 📜 Get a hint about the logbook

**Answer/Hint from API:**
- The secret to the logbook is base64 for the word "rum" the danish word for "room"
- **The correct answer:** `cnVt`

**How to find the answer?**
- Children need to encode the word "rum" to base64
- They can use an online base64 encoder or Python:
  ```python
  import base64
  base64.b64encode(b"rum").decode()  # Returns 'cnVt'
  ```

---

### **Step 2: POST /logbook**
**What do pirates do here?**
- 📖 Open the ship's logbook with the secret from the previous step

**Correct POST body:**
```json
{
  "pirateName": "[a name]",
  "secret": "cnVt"
}
```

**If it's wrong:**
- API returns: "Wrong secret! An octopus is laughing at you…"
- Hint: base64('rum')

**When it succeeds:**
- The logbook opens
- Pirates are told that the ship is broken

---

### **Step 3: PUT /ship**
**What do pirates do here?**
- 🔧 Repair the broken ship

**Correct PUT body:**
```json
{
  "status": "fixed"
}
```

**Important:**
- Status must be exactly "fixed" (lowercase)
- If they send anything else, they get an error

**When it succeeds:**
- The ship is repaired
- But there is still a curse…

---

### **Step 4: DELETE /curse**
**What do pirates do here?**
- ⚡ Remove the old curse from the ship

**Method:**
- Simple DELETE call to `/curse`
- No body required

**When it succeeds:**
- The curse is broken
- **Pirates get the codeword:** `BLACKPEARL`
- This is the key to the treasure!

---

### **Step 5: POST /treasure**
**What do pirates do here?**
- 🎁 Open the treasure chest with the codeword

**Correct POST body:**
```json
{
  "codeword": "BLACKPEARL"
}
```

**When it succeeds:**
- The treasure opens! 🎉
- Pirates receive:
  - 999 gold coins
  - Precious gems (ruby, emerald, sapphire)
  - Badge: 🏴‍☠️ API-Certified Pirate

---

## 🔑 Quick Reference - All Answers

| Step | Endpoint | Method | Answer/Body |
|------|----------|--------|-----------|
| 1 | /map | GET | - |
| 2 | /logbook | POST | `{"pirateName":"name", "secret":"cnVt"}` |
| 3 | /ship | PUT | `{"status":"fixed"}` |
| 4 | /curse | DELETE | - |
| 5 | /treasure | POST | `{"codeword":"BLACKPEARL"}` |

---

## 🆘 Common Problems and Solutions

### Problem 1: "Missing X-Crew-Id in header"
**Solution:** Add header to all calls:
```
X-Crew-Id: mycrew
```

### Problem 2: "You haven't found the map yet"
**Solution:** Start with GET /map first

### Problem 3: "Wrong secret for the logbook"
**Solution:** 
- Use exactly: `cnVt`
- It's base64 for the word "rum"

### Problem 4: "Wrong status" at ship
**Solution:** 
- Use lowercase: `"fixed"`
- Not "FIXED" or "Fixed"

### Problem 5: "The ship is still leaking!"
**Solution:** Must have done PUT /ship first

### Problem 6: "Break the curse first"
**Solution:** Must have done DELETE /curse first

### Problem 7: "Wrong codeword for the chest"
**Solution:** 
- Use uppercase: `BLACKPEARL`
- Not "blackpearl" or "BlackPearl"

---

## 📊 Helper Endpoints

### Check progress:
```
GET /state
```
Shows how far the team has progressed.

### See all teams:
```
GET /scoreboard
```
Shows scoreboard for all teams.

### Reset a team:
```
POST /reset_all
Body: {"password": "pirat123"}
```
⚠️ Deletes EVERYTHING for ALL teams - use with caution!

---

## 🎯 Pedagogical Tips

### For the youngest (8-10 years):
- Help understand the base64 concept
- Show how to use an online encoder
- Explain the difference between GET, POST, PUT, DELETE

### For the older ones (11-13 years):
- Let them research base64 themselves
- Encourage experimenting with wrong answers
- Discuss why different HTTP methods are used

### Generally:
- Let them fail - it's learning!
- Only help if they're completely stuck for +5 minutes
- Error messages give good hints
- Celebrate when they find solutions themselves

---

## 🔧 Technical Info for Educators

**Start the server:**
```bash
python api_skattejagt_flask.py
```

**Server URL:**
```
http://127.0.0.1:5000
```

**Test with curl (Windows PowerShell):**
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

## 🎓 Learning Objectives

After the treasure hunt, students can:
- ✅ Understand the difference between GET, POST, PUT, DELETE
- ✅ Use HTTP headers
- ✅ Work with JSON data
- ✅ Decode base64
- ✅ Follow a progression through an API
- ✅ Read and understand error messages

---

**Have fun with the treasure hunt! 🏴‍☠️⚓**
