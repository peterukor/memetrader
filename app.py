import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]
    user_data = db.execute(
        "SELECT username, cash FROM users WHERE id = ?", user_id)

    if len(user_data) != 1:
        return apology("user not found, please login again", 403)
    username = user_data[0]["username"]
    cash = float(user_data[0]["cash"])

    total_value = cash

    stocks_data = db.execute(
        "SELECT symbol, shares FROM holdings WHERE user_id = ? AND shares > 0 ORDER BY symbol", user_id)

    holdings = []
    for stock in stocks_data:
        holding = {
            "symbol": stock["symbol"].strip().upper(),
            "shares": int(stock["shares"])
        }
        symbol_response = lookup(holding["symbol"])

        if symbol_response:
            holding["name"] = symbol_response["name"]
            holding["price"] = float(symbol_response["price"])
            holding["value"] = holding["shares"] * holding["price"]

            total_value += holding["value"]
        else:
            holding["name"] = ""
            holding["price"] = 0.00
            holding["value"] = 0.00
        holdings.append(holding)

    return render_template("index.html", username=username, cash=cash, holdings=holdings, total_value=total_value)


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        symbol = (request.form.get("symbol", "")).strip().upper()
        shares = (request.form.get("shares", "")).strip()

        if not symbol:
            return apology("must provide symbol", 400)
        elif not shares or not shares.isdigit():
            return apology("invalid shares count", 400)

        shares = int(shares)

        if shares < 1:
            return apology("must provide positive integer for shares count", 400)

        symbol_response = lookup(symbol)

        if not symbol_response:
            return apology("invalid Stock Symbol!", 400)

        symbol = symbol_response["symbol"]
        price = float(symbol_response["price"])
        cost = price * shares

        user_id = session["user_id"]
        row = db.execute("SELECT cash FROM users WHERE id = ?", user_id)

        if len(row) != 1:
            return apology("user doesnt exist, Login again", 400)

        cash = float(row[0]["cash"])

        if cost > cash:
            return apology("bro is broke", 400)

        new_cash = cash - cost

        db.execute("UPDATE users SET cash = ? WHERE id = ?", new_cash, user_id)
        db.execute("INSERT INTO transactions (user_id, symbol, shares, price, type) VALUES (?, ?, ?, ?, ?)",
                   user_id, symbol, shares, price, "BUY")
        db.execute("INSERT INTO holdings (user_id, symbol, shares) VALUES (?, ?, ?) ON CONFLICT(user_id, symbol) DO UPDATE SET shares = shares + excluded.shares",
                   user_id, symbol, shares)
        flash(f"Bought {shares} shares of {symbol} at {usd(price)}")
        return redirect("/")

    else:
        return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""

    user_id = session["user_id"]

    transactions = db.execute("SELECT symbol, price, shares, time, type FROM transactions WHERE user_id = ?", user_id)

    return render_template("history.html", transactions = transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get(
                "username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = (request.form.get("username", "")).strip()
        password = (request.form.get("password", "")).strip()
        confirm_password = (request.form.get("confirmation", "")).strip()

        # Ensure username was submitted
        if not username:
            return apology("must provide username", 400)

        # Ensure password was submitted
        elif not password:
            return apology("must provide password", 400)

        if not (password == confirm_password):
            return apology("passwords must match", 400)

        password_hash = generate_password_hash(password)

        try:
            db.execute(
                "INSERT INTO users (username, hash) VALUES ( ?,? );", username, password_hash)
        except ValueError:
            return apology("username already taken", 400)
        else:
            return redirect("/")
    else:
        return render_template("register.html")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":
        symbol = (request.form.get("symbol", "")).strip().upper()

        if not symbol:
            return apology("Please Enter a Symbol", 400)

        symbol_response = lookup(symbol)

        if not symbol_response:
            return apology("Invalid Symbol! \"" + symbol + "\"", 400)

        return render_template("quote.html", symbol_response=symbol_response)
    else:
        return render_template("quote.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    user_id = session["user_id"]
    user_data = db.execute("SELECT username FROM users WHERE id = ?", user_id)

    if len(user_data) != 1:
        return apology("user doesn’t exist, login again", 400)

    username = {}
    username["username"] = user_data[0]["username"]

    holdings_db = db.execute(
        "SELECT * FROM holdings WHERE user_id = ? ORDER BY symbol", user_id)

    holdings = []

    if len(holdings_db) > 0:
        for row in holdings_db:
            if row["shares"] < 1:
                continue

            symbol_response = lookup(row["symbol"])
            if not symbol_response:
                continue
            holding = {}
            holding["symbol"] = symbol_response["symbol"]
            holding["name"] = symbol_response["name"]
            holding["shares"] = row["shares"]
            holding["price"] = float(symbol_response["price"])
            holdings.append(holding)

    if request.method == "POST":

        symbol = (request.form.get("symbol", "")).strip().upper()
        shares = (request.form.get("shares", "")).strip()

        if not symbol:
            return apology("please input a symbol", 400)
        if not shares or not shares.isdigit():
            return apology("invalid shares count", 400)

        shares = int(shares)
        if shares < 1:
            return apology("shares must be a positive integer", 400)

        quote = lookup(symbol)

        if not quote:
            return apology("invalid symbol", 400)

        symbol = quote["symbol"]
        price = float(quote["price"])
        sale_return = shares * price

        new_holdings_db = db.execute(
            "SELECT * FROM holdings WHERE user_id = ? AND symbol = ? ORDER BY symbol", user_id, symbol)

        if len(new_holdings_db) < 1 or new_holdings_db[0]["shares"] < shares:
            return apology("thief, you want to sell what you dont have", 400)

        db.execute("UPDATE users SET cash = cash + ? WHERE id = ?",
                   sale_return, user_id)
        db.execute("INSERT INTO transactions (user_id, symbol, price, shares, type) VALUES (?, ?, ?, ?, ?)",
                   user_id, symbol, price, -shares, "SELL")

        db.execute("UPDATE holdings SET shares = shares - ? WHERE user_id = ? AND symbol = ?",
                   shares, user_id, symbol)
        flash(f"Sold {shares} shares of {symbol} at {usd(price)}")
        return redirect("/")

    else:
        return render_template("sell.html", holdings=holdings, user_data=username)
