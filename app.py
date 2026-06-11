from flask import Flask, render_template, request, redirect, session, url_for
import oracledb
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = 'paradise-shores-secret-key-2026'

# =====================================================
# ORACLE DATABASE CONNECTION
# =====================================================

connection = oracledb.connect(
    user="system",
    password="NIDHIPATEL2206",
    dsn="localhost:1521/FREE"
)

cursor = connection.cursor()

print("ORACLE CONNECTED SUCCESSFULLY")

@app.route('/availability', methods=['POST'])
def availability():

    check_in = request.form['check_in']
    check_out = request.form['check_out']
    guests = request.form['guests']

    cursor.execute("""
    INSERT INTO availability_requests(
        check_in,
        check_out,
        guests
    )
    VALUES(
        TO_DATE(:1, 'YYYY-MM-DD'),
        TO_DATE(:2, 'YYYY-MM-DD'),
        :3
    )
    """,
    [
        check_in,
        check_out,
        guests
    ])

    connection.commit()

    return """
    <script>

    alert('Thank you for contacting Paradise Shores. Our reservation team will notify you shortly regarding availability.');

    window.location.href='/home';

    </script>
    """

# =====================================================
# LOGIN PAGE
# =====================================================

@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor.execute("""
        SELECT *
        FROM users
        WHERE email = :1
        AND password = :2
        """,
        [
            email,
            password
        ])

        user = cursor.fetchone()

        if user:

            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['user_email'] = user[2]

            return redirect('/home')

        else:

            return """
            <h2 style='font-family:sans-serif;
                       text-align:center;
                       margin-top:50px;
                       color:red;'>

            Invalid Login Credentials

            </h2>
            """

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# =====================================================
# SIGNUP PAGE
# =====================================================

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']

        # =============================================
        # CHECK EXISTING USER
        # =============================================

        cursor.execute("""
        SELECT *
        FROM users
        WHERE email = :1
        """,
        [email])

        existing_user = cursor.fetchone()

        if existing_user:

            return """
            <h2 style='font-family:sans-serif;
                       text-align:center;
                       margin-top:50px;
                       color:red;'>

            Email Already Exists

            </h2>
            """

        # =============================================
        # INSERT USER
        # =============================================

        cursor.execute("""
        INSERT INTO users(
            name,
            email,
            password,
            phone
        )
        VALUES(
            :1,:2,:3,:4
        )
        """,
        [
            name,
            email,
            password,
            phone
        ])

        connection.commit()

        return redirect('/')

    return render_template('signup.html')

# =====================================================
# HOME PAGE
# =====================================================

@app.route('/home')
def home():

    # =============================================
    # FETCH ROOMS  (deduplicated)
    # =============================================

    cursor.execute("""
    SELECT room_id, room_type, base_price, capacity, description
    FROM (
        SELECT room_id, room_type, base_price, capacity, description,
               ROW_NUMBER() OVER (PARTITION BY room_type ORDER BY room_id) AS rn
        FROM rooms
    ) WHERE rn = 1
    ORDER BY room_id
    """)

    rooms = cursor.fetchall()

    # =============================================
    # FETCH PACKAGES  (deduplicated with description)
    # =============================================

    cursor.execute("""
    SELECT package_id, package_name, base_price, description
    FROM (
        SELECT package_id, package_name, base_price, description,
               ROW_NUMBER() OVER (PARTITION BY package_name ORDER BY package_id) AS rn
        FROM packages
    ) WHERE rn = 1
    ORDER BY package_id
    """)

    packages = cursor.fetchall()

    # =============================================
    # FETCH ACTIVITIES  (deduplicated with description)
    # =============================================

    cursor.execute("""
    SELECT activity_id, name, base_price, description
    FROM (
        SELECT activity_id, name, base_price, description,
               ROW_NUMBER() OVER (PARTITION BY name ORDER BY activity_id) AS rn
        FROM activities
    ) WHERE rn = 1
    ORDER BY activity_id
    """)

    activities = cursor.fetchall()

    # =============================================
    # FETCH MENU ITEMS  (deduplicated)
    # =============================================

    cursor.execute("""
    SELECT item_id, category, name, base_price, description
    FROM (
        SELECT item_id, category, name, base_price, description,
               ROW_NUMBER() OVER (PARTITION BY name ORDER BY item_id) AS rn
        FROM menu_items
    ) WHERE rn = 1
    ORDER BY category, item_id
    """)

    menu_items = cursor.fetchall()

    # =============================================
    # ACTIVE & UPCOMING RESERVATIONS FOR LOGGED-IN USER
    # Use Python date to avoid Oracle timezone mismatch
    # =============================================

    active_reservation = None
    upcoming_reservations = []
    if 'user_id' in session:
        today = date.today()

        cursor.execute("""
        SELECT res_id, room_id, check_in, check_out, status
        FROM reservations
        WHERE user_id = :1
        AND check_in <= :2
        AND check_out >= :3
        AND status IN ('Confirmed', 'Checked_In')
        ORDER BY check_in DESC
        """, [session['user_id'], today, today])
        active_reservation = cursor.fetchone()

        cursor.execute("""
        SELECT res_id, room_id, check_in, check_out, status
        FROM reservations
        WHERE user_id = :1
        AND check_in > :2
        AND status = 'Confirmed'
        ORDER BY check_in ASC
        """, [session['user_id'], today])
        upcoming_reservations = cursor.fetchall()

    return render_template(
        'index.html',
        rooms=rooms,
        packages=packages,
        activities=activities,
        menu_items=menu_items,
        active_reservation=active_reservation,
        upcoming_reservations=upcoming_reservations
    )

