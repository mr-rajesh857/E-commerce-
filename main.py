from flask import Flask, render_template, request
from flask_pymongo import PyMongo
import threading
import time

app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb://localhost:27017/your_database_name"
mongo = PyMongo(app)

# Define two collections within the MongoDB database
user_collection = mongo.db.users
booking_collection = mongo.db.bookings

# Locks to control access to the tables
table1_lock = threading.Lock()
table2_lock = threading.Lock()

# Variables to track table availability and last booking time
table1_available = True
table2_available = True
last_booking_time = time.time()

# Time duration after which a table becomes available again (in seconds)
availability_duration = 3600  # 1 hour

def reset_tables():
    global table1_available, table2_available
    while True:
        current_time = time.time()
        if not table1_available and current_time - last_booking_time > availability_duration:
            table1_available = True
        if not table2_available and current_time - last_booking_time > availability_duration:
            table2_available = True
        time.sleep(60)  # Check every minute

threading.Thread(target=reset_tables).start()

@app.route("/")
def index():
    return render_template('index.html')

@app.route("/menu")
def menu():
    return render_template('menu.html')

@app.route("/about")
def about():
    return render_template('about.html')

@app.route("/contact", methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        first_name = request.form['First Name']
        last_name = request.form['Last Name']
        email = request.form['Email']
        subject = request.form['Subject']
        message = request.form['Message']
        
        # Inserting data into 'users' collection
        user_collection.insert_one({
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'subject': subject,
            'message': message
        })
        
        return render_template('Thanku.html')
    
    return render_template('contact.html')

@app.route("/booking", methods=['GET', 'POST'])
def booking():
    global table1_available, table2_available, last_booking_time
    if request.method == 'POST':
        first_name = request.form['First Name']
        last_name = request.form['Last Name']
        email = request.form['Email']
        table_type = request.form['Table Type']
        guest_number = request.form['Guest Number']
        placement = request.form['Placement']
        date = request.form['Date']
        time = request.form['Time']
        note = request.form['Note']
        
        # Check table availability
        if table_type == 'Table 1' and table1_available:
            table1_available = False
            last_booking_time = time.time()
            booking_collection.insert_one({
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'table_type': table_type,
                'guest_number': guest_number,
                'placement': placement,
                'date': date,
                'time': time,
                'note': note
            })
            return render_template('Thanku.html')
        elif table_type == 'Table 2' and table2_available:
            table2_available = False
            last_booking_time = time.time()
            booking_collection.insert_one({
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'table_type': table_type,
                'guest_number': guest_number,
                'placement': placement,
                'date': date,
                'time': time,
                'note': note
            })
            return render_template('Thanku.html')
        else:
            return "Sorry, the selected table is not available at the moment. Please try again later."

    return render_template('booking.html')

@app.route("/subscribe", methods=['POST'])
def subscribe():
    if request.method == 'POST':
        email = request.form['email']
        mongo.db.subscriptions.insert_one({
            'email': email
        })
        return render_template('Thanku.html')

if __name__ == "__main__":
    app.run(debug=True,port=4400)
