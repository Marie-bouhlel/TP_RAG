# Résultats des tests RAG

- **Date d'exécution :** 2026-12-20 17:34:32
- **Modèle LLM :** `openai/gpt-oss-20b`
- **Top-k :** `8`
- **Seuil de similarité :** `0.32`
- **Nombre de questions :** 5

---

## Question 1 : Quelles sont les formalités d'entrée (passeport et visa) pour un séjour touristique en Tunisie ?

**Réponse générée (brute) :**

Pour un séjour touristique en Tunisie :

- **Passeport** : un passeport français en cours de validité est obligatoire à l’entrée et à la sortie de Tunisie.  
- **Visa** :  
  - Si le séjour dure **3 mois ou moins**, aucun visa n’est requis pour un ressortissant français sans nationalité tunisienne.  
  - Pour un séjour **plus long que 3 mois**, il faut obtenir un visa et une carte de séjour auprès du ministère de l’Intérieur. Le délai de délivrance du visa peut

**Sources retenues :**
- `France_Diplomatie_Tunisie.pdf` — page 13 (score : `0.7199`)
- `France_Diplomatie_Tunisie.pdf` — page 7 (score : `0.7149`)
- `France_Diplomatie_Tunisie.pdf` — page 6 (score : `0.6932`)
- `France_Diplomatie_Tunisie.pdf` — page 8 (score : `0.6771`)
- `France_Diplomatie_Tunisie.pdf` — page 11 (score : `0.6655`)

**Chunks Top-k (scores de similarité cosinus) :**
- Top 1 : `France_Diplomatie_Tunisie.pdf` (p. 13) — score = `0.7199` (`France_Diplomatie_Tunisie.pdf::p13::c2`)
- Top 2 : `France_Diplomatie_Tunisie.pdf` (p. 7) — score = `0.7149` (`France_Diplomatie_Tunisie.pdf::p7::c2`)
- Top 3 : `France_Diplomatie_Tunisie.pdf` (p. 7) — score = `0.7017` (`France_Diplomatie_Tunisie.pdf::p7::c5`)
- Top 4 : `France_Diplomatie_Tunisie.pdf` (p. 6) — score = `0.6932` (`France_Diplomatie_Tunisie.pdf::p6::c5`)
- Top 5 : `France_Diplomatie_Tunisie.pdf` (p. 8) — score = `0.6771` (`France_Diplomatie_Tunisie.pdf::p8::c1`)
- Top 6 : `France_Diplomatie_Tunisie.pdf` (p. 7) — score = `0.6684` (`France_Diplomatie_Tunisie.pdf::p7::c3`)
- Top 7 : `France_Diplomatie_Tunisie.pdf` (p. 11) — score = `0.6655` (`France_Diplomatie_Tunisie.pdf::p11::c5`)
- Top 8 : `France_Diplomatie_Tunisie.pdf` (p. 13) — score = `0.6602` (`France_Diplomatie_Tunisie.pdf::p13::c3`)

---

## Question 2 : Que peut-on visiter à Hammamet ?

**Réponse générée (brute) :**

À Hammamet, on peut visiter :

- **Les murs de la forteresse** et la **grande mosquée** qui témoignent de l’histoire de la ville [Wikivoyage_Hammamet.pdf, p. 4].
- De **larges plages** où l’on peut se détendre, souvent situées quelques minutes du centre‑ville vers le sud, sur la route touristique de Hammamet [Wikivoyage_Nabeul.pdf, p. 2].
- Des **jardins luxuriants** qui caractérisent l’urbanisme de la ville [Wikivoyage_Hammamet.pdf, p. 1].
- Des **marchés, magasins et restaurants** qui offrent une expérience locale animée [Wikivoyage_Hammamet.pdf, p. 1].

Ces sites offrent un aperçu complet de la culture, de l’histoire et du cadre naturel de Hammamet.  

<!--SUGGESTIONS:["Quels hôtels se trouvent à Hammamet ?", "Comment se rendre à Hammamet depuis Tunis ?"]-->

**Sources retenues :**
- `Wikivoyage_Hammamet.pdf` — page 3 (score : `0.6668`)
- `Wikivoyage_Nabeul.pdf` — page 4 (score : `0.6224`)
- `Wikivoyage_Hammamet.pdf` — page 1 (score : `0.5410`)
- `Wikivoyage_Sousse.pdf` — page 6 (score : `0.5367`)
- `Wikivoyage_Sousse.pdf` — page 3 (score : `0.5305`)
- `Wikivoyage_Nabeul.pdf` — page 1 (score : `0.5166`)
- `Wikivoyage_Nabeul.pdf` — page 2 (score : `0.5026`)