# =====================================================
# ROOM DETAILS PAGE
# =====================================================

@app.route('/room-details/<int:room_id>')
def room_details(room_id):

    cursor.execute("""
    SELECT room_id,
           room_type,
           base_price,
           capacity,
           description
    FROM rooms
    WHERE room_id = :1
    """,
    [room_id])

    room = cursor.fetchone()

    return render_template(
        'room-details.html',
        room=room
    )


# =====================================================
# PACKAGE DETAILS PAGE
# =====================================================

@app.route('/package-details/<int:package_id>')
def package_details(package_id):

    # PACKAGE DETAILS

    cursor.execute("""
    SELECT package_id,
           package_name,
           base_price,
           room_type,
           included_activities,
           included_buffet_menu,
           description,
           max_guests
    FROM packages
    WHERE package_id = :1
    """,
    [package_id])

    package = cursor.fetchone()


    # MENU ITEMS

    cursor.execute("""
    SELECT item_id,
           category,
           name,
           base_price,
           description
    FROM menu_items
    ORDER BY item_id
    """)

    menu_items = cursor.fetchall()


    return render_template(
        'package-details.html',
        package=package,
        menu_items=menu_items
    )

@app.route('/activity-details/<int:id>')
def activity_details(id):

    cursor.execute("""
        SELECT activity_id,
               name,
               base_price,
               description
        FROM activities
        WHERE activity_id = :1
    """, [id])

    activity = cursor.fetchone()

    return render_template(
        'activity-details.html',
        activity=activity
    )


# =====================================================
# FOOD ORDER PAGE
# =====================================================

@app.route('/food-order')
def food_order():
    return redirect('/home#food-dining')

@app.route('/place-food-order', methods=['POST'])
def place_food_order():

    if 'user_id' not in session:
        return redirect('/')

    user_id = session['user_id']
    item_id = request.form['item_id']
    quantity = request.form.get('quantity', 1)
    order_type = request.form.get('order_type', 'restaurant')

    # FIND ACTIVE RESERVATION (today must be between check_in and check_out)
    today = date.today()

    cursor.execute("""
    SELECT res_id, room_id
    FROM reservations
    WHERE user_id = :1
    AND check_in <= :2
    AND check_out >= :3
    AND status IN ('Confirmed', 'Checked_In')
    ORDER BY check_in DESC
    """, [user_id, today, today])

    reservation = cursor.fetchone()

    if not reservation:
        # Check if user has an upcoming reservation
        cursor.execute("""
        SELECT check_in
        FROM reservations
        WHERE user_id = :1
        AND check_in > :2
        AND status = 'Confirmed'
        ORDER BY check_in ASC
        """, [user_id, today])

        upcoming = cursor.fetchone()

        if upcoming:
            return """
            <script>
            alert('Food ordering will be available from your check-in date: %s. See you soon!');
            window.location.href='/home';
            </script>
            """ % upcoming[0]
        else:
            return """
            <script>
            alert('No active reservation found. Please book a room first to enjoy in-resort dining.');
            window.location.href='/home#booking';
            </script>
            """

    res_id = reservation[0]
    room_id = reservation[1]

    # ROOM SERVICE SURCHARGE
    room_service_surcharge = 0
    if order_type == 'room_service':
        room_service_surcharge = 150  # Fixed surcharge

    cursor.execute("""
    INSERT INTO food_orders(
        res_id,
        item_id,
        quantity,
        order_type,
        room_service_surcharge
    )
    VALUES(
        :1, :2, :3, :4, :5
    )
    """, [
        res_id,
        item_id,
        quantity,
        order_type,
        room_service_surcharge
    ])

    connection.commit()

    return """
    <script>
    alert('Food order placed successfully!');
    window.location.href='/home#food-dining';
    </script>
    """

