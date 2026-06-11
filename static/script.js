window.addEventListener("load", () => {

    const loader = document.getElementById("loader");

    setTimeout(() => {

        loader.style.opacity = "0";
        loader.style.visibility = "hidden";

    }, 2200);

});

/* =========================================
   HERO IMAGE SLIDER
========================================= */

const slides = document.querySelectorAll(".hero-slide");

let current = 0;

function changeSlide(){

    slides[current].classList.remove("active");

    current = (current + 1) % slides.length;

    slides[current].classList.add("active");

}

setInterval(changeSlide, 5000);

/* =========================================
   PREMIUM NAVBAR SCROLL EFFECT
========================================= */

window.addEventListener("scroll", () => {

    const navbar = document.querySelector(".navbar");

    if(window.scrollY > 80){

        navbar.style.background =
        "rgba(20,20,20,0.92)";

        navbar.style.backdropFilter =
        "blur(20px)";

        navbar.style.boxShadow =
        "0 10px 40px rgba(0,0,0,0.25)";

        navbar.style.padding =
        "14px 0";

    }

    else{

        navbar.style.background =
        "rgba(245,239,228,0.75)";

        navbar.style.backdropFilter =
        "blur(15px)";

        navbar.style.boxShadow =
        "none";

        navbar.style.padding =
        "20px 0";
    }

});

/* =========================================
   SMOOTH FADE-IN ANIMATION
========================================= */

const revealElements = document.querySelectorAll(
".room-card, .package-card, .activity-card, .stat-item"
);

function revealOnScroll(){

    const triggerBottom =
    window.innerHeight * 0.85;

    revealElements.forEach((element) => {

        const boxTop =
        element.getBoundingClientRect().top;

        if(boxTop < triggerBottom){

            element.style.opacity = "1";

            element.style.transform =
            "translateY(0)";
        }
    });
}

revealElements.forEach((element) => {

    element.style.opacity = "0";

    element.style.transform =
    "translateY(50px)";

    element.style.transition =
    "all 1s ease";
});

window.addEventListener("scroll", revealOnScroll);

revealOnScroll();

/* =========================================
   PARALLAX HERO EFFECT
========================================= */

window.addEventListener("scroll", () => {

    const hero =
    document.querySelector(".hero-section");

    let scrollPosition =
    window.pageYOffset;

    hero.style.backgroundPositionY =
    scrollPosition * 0.5 + "px";

    /* =========================================
   ROOM DETAILS PAGE DATA
========================================= */

const rooms = {

    "ocean-suite": {

        title: "Ocean Suite",

        image: "images/room1.jpg",

        size: "45 m²",

        guests: "2 Guests",

        bed: "1 King Bed",

        desc: "Luxury sea-facing suite with private balcony, jacuzzi and premium interiors.",

        amenities: [
            "Free WiFi",
            "Mini Bar",
            "Smart TV",
            "Private Balcony",
            "Coffee Machine",
            "Air Conditioning"
        ],

        facilities: [
            "Infinity Pool",
            "Spa",
            "Restaurant",
            "Gym",
            "Private Beach",
            "Airport Pickup"
        ]
    },

    "beach-villa": {

        title: "Beach Villa",

        image: "images/room2.jpg",

        size: "70 m²",

        guests: "4 Guests",

        bed: "2 King Beds",

        desc: "Private beach villa with plunge pool and tropical garden.",

        amenities: [
            "Private Pool",
            "Outdoor Shower",
            "WiFi",
            "Mini Bar",
            "Coffee Machine",
            "Luxury Bathroom"
        ],

        facilities: [
            "Beach Access",
            "Spa",
            "Fine Dining",
            "Yoga Center",
            "Gym",
            "Private Butler"
        ]
    }

};

/* =========================================
   LOAD ROOM DETAILS
========================================= */

const params = new URLSearchParams(window.location.search);

const room = params.get("room");

if(room && rooms[room]){

    const data = rooms[room];

    document.getElementById("roomTitle").innerText =
    data.title;

    document.getElementById("roomImage").src =
    data.image;

    document.getElementById("roomSize").innerText =
    "📐 " + data.size;

    document.getElementById("roomGuests").innerText =
    "👤 " + data.guests;

    document.getElementById("roomBed").innerText =
    "🛏️ " + data.bed;

    document.getElementById("roomDesc").innerText =
    data.desc;

    /* AMENITIES */

    data.amenities.forEach(item => {

        document.getElementById("amenitiesGrid").innerHTML += `
            <div class="amenity">${item}</div>
        `;
    });

    /* FACILITIES */

    data.facilities.forEach(item => {

        document.getElementById("facilitiesGrid").innerHTML += `
            <div class="facility">✓ ${item}</div>
        `;
    });

}

});