**Chunks Top-k (scores de similarité cosinus) :**
- Top 1 : `Wikivoyage_Hammamet.pdf` (p. 3) — score = `0.6668` (`Wikivoyage_Hammamet.pdf::p3::c1`)
- Top 2 : `Wikivoyage_Nabeul.pdf` (p. 4) — score = `0.6224` (`Wikivoyage_Nabeul.pdf::p4::c3`)
- Top 3 : `Wikivoyage_Hammamet.pdf` (p. 3) — score = `0.5479` (`Wikivoyage_Hammamet.pdf::p3::c2`)
- Top 4 : `Wikivoyage_Hammamet.pdf` (p. 1) — score = `0.5410` (`Wikivoyage_Hammamet.pdf::p1::c2`)
- Top 5 : `Wikivoyage_Sousse.pdf` (p. 6) — score = `0.5367` (`Wikivoyage_Sousse.pdf::p6::c1`)
- Top 6 : `Wikivoyage_Sousse.pdf` (p. 3) — score = `0.5305` (`Wikivoyage_Sousse.pdf::p3::c2`)
- Top 7 : `Wikivoyage_Nabeul.pdf` (p. 1) — score = `0.5166` (`Wikivoyage_Nabeul.pdf::p1::c2`)
- Top 8 : `Wikivoyage_Nabeul.pdf` (p. 2) — score = `0.5026` (`Wikivoyage_Nabeul.pdf::p2::c2`)

---

## Question 3 : Pour quoi la ville de Nabeul est-elle réputée et que peut-on y faire ?

**Réponse générée (brute) :**

Nabeul est réputée pour son artisanat, surtout la poterie, ses souks colorés et ses plages.  
Les visiteurs peuvent :

* **Faire du shopping** dans les artères commerçantes du centre‑ville ou dans le souk traditionnel, où l’on trouve de la poterie, des objets décoratifs et des souvenirs. [Wikivoyage_Nabeul.pdf, p. 2]  
* **Visiter les ateliers de potiers** (ex. les “Jraba” à Ghar Et‑Tfal) et découvrir la production locale de poteries artisanales. [Wikivoyage_Nabeul.pdf, p. 5]  
* **Explorer les monuments** comme la Grande Jarre près de la gare, la Grande Poterie aux Oranges et la Grande Porte du Souk. [Wikivoyage_Nabeul.pdf, p. 8]  
* **Profiter des plages** pour bronzer, se baigner et pratiquer des sports nautiques (jet‑ski, parachute, jeux aquatiques) dans les plages privées des hôtels. [Wikivoyage_Nabeul.pdf, p. 1]  
* **Se promener** dans la médina, admirer l’architecture traditionnelle et les mosquées anciennes. [Wikivoyage_Nabeul.pdf, p. 6]  
* **Déguster la cuisine locale** dans les cafés modernes (pizzas, crêpes, plats typiques) et dans des cafés réputés comme Eden Café sur la route touristique vers Hammamet. [Wikivoyage_Nabeul.pdf, p. 4]  

<!--SUGGESTIONS:["Quel est le nom d'un café réputé sur la route touristique entre Nabeul et Hammamet?","Quels types d'activités nautiques sont proposées dans les plages privées des hôtels à Nabeul?"]

**Sources retenues :**
- `Wikivoyage_Nabeul.pdf` — page 3 (score : `0.7265`)
- `Wikivoyage_Nabeul.pdf` — page 2 (score : `0.6324`)
- `Wikivoyage_Nabeul.pdf` — page 1 (score : `0.5701`)
- `Wikivoyage_Nabeul.pdf` — page 4 (score : `0.5654`)
- `Wikivoyage_Sousse.pdf` — page 3 (score : `0.5041`)

**Chunks Top-k (scores de similarité cosinus) :**
- Top 1 : `Wikivoyage_Nabeul.pdf` (p. 3) — score = `0.7265` (`Wikivoyage_Nabeul.pdf::p3::c3`)
- Top 2 : `Wikivoyage_Nabeul.pdf` (p. 2) — score = `0.6324` (`Wikivoyage_Nabeul.pdf::p2::c3`)
- Top 3 : `Wikivoyage_Nabeul.pdf` (p. 1) — score = `0.5701` (`Wikivoyage_Nabeul.pdf::p1::c2`)
- Top 4 : `Wikivoyage_Nabeul.pdf` (p. 4) — score = `0.5654` (`Wikivoyage_Nabeul.pdf::p4::c1`)
- Top 5 : `Wikivoyage_Nabeul.pdf` (p. 2) — score = `0.5599` (`Wikivoyage_Nabeul.pdf::p2::c4`)
- Top 6 : `Wikivoyage_Nabeul.pdf` (p. 3) — score = `0.5072` (`Wikivoyage_Nabeul.pdf::p3::c2`)
- Top 7 : `Wikivoyage_Sousse.pdf` (p. 3) — score = `0.5041` (`Wikivoyage_Sousse.pdf::p3::c2`)
- Top 8 : `Wikivoyage_Nabeul.pdf` (p. 2) — score = `0.4742` (`Wikivoyage_Nabeul.pdf::p2::c5`)