# =====================================================
# GENERATE BILL
# =====================================================

@app.route('/generate-bill', methods=['POST'])
def generate_bill():

    # FORM DATA

    full_name = request.form['name']

    email = request.form['email']

    checkin = request.form['check_in']

    checkout = request.form['check_out']

    guests = request.form['guests']

    package_id = request.form['package_id']

    activity_id = request.form['activity_id']

    requests_text = request.form['requests']


    # PACKAGE DETAILS

    cursor.execute("""
    SELECT package_name,
           base_price
    FROM packages
    WHERE package_id = :1
    """,
    [package_id])
    package = cursor.fetchone()


    # ACTIVITY DETAILS

    cursor.execute("""
        SELECT name, base_price
        FROM activities
        WHERE activity_id = :1
    """, [activity_id])

    activity = cursor.fetchone()


    # VALUES

    package_name = package[0]

    package_price = package[1]

    activity_name = activity[0]

    activity_price = activity[1]


    # BILL CALCULATIONS

    subtotal = package_price + activity_price

    gst = subtotal * 0.18

    final_total = subtotal + gst

    # =============================================
    # GET USER ID
    # =============================================

    cursor.execute("""
    SELECT user_id
    FROM users
    WHERE email = :1
    """, [email])

    user = cursor.fetchone()

    if user:

        user_id = user[0]

    else:

        return """
    <h2 style='font-family:sans-serif;
               text-align:center;
               margin-top:50px;
               color:red;'>

    Email not found in users table.<br><br>

    Please signup/login first.

    </h2>
    """

    # =============================================
    # DEFAULT ROOM
    # =============================================

    room_id = 1


    # =============================================
    # INSERT RESERVATION
    # =============================================

    cursor.execute("""
    INSERT INTO reservations(

        user_id,
        room_id,
        check_in,
        check_out,
        booking_type,
        base_amount,
        discount_amount,
        total_amount,
        status

    )

    VALUES(

        :1,
        :2,
        TO_DATE(:3,'YYYY-MM-DD'),
        TO_DATE(:4,'YYYY-MM-DD'),
        :5,
        :6,
        :7,
        :8,
        :9
    )
    """,

    [
        user_id,
        room_id,
        checkin,
        checkout,
        "Package",
        package_price,
        0,
        final_total,
        "Confirmed"
    ])

    connection.commit()


    # =============================================
    # GET RESERVATION ID
    # =============================================

    cursor.execute("""
    SELECT MAX(res_id)
    FROM reservations
    """)

    res_id = cursor.fetchone()[0]


    # =============================================
    # INSERT ACTIVITY
    # =============================================

    cursor.execute("""
    INSERT INTO reservation_activities(

        res_id,
        activity_id

    )

    VALUES(

        :1,
        :2
    )
    """,

    [
        res_id,
        activity_id
    ])

    connection.commit()


    # =============================================
    # INSERT BILL
    # =============================================

    cursor.execute("""
    INSERT INTO bills(

        res_id,
        grand_total,
        notes

    )

    VALUES(

        :1,
        :2,
        :3
    )
    """,

[
    res_id,
    final_total,
    requests_text
])

    connection.commit()

    # SEND DATA TO BILL PAGE

    return render_template(

        'bill.html',

        full_name=full_name,

        email=email,

        checkin=checkin,

        checkout=checkout,

        guests=guests,

        requests_text=requests_text,

        package_name=package_name,

        package_price=package_price,

        activity_name=activity_name,

        activity_price=activity_price,

        subtotal=subtotal,

        gst=round(gst),

        final_total=round(final_total)
    )
