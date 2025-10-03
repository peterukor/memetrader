# MemeTrader

MemeTrader is a stock trading simulation web app built with **Flask**, **SQLite**, and **Bootstrap**.  
It allows users to register, log in, get stock quotes, buy and sell stocks, and track their portfolio value — complete with meme-based error pages for extra fun 🎭.

---

## 🚀 Features
- **User Authentication** – Register, log in, and manage accounts securely with password hashing.
- **Portfolio Dashboard** – View holdings, cash balance, and total portfolio value.
- **Real-Time Quotes** – Look up stock prices with a simple search.
- **Buy & Sell Stocks** – Execute simulated trades and update balances instantly.
- **Transaction History** – Track all buys and sells in a clean table.
- **Apology Page** – Meme-powered error handling to keep things entertaining.

---

## 🛠️ Tech Stack
- **Backend**: Flask (Python), SQLite (via CS50’s SQL library)
- **Frontend**: Jinja2 templates, Bootstrap 5
- **Sessions**: Flask-Session
- **Security**: Werkzeug password hashing

---

## 📂 Project Structure
```
.
├── app.py              # Main Flask app
├── helpers.py          # Utility functions (apology, lookup, usd, etc.)
├── finance.db          # SQLite database (local only, not in repo)
├── requirements.txt    # Python dependencies
├── static/             # CSS, JS, favicon
├── templates/          # Jinja2 HTML templates
```

---

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/peterukor/memetrader.git
cd memetrader
```

### 2. Create Virtual Environment (Optional but Recommended)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Database
Initialize your SQLite database:
```bash
sqlite3 finance.db < schema.sql
```
*(You’ll need to provide your schema file — see `CS50 Finance` schema for reference.)*

### 5. Run the App
```bash
flask run
```

---

## 📝 Notes
- This project is a **simulation** — no real money is involved.
- Inspired by [CS50 Finance](https://cs50.harvard.edu/x/2024/psets/9/finance/) with extended features and design tweaks.

---