---

## Question 4 : Comment se déplacer entre Tunis, Hammamet et Nabeul (train, bus, louage) ?

**Réponse générée (brute) :**

**Déplacements entre Tunis, Hammamet et Nabeul**

- **Tunis ↔ Nabeul**  
  - *Train* : il existe une liaison directe entre Tunis et Nabeul [Extrait 1, p. 1].  
  - *Bus Confort* : le moyen le plus simple et le plus économique est le bus Confort direct depuis la gare routière de Bab Alioua (3–4 T$ ≈ 1,19 €)

**Sources retenues :**
- `Wikivoyage_Nabeul.pdf` — page 1 (score : `0.8016`)
- `Wikivoyage_Hammamet.pdf` — page 1 (score : `0.7565`)
- `Wikivoyage_Sousse.pdf` — page 2 (score : `0.6374`)
- `Wikivoyage_Hammamet.pdf` — page 2 (score : `0.6120`)
- `Wikivoyage_Sousse.pdf` — page 1 (score : `0.5742`)

**Chunks Top-k (scores de similarité cosinus) :**
- Top 1 : `Wikivoyage_Nabeul.pdf` (p. 1) — score = `0.8016` (`Wikivoyage_Nabeul.pdf::p1::c2`)
- Top 2 : `Wikivoyage_Hammamet.pdf` (p. 1) — score = `0.7565` (`Wikivoyage_Hammamet.pdf::p1::c3`)
- Top 3 : `Wikivoyage_Nabeul.pdf` (p. 1) — score = `0.6750` (`Wikivoyage_Nabeul.pdf::p1::c1`)
- Top 4 : `Wikivoyage_Sousse.pdf` (p. 2) — score = `0.6374` (`Wikivoyage_Sousse.pdf::p2::c3`)
- Top 5 : `Wikivoyage_Hammamet.pdf` (p. 2) — score = `0.6120` (`Wikivoyage_Hammamet.pdf::p2::c2`)
- Top 6 : `Wikivoyage_Hammamet.pdf` (p. 1) — score = `0.5811` (`Wikivoyage_Hammamet.pdf::p1::c1`)
- Top 7 : `Wikivoyage_Sousse.pdf` (p. 1) — score = `0.5742` (`Wikivoyage_Sousse.pdf::p1::c1`)
- Top 8 : `Wikivoyage_Sousse.pdf` (p. 2) — score = `0.5721` (`Wikivoyage_Sousse.pdf::p2::c1`)

---

## Question 5 : Quel est le tarif d'entrée du musée du Louvre à Paris ?

**Réponse générée (brute) :**

Information insuffisante dans le corpus

**Sources retenues :** Aucune (information insuffisante dans le corpus).

**Chunks Top-k (scores de similarité cosinus) :**
- Top 1 : `Wikivoyage_Sousse.pdf` (p. 3) — score = `0.3752` (`Wikivoyage_Sousse.pdf::p3::c1`)
- Top 2 : `France_Diplomatie_Tunisie.pdf` (p. 6) — score = `0.3676` (`France_Diplomatie_Tunisie.pdf::p6::c5`)
- Top 3 : `Wikivoyage_Hammamet.pdf` (p. 2) — score = `0.3530` (`Wikivoyage_Hammamet.pdf::p2::c3`)
- Top 4 : `France_Diplomatie_Tunisie.pdf` (p. 14) — score = `0.3463` (`France_Diplomatie_Tunisie.pdf::p14::c2`)
- Top 5 : `Wikivoyage_Sousse.pdf` (p. 4) — score = `0.3364` (`Wikivoyage_Sousse.pdf::p4::c4`)
- Top 6 : `Wikivoyage_Sousse.pdf` (p. 3) — score = `0.3234` (`Wikivoyage_Sousse.pdf::p3::c4`)
- Top 7 : `Wikivoyage_Sousse.pdf` (p. 2) — score = `0.3114` (`Wikivoyage_Sousse.pdf::p2::c1`)
- Top 8 : `Wikivoyage_Sousse.pdf` (p. 4) — score = `0.3073` (`Wikivoyage_Sousse.pdf::p4::c1`)

---