# =====================================================
# BOOKING ROUTE
# =====================================================

@app.route('/book', methods=['POST'])
def book():

    try:
        # =============================================
        # GET FORM DATA
        # =============================================

        user_name = request.form.get('name', '')
        user_email = request.form.get('email', '')
        room_id = request.form.get('room_id', '')
        check_in = request.form.get('check_in', '')
        check_out = request.form.get('check_out', '')

        # FIX: handle empty guests string
        try:
            guests = int(request.form.get('guests', 1))
        except (ValueError, TypeError):
            guests = 1

        package_id = request.form.get('package_id')
        activity_id = request.form.get('activity_id')

        # =============================================
        # VALIDATE REQUIRED FIELDS
        # =============================================

        if not user_email or not check_in or not check_out:
            return """
            <script>
            alert('Please fill in all required fields (Name, Email, Check In, Check Out).');
            window.location.href='/home#booking';
            </script>
            """

        # =============================================
        # AUTO-ASSIGN ROOM FROM PACKAGE IF NEEDED
        # =============================================

        if not room_id and package_id:
            cursor.execute("""
            SELECT room_type FROM packages WHERE package_id = :1
            """, [package_id])

            package_room = cursor.fetchone()

            if package_room and package_room[0]:
                cursor.execute("""
                SELECT room_id FROM rooms WHERE room_type = :1
                """, [package_room[0]])

                room_result = cursor.fetchone()

                if room_result:
                    room_id = room_result[0]

        # Final check: must have either room or package
        if not room_id:
            return """
            <script>
            alert('Please select either a Room or a Package.');
            window.location.href='/home#booking';
            </script>
            """

        # =============================================
        # DATE VALIDATION
        # =============================================

        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        except ValueError:
            return """
            <script>
            alert('Invalid dates provided.');
            window.location.href='/home#booking';
            </script>
            """

        nights = (check_out_date - check_in_date).days

        if nights <= 0:
            return """
            <script>
            alert('Check-out date must be after check-in date.');
            window.location.href='/home#booking';
            </script>
            """

        if check_in_date < date.today():
            return """
            <script>
            alert('Check-in date cannot be in the past.');
            window.location.href='/home#booking';
            </script>
            """

        # =============================================
        # GET USER ID (from session or email)
        # =============================================

        if 'user_id' in session:
            user_id = session['user_id']
        else:
            cursor.execute("""
            SELECT user_id FROM users WHERE email = :1
            """, [user_email])
            user = cursor.fetchone()
            if not user:
                return """
                <script>
                alert('User Not Found. Please Login Again.');
                window.location.href='/';
                </script>
                """
            user_id = user[0]

        # =============================================
        # GET ROOM DETAILS & CAPACITY CHECK
        # =============================================

        cursor.execute("""
        SELECT base_price, capacity FROM rooms WHERE room_id = :1
        """, [room_id])

        room = cursor.fetchone()

        if not room:
            return """
            <script>
            alert('Invalid room selected.');
            window.location.href='/home#booking';
            </script>
            """

        room_price = room[0]
        room_capacity = room[1]

        if guests > room_capacity:
            return """
            <script>
            alert('This room accommodates maximum %s guests. Please select a larger room or reduce guests.');
            window.location.href='/home#booking';
            </script>
            """ % room_capacity

        # =============================================
        # CALCULATE PRICES
        # =============================================

        room_total = room_price * nights
        package_total = 0

        if package_id:
            cursor.execute("""
            SELECT base_price FROM packages WHERE package_id = :1
            """, [package_id])
            package = cursor.fetchone()
            if package:
                package_total = package[0]

        subtotal = room_total + package_total

        # =============================================
        # CALCULATE DISCOUNT (Early Bird)
        # =============================================

        days_before = (check_in_date - date.today()).days
        if days_before < 0:
            days_before = 0

        cursor.execute("""
        SELECT MAX(discount_percent) FROM booking_discounts WHERE days_before <= :1
        """, [days_before])

        discount_result = cursor.fetchone()
        discount_percent = discount_result[0] if discount_result and discount_result[0] else 0
        discount_amount = round(subtotal * (discount_percent / 100), 2)
        total_amount = round(subtotal - discount_amount, 2)

        # =============================================
        # INSERT RESERVATION
        # =============================================

        booking_type = "Package" if package_id else "Stay_Only"
        status = "Confirmed"

        cursor.execute("""
        INSERT INTO reservations(
            user_id, room_id, package_id, check_in, check_out,
            booking_type, base_amount, discount_amount, total_amount, status
        )
        VALUES(
            :1, :2, :3,
            TO_DATE(:4, 'YYYY-MM-DD'), TO_DATE(:5, 'YYYY-MM-DD'),
            :6, :7, :8, :9, :10
        )
        """, [
            user_id, room_id, package_id, check_in, check_out,
            booking_type, room_total, discount_amount, total_amount, status
        ])

        connection.commit()

        # =============================================
        # GET RESERVATION ID
        # =============================================

        cursor.execute("SELECT MAX(res_id) FROM reservations")
        res_id = cursor.fetchone()[0]

        # =============================================
        # INSERT ACTIVITY
        # =============================================

        if activity_id:
            try:
                cursor.execute("""
                INSERT INTO reservation_activities (res_id, activity_id)
                VALUES (:1, :2)
                """, [res_id, activity_id])
                connection.commit()
            except:
                pass

        return redirect('/booking-success/%s' % res_id)

    except Exception as e:
        return """
        <script>
        alert('Something went wrong: %s');
        window.location.href='/home#booking';
        </script>
        """ % str(e).replace("'", "\\'")

