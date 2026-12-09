import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="taxi_app"
    )

def register_user(name, phone, email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (full_name, phone, email, password) VALUES (%s, %s, %s, %s)",
        (name, phone, email, password)
    )
    conn.commit()
    conn.close()

def login_user(email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, full_name FROM users WHERE email=%s AND password=%s",
        (email, password)
    )
    row = cur.fetchone()
    conn.close()
    return row

def create_booking(user_id, pickup, dropoff, pickup_time, taxi_type, fare):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO bookings (user_id, pickup, dropoff, pickup_time, taxi_type, fare) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (user_id, pickup, dropoff, pickup_time, taxi_type, fare)
    )
    conn.commit()
    conn.close()

def get_user_bookings(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT booking_id, pickup, dropoff, status, fare FROM bookings WHERE user_id=%s", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def cancel_booking(booking_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE bookings SET status='Cancelled' WHERE booking_id=%s", (booking_id,))
    conn.commit()
    conn.close()