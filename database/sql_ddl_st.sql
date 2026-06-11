create table Users (
user_id number generated always as identity primary key, name varchar2(100) not null,
email varchar2(100) unique not null, password varchar2(255) not null, phone varchar2(20),
registration_date date default sysdate
);
create table Rooms (
room_id number generated always as identity primary key, room_type varchar2(50) not null,
base_price number(10,2) not null check (base_price > 0), capacity number not null check (capacity >= 1),
description varchar2(500)
);
create table Activities (
activity_id number generated always as identity primary key, name varchar2(100) not null,
base_price number(10,2) not null check (base_price >= 0), description varchar2(300)
);
create table Menu_Items (
item_id number generated always as identity primary key, category varchar2(50) not null,
name varchar2(100) not null,
base_price number(10,2) not null check (base_price >= 0), description varchar2(200)
);
create table packages (
package_id number generated always as identity primary key, package_name varchar2(100) not null,
room_type varchar2(50), base_price number(10,2) not null, included_activities varchar2(500),
included_buffet_menu varchar2(500), description varchar2(400), max_guests number default 2,
constraint chk_pkg_price check (base_price > 0), constraint chk_pkg_guests check (max_guests >= 1)
);
create table resort_events (
event_id	number generated always as identity primary key, event_name		varchar2(100) not null,
start_date	date not null, end_date	 date not null,
discount_percent number(5,2) default 0, extra_benefits varchar2(300),
constraint chk_event_dates check (end_date >= start_date),
constraint chk_event_discount check (discount_percent between 0 and 100)
);
CREATE TABLE booking_discounts (
discount_id	number generated always as identity primary key, days_before		number not null,
discount_percent number(5,2) not null, discount_amount number(10,2),
constraint chk_days_before check (days_before > 0),
constraint chk_discount_percent check (discount_percent between 0 and 100), constraint chk_discount_amount check (discount_amount >= 0)
);
create table reservations (
res_id number generated always as identity primary key, user_id number not null,
room_id number not null, package_id number, check_in date not null,
check_out date not null, event_id number,
booking_type varchar2(20) default 'Stay_Only', base_amount number(10,2) not null, discount_amount number(10,2) default 0 not null, total_amount number(10,2) not null,
status varchar2(20) default 'Confirmed',
constraint chk_res_dates check (check_out > check_in),
constraint chk_booking_type check (booking_type in ('Stay_Only', 'Package')), constraint chk_res_status check (status in ('Pending', 'Confirmed', 'Checked_In',
'Checked_Out', 'Cancelled')),
constraint chk_amounts check (base_amount >= 0 and discount_amount >= 0 and total_amount >= 0),
constraint fk_res_user foreign key (user_id) references users(user_id), constraint fk_res_room foreign key (room_id) references rooms(room_id),
constraint fk_res_package foreign key (package_id) references packages(package_id), constraint fk_res_event foreign key (event_id) references resort_events(event_id)
);
create table reservation_activities (
res_act_id number generated always as identity primary key, res_id	number not null,
activity_id number not null, activity_date date,
constraint fk_ra_res foreign key (res_id) references reservations(res_id) on delete cascade,
constraint fk_ra_act foreign key (activity_id) references activities(activity_id)
);
create table food_orders (
order_id number generated always as identity primary key, res_id number not null,
item_id number not null, quantity number default 1, order_type varchar2(20) not null,
room_service_surcharge number(10,2) default 0, constraint chk_quantity check (quantity > 0),
constraint chk_order_type check (order_type in ('restaurant', 'room_service')), constraint chk_surcharge check (room_service_surcharge >= 0),
constraint fk_fo_res foreign key (res_id) references reservations(res_id) on delete cascade,
constraint fk_fo_item foreign key (item_id) references menu_items(item_id)
);
create table bills (
bill_id	number generated always as identity primary key, res_id		number not null unique,
generated_date date default sysdate, grand_total number(10,2) not null, notes	varchar2(300),
constraint chk_bill_total check (grand_total >= 0),
constraint fk_bill_res foreign key (res_id) references reservations(res_id) on delete cascade
);
create table availability_requests (
request_id number generated always as identity primary key,
check_in date not null,
check_out date not null,
guests number default 1,
request_date date default sysdate,
constraint chk_avail_dates check (check_out >= check_in),
constraint chk_avail_guests check (guests >= 1)
);