# =====================================================
# BOOKING SUCCESS PAGE
# =====================================================

@app.route('/booking-success/<int:res_id>')
def booking_success(res_id):

    cursor.execute("""
    SELECT
        r.res_id,
        r.check_in,
        r.check_out,
        r.total_amount,
        r.status,
        r.discount_amount,
        rm.room_type,
        p.package_name,
        u.name,
        u.email
    FROM reservations r
    JOIN rooms rm ON r.room_id = rm.room_id
    LEFT JOIN packages p ON r.package_id = p.package_id
    JOIN users u ON r.user_id = u.user_id
    WHERE r.res_id = :1
    """, [res_id])

    reservation = cursor.fetchone()

    if not reservation:
        return redirect('/home')

    return render_template('booking-success.html', reservation=reservation)

# =====================================================
# MY BOOKINGS
# =====================================================

@app.route('/my-bookings')
def my_bookings():

    if 'user_id' not in session:
        return redirect('/')

    user_id = session['user_id']

    # FETCH USER RESERVATIONS WITH ROOM & PACKAGE DETAILS
    cursor.execute("""
    SELECT
        r.res_id,
        rm.room_type,
        rm.base_price,
        p.package_name,
        r.check_in,
        r.check_out,
        r.total_amount,
        r.status,
        r.booking_type
    FROM reservations r
    JOIN rooms rm ON r.room_id = rm.room_id
    LEFT JOIN packages p ON r.package_id = p.package_id
    WHERE r.user_id = :1
    ORDER BY r.res_id DESC
    """, [user_id])

    reservations = cursor.fetchall()

    # FETCH FOOD ORDERS FOR EACH RESERVATION
    cursor.execute("""
    SELECT
        f.res_id,
        m.name,
        f.quantity,
        f.order_type,
        f.room_service_surcharge
    FROM food_orders f
    JOIN menu_items m ON f.item_id = m.item_id
    WHERE f.res_id IN (
        SELECT res_id FROM reservations WHERE user_id = :1
    )
    ORDER BY f.res_id DESC, f.order_id DESC
    """, [user_id])

    food_orders_raw = cursor.fetchall()

    # GROUP FOOD ORDERS BY RES_ID
    food_orders = {}
    for order in food_orders_raw:
        res_id = order[0]
        if res_id not in food_orders:
            food_orders[res_id] = []
        food_orders[res_id].append(order)

    # FETCH ACTIVITIES FOR EACH RESERVATION
    cursor.execute("""
    SELECT
        ra.res_id,
        a.name,
        a.base_price
    FROM reservation_activities ra
    JOIN activities a ON ra.activity_id = a.activity_id
    WHERE ra.res_id IN (
        SELECT res_id FROM reservations WHERE user_id = :1
    )
    ORDER BY ra.res_id DESC, ra.res_act_id DESC
    """, [user_id])

    activities_raw = cursor.fetchall()

    activities = {}
    for act in activities_raw:
        res_id = act[0]
        if res_id not in activities:
            activities[res_id] = []
        activities[res_id].append(act)

    booked = request.args.get('booked')

    return render_template(
        'my-bookings.html',
        reservations=reservations,
        food_orders=food_orders,
        activities=activities,
        booked=booked
    )

# =====================================================
# CANCEL RESERVATION
# =====================================================

@app.route('/cancel-reservation/<int:res_id>')
def cancel_reservation(res_id):

    if 'user_id' not in session:
        return redirect('/')

    user_id = session['user_id']

    # VERIFY RESERVATION BELONGS TO USER
    cursor.execute("""
    SELECT status FROM reservations
    WHERE res_id = :1 AND user_id = :2
    """, [res_id, user_id])

    reservation = cursor.fetchone()

    if not reservation:
        return """
        <script>
        alert('Reservation not found.');
        window.location.href='/my-bookings';
        </script>
        """

    if reservation[0] == 'Checked_Out':
        return """
        <script>
        alert('Cannot cancel a completed stay.');
        window.location.href='/my-bookings';
        </script>
        """

    cursor.execute("""
    UPDATE reservations
    SET status = 'Cancelled'
    WHERE res_id = :1
    """, [res_id])

    connection.commit()

    return """
    <script>
    alert('Reservation cancelled successfully.');
    window.location.href='/my-bookings';
    </script>
    """

# =====================================================
# CHECKOUT / GENERATE BILL
# =====================================================

@app.route('/checkout/<int:res_id>')
def checkout(res_id):

    if 'user_id' not in session:
        return redirect('/')

    user_id = session['user_id']

    # FETCH RESERVATION WITH ROOM & PACKAGE
    cursor.execute("""
    SELECT
        r.res_id,
        r.check_in,
        r.check_out,
        r.base_amount,
        r.discount_amount,
        r.total_amount,
        r.status,
        rm.room_type,
        rm.base_price,
        p.package_name,
        p.base_price,
        u.name,
        u.email
    FROM reservations r
    JOIN rooms rm ON r.room_id = rm.room_id
    LEFT JOIN packages p ON r.package_id = p.package_id
    JOIN users u ON r.user_id = u.user_id
    WHERE r.res_id = :1 AND r.user_id = :2
    """, [res_id, user_id])

    reservation = cursor.fetchone()

    if not reservation:
        return """
        <script>
        alert('Reservation not found.');
        window.location.href='/my-bookings';
        </script>
        """

    res_id = reservation[0]
    check_in = reservation[1]
    check_out = reservation[2]
    room_total = reservation[3]
    discount_amount = reservation[4]
    total_amount = reservation[5]
    status = reservation[6]
    room_type = reservation[7]
    room_price = reservation[8]
    package_name = reservation[9]
    package_price = reservation[10] if reservation[10] else 0
    user_name = reservation[11]
    user_email = reservation[12]

    # CALCULATE NIGHTS
    nights = (check_out - check_in).days

    # FETCH ACTIVITIES
    cursor.execute("""
    SELECT a.name, a.base_price
    FROM reservation_activities ra
    JOIN activities a ON ra.activity_id = a.activity_id
    WHERE ra.res_id = :1
    """, [res_id])

    activities = cursor.fetchall()
    activity_total = sum(act[1] for act in activities)

    # FETCH FOOD ORDERS
    cursor.execute("""
    SELECT m.name, m.base_price, f.quantity, f.order_type, f.room_service_surcharge
    FROM food_orders f
    JOIN menu_items m ON f.item_id = m.item_id
    WHERE f.res_id = :1
    """, [res_id])

    food_orders = cursor.fetchall()
    food_total = sum((fo[1] * fo[2]) + (fo[4] or 0) for fo in food_orders)

    # BILL CALCULATION
    # If package selected, room is already included in package price
    if package_name and package_price > 0:
        subtotal = package_price + activity_total + food_total
    else:
        subtotal = room_total + activity_total + food_total

    gst = round((subtotal - discount_amount) * 0.18, 2)
    final_total = round(subtotal - discount_amount + gst, 2)

    # INSERT / UPDATE BILL
    try:
        cursor.execute("""
        MERGE INTO bills b
        USING (SELECT :1 AS res_id FROM dual) src
        ON (b.res_id = src.res_id)
        WHEN MATCHED THEN
            UPDATE SET grand_total = :2, generated_date = SYSDATE
        WHEN NOT MATCHED THEN
            INSERT (res_id, grand_total, generated_date)
            VALUES (:3, :4, SYSDATE)
        """, [res_id, final_total, res_id, final_total])
        connection.commit()
    except:
        # Fallback for older Oracle versions without MERGE
        try:
            cursor.execute("""
            INSERT INTO bills (res_id, grand_total, generated_date)
            VALUES (:1, :2, SYSDATE)
            """, [res_id, final_total])
            connection.commit()
        except:
            cursor.execute("""
            UPDATE bills SET grand_total = :1, generated_date = SYSDATE
            WHERE res_id = :2
            """, [final_total, res_id])
            connection.commit()

    return render_template(
        'bill.html',
        full_name=user_name,
        email=user_email,
        checkin=check_in,
        checkout=check_out,
        guests=nights,
        requests_text='',
        package_name=package_name or 'None',
        package_price=package_price,
        activity_name=', '.join([a[0] for a in activities]) if activities else 'None',
        activity_price=activity_total,
        subtotal=subtotal,
        gst=gst,
        final_total=final_total,
        room_type=room_type,
        room_price=room_price,
        nights=nights,
        discount_amount=discount_amount,
        food_total=food_total
    )

# =====================================================
# ADMIN DASHBOARD
# =====================================================

@app.route('/admin')
def admin():

    cursor.execute("""
    SELECT
        r.res_id,
        u.name,
        rm.room_type,
        r.check_in,
        r.check_out,
        r.total_amount,
        r.status
    FROM reservations r
    JOIN users u
    ON r.user_id = u.user_id
    JOIN rooms rm
    ON r.room_id = rm.room_id
    ORDER BY r.res_id DESC
    """)

    reservations = cursor.fetchall()

    try:
        cursor.execute("""
        SELECT
            request_id,
            check_in,
            check_out,
            guests,
            request_date
        FROM availability_requests
        ORDER BY request_id DESC
        """)
        availability_requests = cursor.fetchall()
    except:
        availability_requests = []

    cursor.execute("""
    SELECT room_id,
       room_type,
       base_price,
       capacity
    FROM rooms
    ORDER BY room_id
    """)

    rooms = cursor.fetchall()

    # ROOM COUNT

    cursor.execute("""
    SELECT COUNT(*)
    FROM rooms
    """)

    room_count = cursor.fetchone()[0]

    # TOTAL RESERVATIONS

    cursor.execute("""
    SELECT COUNT(*)
    FROM reservations
    """)

    reservation_count = cursor.fetchone()[0]


    # TOTAL REVENUE

    cursor.execute("""
    SELECT NVL(SUM(total_amount),0)
    FROM reservations
    """)

    total_revenue = cursor.fetchone()[0]


    # TOTAL GUESTS

    cursor.execute("""
    SELECT COUNT(*)
    FROM users
    """)

    guest_count = cursor.fetchone()[0]

    # =============================================
# BILLING DATA
# =============================================

    cursor.execute("""
    SELECT
        b.bill_id,
        u.name,
        b.grand_total,
        r.status
    FROM bills b
    JOIN reservations r
    ON b.res_id = r.res_id
    JOIN users u
    ON r.user_id = u.user_id
    ORDER BY b.bill_id DESC
    """)

    bills = cursor.fetchall()

    return render_template(
        'admin.html',
        reservations=reservations,
        availability_requests=availability_requests,
        rooms=rooms,
        room_count=room_count,
        bills=bills,
        reservation_count=reservation_count,
        total_revenue=total_revenue,
        guest_count=guest_count

    )

# =====================================================
# RUN APP
# =====================================================

if __name__ == '__main__':
    app.run(debug=True)